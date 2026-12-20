#!/usr/bin/env python3
"""Exp-02 轮腿模式切换：状态机完成 站立→轮模式前进→停止→返回→腿模式站立。

模型简化（详见实验报告）：
    Upkie 有 6 个驱动关节：左右髋、左右膝、左右轮。
    简化为矢状面内的"轮式倒立摆 + 可伸缩虚拟腿"：
      - 左右腿对称 → 合并成一条虚拟腿（髋+膝决定腿长/下蹲量）
      - 左右轮同步 → 合并成一个接地点（轮模式靠它滚动）
    腿模式 = 调整腿形（站立/下蹲）；轮模式 = 固定腿形靠轮子移动。

平衡控制律（沿用 Exp-01 的 PID，直腿站立）：
    期望轮速 = kp*俯仰角 + kpos*(位置-位置目标) + kvel*轮速
    通过切换"位置目标"实现 站立↔移动 的状态机。

用法：
    python exp02_mode_switch.py                  # 完整切换流程（默认平滑）
    python exp02_mode_switch.py --no-gui --log logs/flow.csv
    python exp02_mode_switch.py --crouch-demo    # 稳定性实验：站立中突然下蹲→失稳
"""

import argparse
import csv
import os

import gymnasium as gym
import numpy as np
import upkie.envs
from upkie.envs.upkie_gyropod import UpkieGyropod

# 状态机状态编号（日志/绘图用）
STAND, FORWARD, HOLD, RETURN, STAND2 = range(5)
MODE_NAMES = ["STAND 站立", "FORWARD 前进", "HOLD 停驻", "RETURN 返回", "STAND2 站立"]


def parse_args():
    p = argparse.ArgumentParser(description="Upkie 轮腿模式切换实验")
    p.add_argument("--kp", type=float, default=10.0, help="俯仰角增益(平衡)")
    p.add_argument("--kpos", type=float, default=1.0, help="位置误差增益")
    p.add_argument("--kvel", type=float, default=0.5, help="轮速阻尼增益(抑制位置振荡)")
    p.add_argument("--frequency", type=float, default=200.0, help="控制频率 (Hz)")
    p.add_argument("--distance", type=float, default=1.0, help="前进目标距离 (m)")
    p.add_argument("--ref-rate", type=float, default=0.2,
                   help="位置目标平滑过渡速率 (m/s)，避免切换瞬间阶跃失稳")
    p.add_argument("--crouch-demo", action="store_true",
                   help="稳定性实验：第6秒突然下蹲0.1m，观察失稳")
    p.add_argument("--no-gui", action="store_true", help="关闭仿真窗口")
    p.add_argument("--log", type=str, default=None, help="日志 CSV 路径")
    return p.parse_args()


def find_gyropod(env):
    """沿包装链找到 UpkieGyropod 层（提供 set_crouching_height 腿形接口）。"""
    e = env
    while not isinstance(e, UpkieGyropod):
        e = e.env
    return e


def main():
    args = parse_args()
    dt = 1.0 / args.frequency
    upkie.envs.register()

    log_file = None
    writer = None
    if args.log:
        os.makedirs(os.path.dirname(args.log) or ".", exist_ok=True)
        log_file = open(args.log, "w", newline="")
        writer = csv.writer(log_file)
        writer.writerow([
            "t", "mode", "pos_ref", "pitch", "position",
            "pitch_velocity", "ground_velocity", "action", "fell",
        ])

    # 状态机时间轴（秒）：站立→前进→停驻→返回→站立
    T_FORWARD, T_HOLD, T_RETURN, T_STAND2 = 4.0, 12.0, 16.0, 24.0
    duration = 28.0
    n_steps = int(duration * args.frequency)
    falls = 0
    crouch_set = False
    pos_ref = 0.0   # 实际位置参考（平滑逼近状态机目标，避免阶跃）

    with gym.make(
        "Upkie-PyBullet-Pendulum",
        frequency=args.frequency,
        gui=not args.no_gui,
        crouching_height=0.0,   # 直腿：平衡最稳健，腿形切换作为稳定性实验单独演示
    ) as env:
        gyropod = find_gyropod(env)
        observation, _ = env.reset()
        for step in range(n_steps):
            t = step * dt
            pitch, position, pitch_velocity, ground_velocity = observation

            # --- 状态机：决定当前阶段与位置目标 ---
            if t < T_FORWARD:
                mode, pos_target = STAND, 0.0
            elif t < T_HOLD:
                mode, pos_target = FORWARD, args.distance
            elif t < T_RETURN:
                mode, pos_target = HOLD, args.distance
            elif t < T_STAND2:
                mode, pos_target = RETURN, 0.0
            else:
                mode, pos_target = STAND2, 0.0

            # --- 位置目标平滑过渡：限制参考点移动速度，消除切换阶跃 ---
            pos_ref += float(np.clip(pos_target - pos_ref,
                                     -args.ref_rate * dt, args.ref_rate * dt))

            # --- 稳定性实验：站立中突然下蹲（无配平），观察失稳 ---
            if args.crouch_demo and t >= 6.0 and not crouch_set:
                gyropod.set_crouching_height(0.1)
                crouch_set = True

            # --- 平衡+位置控制（沿用 Exp-01 PID）---
            action_value = (
                args.kp * pitch
                + args.kpos * (position - pos_ref)
                + args.kvel * ground_velocity
            )
            action = np.array([action_value])

            if writer:
                writer.writerow([
                    t, mode, pos_ref, pitch, position,
                    pitch_velocity, ground_velocity, action_value, 0,
                ])

            observation, reward, terminated, truncated, _ = env.step(action)
            if terminated or truncated:
                falls += 1
                if writer:
                    writer.writerow([
                        (step + 1) * dt, mode, pos_ref, *observation, action_value, 1,
                    ])
                observation, _ = env.reset()

    if log_file:
        log_file.close()
    tag = "突然下蹲稳定性实验" if args.crouch_demo else "完整切换流程"
    print(f"仿真结束: {duration:.1f} s, 摔倒/截断次数 = {falls}, 模式 = {tag}")
    if args.log:
        print(f"日志已保存: {args.log}")


if __name__ == "__main__":
    main()