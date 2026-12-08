#!/usr/bin/env python3
"""Exp-01 PID 平衡控制实验：俯仰角 PID + 位置/轮速反馈，支持代码施加可重复干扰。

控制律：
    期望轮速 = kp*俯仰角 + ki*俯仰角积分 + kd*俯仰角速度
               + gain_position*位置 + gain_ground_vel*轮速

干扰：在 --push-time 时刻，对基座施加 --push-force 牛顿的水平力，
持续 --push-duration 秒后撤除。每次运行完全一致（可重复）。

用法示例：
    python exp01_pid.py                                  # 默认参数站立30秒
    python exp01_pid.py --push-force 30                  # 10秒时推30N，持续0.1秒
    python exp01_pid.py --kp 2 --push-force 30 --log logs/kp2.csv
    python exp01_pid.py --kd 1 --push-force 30 --no-gui --log logs/kd1.csv
"""

import argparse
import csv
import os

import gymnasium as gym
import numpy as np
import upkie.envs
from upkie.utils.external_force import ExternalForce


def parse_args():
    p = argparse.ArgumentParser(description="Upkie PID 平衡实验")
    p.add_argument("--kp", type=float, default=10.0, help="俯仰角比例增益")
    p.add_argument("--ki", type=float, default=0.0, help="俯仰角积分增益")
    p.add_argument("--kd", type=float, default=0.0, help="俯仰角微分增益")
    p.add_argument("--gain-position", type=float, default=1.0, help="位置反馈增益")
    p.add_argument("--gain-ground-vel", type=float, default=0.1, help="轮速反馈增益")
    p.add_argument("--i-limit", type=float, default=0.5, help="积分项限幅(抗饱和)")
    p.add_argument("--frequency", type=float, default=200.0, help="控制频率 (Hz)")
    p.add_argument("--duration", type=float, default=30.0, help="仿真时长 (s)")
    p.add_argument("--push-time", type=float, default=10.0, help="施加干扰的时刻 (s)")
    p.add_argument("--push-force", type=float, default=0.0, help="水平推力 (N)，0=不推")
    p.add_argument("--push-duration", type=float, default=0.1, help="推力持续时间 (s)")
    p.add_argument("--fall-pitch", type=float, default=1.0, help="摔倒判定阈值 (rad)")
    p.add_argument("--no-gui", action="store_true", help="关闭仿真窗口")
    p.add_argument("--log", type=str, default=None, help="日志 CSV 路径")
    return p.parse_args()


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
            "t", "pitch", "position", "pitch_velocity", "ground_velocity",
            "action", "p_term", "i_term", "d_term", "push", "fell",
        ])

    n_steps = int(args.duration * args.frequency)
    push_start = int(args.push_time * args.frequency)
    push_end = push_start + int(args.push_duration * args.frequency)
    integral = 0.0
    falls = 0

    with gym.make(
        "Upkie-PyBullet-Pendulum",
        frequency=args.frequency,
        gui=not args.no_gui,
        fall_pitch=args.fall_pitch,
    ) as env:
        backend = env.unwrapped.backend
        observation, _ = env.reset()
        for step in range(n_steps):
            # --- 观测解包：机器人的全部"感官"输入 ---
            # pitch:           俯仰角 (rad)，身体偏离竖直的角度，0=直立，正=前倾
            # position:        地面位置 (m)，轮子接地点相对出发点的位移，正=向前
            # pitch_velocity:  俯仰角速度 (rad/s)，倾角变化快慢，正=正在向前倒
            # ground_velocity: 轮子接地点速度 (m/s)，实际移动速度，正=向前滚
            pitch, position, pitch_velocity, ground_velocity = observation

            # --- PID 控制律：由观测计算动作（期望轮速）---
            integral += pitch * dt  # 积分：累加历史倾角（矩形法数值积分）
            integral = float(np.clip(integral, -args.i_limit, args.i_limit))  # 抗积分饱和
            p_term = args.kp * pitch          # P 比例项：现在歪多少 → 主力纠正
            i_term = args.ki * integral       # I 积分项：累计歪多久 → 消除长期小偏差
            d_term = args.kd * pitch_velocity # D 微分项：歪得多快 → 提前刹车抑振荡
            action_value = (
                p_term + i_term + d_term
                + args.gain_position * position       # 位置项：惦记回出发点（小增益）
                + args.gain_ground_vel * ground_velocity  # 轮速项：抑制自身速度（小增益）
            )
            action = np.array([action_value])  # 动作：期望轮速 (m/s)，下发给电机

            # --- 可重复干扰：到点施加，到时撤除 ---
            pushing = args.push_force != 0.0 and push_start <= step < push_end
            if step == push_start and args.push_force != 0.0:
                backend.set_external_forces(
                    {"base": ExternalForce(force=[args.push_force, 0.0, 0.0])}
                )
            if step == push_end and args.push_force != 0.0:
                backend.set_external_forces(
                    {"base": ExternalForce(force=[0.0, 0.0, 0.0])}
                )

            if writer:
                writer.writerow([
                    step * dt, pitch, position, pitch_velocity, ground_velocity,
                    action_value, p_term, i_term, d_term, int(pushing), 0,
                ])

            observation, reward, terminated, truncated, _ = env.step(action)
            if terminated or truncated:
                falls += 1
                if writer:
                    writer.writerow([
                        (step + 1) * dt, *observation, action_value,
                        p_term, i_term, d_term, int(pushing), 1,
                    ])
                integral = 0.0  # 摔倒复位后清空积分
                observation, _ = env.reset()

    if log_file:
        log_file.close()
    print(f"仿真结束: {args.duration:.1f} s, 摔倒/截断次数 = {falls}")
    print(f"PID: kp={args.kp}, ki={args.ki}, kd={args.kd}, "
          f"推力={args.push_force} N @ {args.push_time} s x {args.push_duration} s")
    if args.log:
        print(f"日志已保存: {args.log}")


if __name__ == "__main__":
    main()