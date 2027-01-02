#!/usr/bin/env python3
"""Exp-03 第5步：评估 PPO 策略成功率，并与 Exp-01 的 PID 定量对比。

成功定义：一局(默认10秒)内不摔倒。统计成功率、平均存活时间、平均奖励。
用法：
    python exp03_eval.py --model ppo_balance.zip --episodes 20 --duration 10
"""

import argparse

import numpy as np
from stable_baselines3 import PPO

from exp03_reward import make_env


def evaluate(policy, episodes, duration, frequency=200.0):
    """跑 episodes 局，返回 (成功率, 平均存活秒, 平均累计奖励)。"""
    n_steps = int(duration * frequency)
    successes = 0
    survival_times = []
    rewards = []
    for ep in range(episodes):
        env = make_env(gui=False, regulate_frequency=False)
        obs, _ = env.reset()
        total_r = 0.0
        survived = n_steps
        for step in range(n_steps):
            action = policy(obs)
            obs, r, terminated, truncated, _ = env.step(action)
            total_r += r
            if terminated or truncated:
                survived = step + 1
                break
        env.close()
        if survived == n_steps:
            successes += 1
        survival_times.append(survived / frequency)
        rewards.append(total_r)
    return successes / episodes, float(np.mean(survival_times)), float(np.mean(rewards))


def main():
    p = argparse.ArgumentParser(description="PPO vs PID 评估")
    p.add_argument("--model", default="ppo_balance.zip")
    p.add_argument("--episodes", type=int, default=20)
    p.add_argument("--duration", type=float, default=10.0, help="每局时长(s)")
    args = p.parse_args()

    model = PPO.load(args.model)

    def ppo_policy(obs):
        action, _ = model.predict(obs, deterministic=True)
        return action

    def pid_policy(obs):
        # Exp-01 的平衡律
        return np.array([np.clip(10 * obs[0] + 1.0 * obs[1] + 0.5 * obs[3], -3, 3)])

    print(f"评估 {args.episodes} 局，每局 {args.duration}s，成功=全程不摔\n")
    sr, st, rw = evaluate(ppo_policy, args.episodes, args.duration)
    print(f"PPO 策略: 成功率={sr*100:.0f}%  平均存活={st:.2f}s  平均奖励={rw:.1f}")
    sr2, st2, rw2 = evaluate(pid_policy, args.episodes, args.duration)
    print(f"PID 基线: 成功率={sr2*100:.0f}%  平均存活={st2:.2f}s  平均奖励={rw2:.1f}")


if __name__ == "__main__":
    main()