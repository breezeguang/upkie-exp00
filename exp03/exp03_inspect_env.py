#!/usr/bin/env python3
"""Exp-03 第2步：认识 Upkie 的 Gymnasium 强化学习接口。

强化学习眼里，环境就是一个"给观测、收动作、回奖励"的黑盒。
本脚本打印这个黑盒的规格（观测空间/动作空间），并走几步看返回值。
"""

import gymnasium as gym
import numpy as np
import upkie.envs

upkie.envs.register()  # 把 Upkie 环境注册进 Gymnasium

# 创建环境（无窗口，跑得快）。这就是手册第27条说的"直接用已有Gymnasium接口"
with gym.make("Upkie-PyBullet-Pendulum", frequency=200.0, gui=False) as env:
    print("=== 环境规格 ===")
    print("观测空间 observation_space:", env.observation_space)
    print("  含义: [俯仰角, 位置, 俯仰角速度, 轮速]，各维范围见上")
    print("动作空间 action_space:", env.action_space)
    print("  含义: [期望轮速]，范围 ±3 m/s")

    print("\n=== reset：开始新一局 ===")
    observation, info = env.reset()
    print("初始观测:", np.round(observation, 4))

    print("\n=== step：走5步（随机动作），看每步返回什么 ===")
    print("step 返回五元组: (观测, 奖励, terminated, truncated, info)")
    for i in range(5):
        action = env.action_space.sample()  # 随机采一个动作
        observation, reward, terminated, truncated, info = env.step(action)
        print(f"步{i}: 动作={action.round(3)} 奖励={reward:.4f} "
              f"terminated={terminated} truncated={truncated} "
              f"俯仰角={observation[0]:.4f}")

    print("\n=== 要点 ===")
    print("- reward(奖励): 环境对这一步动作的打分，RL靠它学好坏")
    print("- terminated: 任务自然结束(如摔倒)；truncated: 被外部截断(如超时)")
    print("- Upkie默认奖励很简单，第3步我们要自己设计更好的奖励函数")