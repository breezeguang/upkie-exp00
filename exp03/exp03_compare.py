#!/usr/bin/env python3
"""Exp-03 对比图：PPO vs PID 的成功率/平均奖励/平均存活 柱状图。

用法：
    python exp03_compare.py --model ppo_balance.zip --episodes 20 --duration 10
生成 pid_vs_rl.png（对比报告配图）。
"""

import argparse

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from stable_baselines3 import PPO

from exp03_eval import evaluate
from exp03_reward import make_env  # noqa: F401  (确保注册)

plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "WenQuanYi Zen Hei", "DejaVu Sans",
]
plt.rcParams["axes.unicode_minus"] = False


def main():
    p = argparse.ArgumentParser(description="PPO vs PID 对比图")
    p.add_argument("--model", default="ppo_balance.zip")
    p.add_argument("--episodes", type=int, default=20)
    p.add_argument("--duration", type=float, default=10.0)
    p.add_argument("-o", "--output", default="pid_vs_rl.png")
    args = p.parse_args()

    model = PPO.load(args.model)
    ppo_policy = lambda obs: model.predict(obs, deterministic=True)[0]
    pid_policy = lambda obs: np.array([np.clip(10 * obs[0] + 1.0 * obs[1] + 0.5 * obs[3], -3, 3)])

    print("评估 PPO ...")
    ppo_sr, ppo_st, ppo_rw = evaluate(ppo_policy, args.episodes, args.duration)
    print("评估 PID ...")
    pid_sr, pid_st, pid_rw = evaluate(pid_policy, args.episodes, args.duration)

    metrics = [
        ("成功率 Success (%)", ppo_sr * 100, pid_sr * 100),
        ("平均奖励 Avg reward", ppo_rw, pid_rw),
        ("平均存活 Avg survival (s)", ppo_st, pid_st),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    x = np.arange(2)
    for ax, (title, ppo_v, pid_v) in zip(axes, metrics):
        bars = ax.bar(x, [ppo_v, pid_v], color=["C0", "C1"], width=0.5)
        ax.set_xticks(x)
        ax.set_xticklabels(["PPO", "PID"])
        ax.set_title(title)
        ax.grid(True, axis="y", alpha=0.3)
        for b, v in zip(bars, [ppo_v, pid_v]):
            ax.text(b.get_x() + b.get_width() / 2, v, f"{v:.1f}",
                    ha="center", va="bottom")
    fig.suptitle("Exp-03 PPO vs PID 定量对比")
    fig.tight_layout()
    fig.savefig(args.output, dpi=150)
    print(f"对比图已保存: {args.output}")
    print(f"PPO: 成功率{ppo_sr*100:.0f}% 奖励{ppo_rw:.1f} 存活{ppo_st:.2f}s")
    print(f"PID: 成功率{pid_sr*100:.0f}% 奖励{pid_rw:.1f} 存活{pid_st:.2f}s")


if __name__ == "__main__":
    main()