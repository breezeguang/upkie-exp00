#!/usr/bin/env python3
"""绘制 exp01_pid.py 日志：状态 + PID 各分量 + 干扰时段标注。

用法：
    python plot_pid.py logs/push15.csv -o pid_default.png
    python plot_pid.py logs/push15_kp15.csv --compare logs/push15.csv -o pid_compare.png
"""

import argparse

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "WenQuanYi Zen Hei", "DejaVu Sans",
]
plt.rcParams["axes.unicode_minus"] = False


def load(path):
    return np.genfromtxt(path, delimiter=",", names=True)


def main():
    p = argparse.ArgumentParser(description="PID 实验曲线")
    p.add_argument("log", help="主日志 CSV")
    p.add_argument("--compare", default=None, help="对比日志 CSV（可选）")
    p.add_argument("-o", "--output", default="pid_curves.png")
    args = p.parse_args()

    data = load(args.log)
    other = load(args.compare) if args.compare else None

    rows = [
        ("pitch", "Pitch angle 俯仰角 (rad)"),
        ("action", "Commanded velocity 轮速指令 (m/s)"),
        ("p_term", "P term 比例项"),
        ("i_term", "I term 积分项"),
        ("d_term", "D term 微分项"),
    ]
    fig, axes = plt.subplots(len(rows), 1, figsize=(10, 12), sharex=True)
    for ax, (col, ylabel) in zip(axes, rows):
        ax.plot(data["t"], data[col], label="main 主组", linewidth=1.2)
        if other is not None:
            ax.plot(other["t"], other[col], label="compare 对照组",
                    linewidth=1.2, alpha=0.8)
        # 干扰时段灰色底纹
        for d in ([data] + ([other] if other is not None else [])):
            push = d["push"] > 0
            if push.any():
                t0 = d["t"][push][0]
                t1 = d["t"][push][-1]
                ax.axvspan(t0, max(t1, t0 + 0.1), color="gray", alpha=0.25)
        ax.set_ylabel(ylabel)
        ax.grid(True, alpha=0.3)
    axes[0].legend(loc="upper right")
    axes[-1].set_xlabel("Time 时间 (s)  [灰色区域 = 施加干扰]")
    fig.suptitle("Exp-01 PID balancing PID 平衡实验曲线")
    fig.tight_layout()
    fig.savefig(args.output, dpi=150)
    print(f"曲线图已保存: {args.output}")


if __name__ == "__main__":
    main()