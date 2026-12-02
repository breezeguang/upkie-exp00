#!/usr/bin/env python3
"""绘制 exp00_balance.py 输出的状态曲线，支持多组日志对比。

用法：
    python plot_curves.py logs/baseline.csv logs/low_gain.csv --labels 默认参数 低增益
    python plot_curves.py logs/baseline.csv -o curves.png
"""

import argparse

import matplotlib
import numpy as np

matplotlib.use("Agg")  # 无显示环境也能保存图片
import matplotlib.pyplot as plt

# 中文字体：Windows 自带微软雅黑/黑体；其他系统回退到已安装的中文字体
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "WenQuanYi Zen Hei", "DejaVu Sans",
]
plt.rcParams["axes.unicode_minus"] = False  # 负号用 ASCII，避免中文字体下显示成方块


def main():
    p = argparse.ArgumentParser(description="状态曲线对比图")
    p.add_argument("logs", nargs="+", help="一个或多个 CSV 日志文件")
    p.add_argument("--labels", nargs="*", default=None, help="每条曲线的图例名称")
    p.add_argument("-o", "--output", default="curves.png", help="输出图片路径")
    args = p.parse_args()

    labels = args.labels or args.logs
    columns = [
        ("pitch", "Pitch angle 俯仰角 (rad)"),
        ("position", "Ground position 地面位置 (m)"),
        ("pitch_velocity", "Pitch rate 俯仰角速度 (rad/s)"),
        ("action", "Commanded wheel velocity 轮速指令 (m/s)"),
    ]
    fig, axes = plt.subplots(len(columns), 1, figsize=(10, 10), sharex=True)
    for log, label in zip(args.logs, labels):
        data = np.genfromtxt(log, delimiter=",", names=True)
        for ax, (col, ylabel) in zip(axes, columns):
            ax.plot(data["t"], data[col], label=label, linewidth=1.2)
            ax.set_ylabel(ylabel)
            ax.grid(True, alpha=0.3)
    axes[-1].set_xlabel("Time 时间 (s)")
    axes[0].legend(loc="upper right")
    fig.suptitle("Upkie pendulum balancing 双足轮腿机器人平衡状态曲线")
    fig.tight_layout()
    fig.savefig(args.output, dpi=150)
    print(f"曲线图已保存: {args.output}")


if __name__ == "__main__":
    main()