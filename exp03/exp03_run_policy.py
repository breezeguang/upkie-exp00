#!/usr/bin/env python3
"""Exp-03 第6步：加载训练好的 PPO 策略，带窗口运行（录视频用）。

用法：
    python exp03_run_policy.py --model ppo_balance.zip --duration 15
    python exp03_run_policy.py --pid          # 改用PID对照运行
"""

import argparse

import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO

import upkie.envs


def main():
    p = argparse.ArgumentParser(description="运行平衡策略(录视频)")
    p.add_argument("--model", default="ppo_balance.zip")
    p.add_argument("--duration", type=float, default=15.0, help="运行时长(s)")
    p.add_argument("--pid", action="store_true", help="用PID而非PPO(对照)")
    args = p.parse_args()

    upkie.envs.register()
    model = None if args.pid else PPO.load(args.model)

    # 带窗口、按真实时间跑(便于录屏)
    with gym.make("Upkie-PyBullet-Pendulum", frequency=200.0, gui=True) as env:
        obs, _ = env.reset()
        n_steps = int(args.duration * 200)
        falls = 0
        for step in range(n_steps):
            if args.pid:
                action = np.array([np.clip(10 * obs[0] + 1.0 * obs[1] + 0.5 * obs[3], -3, 3)])
            else:
                action, _ = model.predict(obs, deterministic=True)
            obs, r, terminated, truncated, _ = env.step(action)
            if terminated or truncated:
                falls += 1
                obs, _ = env.reset()
        tag = "PID" if args.pid else "PPO"
        print(f"{tag} 运行 {args.duration:.0f}s 结束, 摔倒次数={falls}")


if __name__ == "__main__":
    main()