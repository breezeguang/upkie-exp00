#!/usr/bin/env python3
"""Exp-00 基础平衡示例：用线性反馈让 Upkie 在 PyBullet 中保持站立。

改编自 Upkie 官方 README 示例 (https://github.com/upkie/upkie, Apache-2.0)。
在官方示例基础上增加了：命令行参数、状态日志 CSV 输出。

观测 observation = [pitch, position, pitch_velocity, ground_velocity]
    pitch          基座俯仰角 (rad)，0 表示直立
    position       轮子接地点位置 (m)
    pitch_velocity 俯仰角速度 (rad/s)
    ground_velocity 轮子接地点速度 (m/s)
动作 action = [commanded_ground_velocity]  期望轮速 (m/s)

用法示例：
    python exp00_balance.py                          # 默认参数，带仿真窗口
    python exp00_balance.py --gain-pitch 5           # 减小俯仰增益（会晃动/摔倒）
    python exp00_balance.py --frequency 50           # 降低控制频率
    python exp00_balance.py --no-gui --log logs/a.csv  # 无窗口跑并记录日志
"""

import argparse
import csv
import os

import gymnasium as gym
import numpy as np
import upkie.envs


def parse_args():
    p = argparse.ArgumentParser(description="Upkie 摆平衡入门示例")
    p.add_argument("--gain-pitch", type=float, default=10.0, help="俯仰角增益")
    p.add_argument("--gain-position", type=float, default=1.0, help="位置增益")
    p.add_argument("--gain-pitch-vel", type=float, default=0.0, help="俯仰角速度增益")
    p.add_argument("--gain-ground-vel", type=float, default=0.1, help="轮速增益")
    p.add_argument("--frequency", type=float, default=200.0, help="控制/仿真频率 (Hz)")
    p.add_argument("--duration", type=float, default=10.0, help="仿真时长 (s)")
    p.add_argument("--fall-pitch", type=float, default=1.0, help="判定摔倒的俯仰角阈值 (rad)")
    p.add_argument("--max-ground-velocity", type=float, default=3.0, help="轮速限幅 (m/s)")
    p.add_argument("--no-gui", action="store_true", help="关闭仿真窗口（服务器/录数据时用）")
    p.add_argument("--log", type=str, default=None, help="状态日志 CSV 输出路径")
    return p.parse_args()


def main():
    args = parse_args()
    gain = np.array([
        args.gain_pitch, args.gain_position,
        args.gain_pitch_vel, args.gain_ground_vel,
    ])
    upkie.envs.register()

    log_file = None
    writer = None
    if args.log:
        os.makedirs(os.path.dirname(args.log) or ".", exist_ok=True)
        log_file = open(args.log, "w", newline="")
        writer = csv.writer(log_file)
        writer.writerow([
            "t", "pitch", "position", "pitch_velocity",
            "ground_velocity", "action", "fell",
        ])

    n_steps = int(args.duration * args.frequency)
    falls = 0
    with gym.make(
        "Upkie-PyBullet-Pendulum",
        frequency=args.frequency,
        gui=not args.no_gui,
        fall_pitch=args.fall_pitch,
        max_ground_velocity=args.max_ground_velocity,
    ) as env:
        observation, _ = env.reset()
        for step in range(n_steps):
            action = gain.dot(observation).reshape((1,))
            if writer:
                writer.writerow([
                    step / args.frequency, *observation, action[0], 0,
                ])
            observation, reward, terminated, truncated, _ = env.step(action)
            if terminated or truncated:
                falls += 1
                if writer:
                    writer.writerow([
                        (step + 1) / args.frequency, *observation, action[0], 1,
                    ])
                observation, _ = env.reset()

    if log_file:
        log_file.close()
    print(f"仿真结束: {args.duration:.1f} s, 摔倒/截断次数 = {falls}")
    print(f"参数: gain={gain.tolist()}, frequency={args.frequency} Hz, "
          f"fall_pitch={args.fall_pitch} rad")
    if args.log:
        print(f"日志已保存: {args.log}")


if __name__ == "__main__":
    main()