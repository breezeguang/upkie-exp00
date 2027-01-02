#!/usr/bin/env python3
"""Exp-03 第4步：用 PPO 训练平衡策略（Stable-Baselines3）。

参考：SB3 官方文档 https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html
      Upkie 官方 PPO 示例 https://codeberg.org/upkie/ppo_balancer

用法：
    python exp03_train.py --timesteps 200000
    训练曲线用 TensorBoard 看： tensorboard --logdir runs
"""

import argparse
import os

from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
from stable_baselines3.common.monitor import Monitor

from exp03_reward import make_env


def parse_args():
    p = argparse.ArgumentParser(description="PPO 训练 Upkie 平衡")
    p.add_argument("--timesteps", type=int, default=200000, help="训练总步数")
    p.add_argument("--log-dir", default="runs/ppo_balance", help="TensorBoard 日志目录")
    p.add_argument("--save", default="ppo_balance.zip", help="模型保存路径")
    p.add_argument("--seed", type=int, default=0, help="随机种子(可复现)")
    return p.parse_args()


def main():
    args = parse_args()

    # 向量化环境：训练时全速仿真(regulate_frequency=False)，不开窗口
    # Monitor 记录每局奖励/长度，SB3 据此画出 rollout/ep_rew_mean 训练曲线
    vec_env = DummyVecEnv([lambda: Monitor(make_env(gui=False, regulate_frequency=False))])

    # PPO 智能体：MlpPolicy=多层感知机策略网络
    model = PPO(
        "MlpPolicy",
        vec_env,
        learning_rate=3e-4,    # 学习率
        n_steps=2048,          # 每次更新前收集的步数
        batch_size=64,         # 小批量大小
        n_epochs=10,           # 每批数据复用次数
        gamma=0.99,            # 折扣因子(看重长远奖励)
        verbose=1,             # 打印训练进度
        tensorboard_log=args.log_dir,  # 记录训练曲线
        seed=args.seed,
    )

    print(f"开始 PPO 训练，共 {args.timesteps} 步...")
    model.learn(total_timesteps=args.timesteps, progress_bar=False)
    model.save(args.save)
    print(f"训练完成，模型已保存: {args.save}")
    print(f"TensorBoard 日志: {args.log_dir}  (查看: tensorboard --logdir runs)")
    vec_env.close()


if __name__ == "__main__":
    main()