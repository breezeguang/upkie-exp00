#!/usr/bin/env python3
"""Exp-03 第3步：奖励函数设计（手册强调的核心）。

默认 Upkie 奖励几乎为 0，智能体无从知道"站得直是好"。
本模块用 Gymnasium Wrapper 给环境套上一层自定义奖励。

设计思路（每一项都有明确目的）：
  +1.0   存活奖励：每多站一步就给分，鼓励"别摔"
  -2.0*|俯仰角|  姿态惩罚：越偏离竖直扣越多，引导站直
  -0.1*|位置|    漂移惩罚：别越跑越远，鼓励原地站
  -0.01*动作^2   控制惩罚：动作别太猛，鼓励平滑省力
  摔倒时额外 -20  重罚：明确告诉智能体"摔倒是坏事"

奖励 = 存活 + 姿态 + 漂移 + 控制 （摔倒再叠加 -20）
"""

import gymnasium as gym
import numpy as np


class BalanceRewardWrapper(gym.Wrapper):
    """给 Upkie-PyBullet-Pendulum 套上平衡任务奖励。"""

    def __init__(self, env,
                 alive_bonus=1.0,      # 存活奖励
                 pitch_weight=2.0,     # 姿态惩罚权重
                 pos_weight=0.1,       # 漂移惩罚权重
                 action_weight=0.01,   # 控制惩罚权重
                 fall_penalty=-20.0):  # 摔倒重罚
        super().__init__(env)
        self.alive_bonus = alive_bonus
        self.pitch_weight = pitch_weight
        self.pos_weight = pos_weight
        self.action_weight = action_weight
        self.fall_penalty = fall_penalty

    def step(self, action):
        observation, reward, terminated, truncated, info = self.env.step(action)
        pitch, position, pitch_velocity, ground_velocity = observation

        # --- 自定义奖励 ---
        r = self.alive_bonus
        r -= self.pitch_weight * abs(pitch)          # 站直
        r -= self.pos_weight * abs(position)         # 别漂移
        r -= self.action_weight * float(action[0]) ** 2  # 平滑省力
        if terminated:                               # 摔倒重罚
            r += self.fall_penalty
        return observation, r, terminated, truncated, info


def make_env(gui=False, frequency=200.0, regulate_frequency=True, **reward_kwargs):
    """创建带自定义奖励的平衡环境。第4步 PPO 训练会用它。

    regulate_frequency=False 时仿真全速跑(不按真实时间)，训练快得多。
    """
    import upkie.envs
    if "Upkie-PyBullet-Pendulum" not in gym.registry:
        upkie.envs.register()
    env = gym.make("Upkie-PyBullet-Pendulum", frequency=frequency, gui=gui,
                   regulate_frequency=regulate_frequency)
    return BalanceRewardWrapper(env, **reward_kwargs)


if __name__ == "__main__":
    # 演示：对比"随机乱动"和"P控制平衡"两种策略的累计奖励
    # 预期：会平衡的策略累计奖励明显更高 → 说明奖励正确引导了行为

    def run(policy, steps=1000):
        env = make_env(gui=False)
        obs, _ = env.reset()
        total = 0.0
        falls = 0
        for _ in range(steps):
            action = policy(obs)
            obs, r, term, trunc, _ = env.step(action)
            total += r
            if term or trunc:
                falls += 1
                obs, _ = env.reset()
        env.close()
        return total, falls

    random_policy = lambda obs: np.array([np.random.uniform(-3, 3)])
    # 简单P控制（Exp-01的平衡律），作为"会平衡"的对照
    p_policy = lambda obs: np.array([np.clip(10 * obs[0] + 1.0 * obs[1] + 0.5 * obs[3], -3, 3)])

    rt, rf = run(random_policy)
    pt, pf = run(p_policy)
    print(f"随机策略: 累计奖励={rt:.1f}, 摔倒={rf}次")
    print(f"P控制策略: 累计奖励={pt:.1f}, 摔倒={pf}次")
    print("→ P控制奖励远高于随机，说明奖励函数正确区分了'好/坏'行为")