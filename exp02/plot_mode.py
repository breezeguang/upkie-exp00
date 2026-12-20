#!/usr/bin/env python3
"""绘制 exp02_mode_switch.py 日志：位置跟踪 + 俯仰角 + 状态机阶段底纹。

用法：
    python plot_mode.py logs/flow.csv -o mode_flow.png
    python plot_mode.py logs/crouch.csv -o mode_crouch.png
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

MODE_NAMES = ["STAND 站立", "FORWARD 前进", "HOLD 停驻", "RETURN 返回", "STAND2 站立"]
MODE_COLORS = ["#dfe7fd", "#fde2cf", "#e6f4ea", "#fde2cf", "#dfe7fd"]


def main():
    p = argparse.ArgumentParser(description="模式切换曲线")
    p.add_argument("log", help="日志 CSV")
    p.add_argument("-o", "--output", default="mode_curves.png")
    args = p.parse_args()

    d = np.genfromtxt(args.log, delimiter=",", names=True)
    t, mode = d["t"], d["mode"].astype(int)

    fig, axes = plt.subplots(3, 1, figsize=(11, 9), sharex=True)
    rows = [
        ("position", "Position 位置 (m)", "pos_ref"),
        ("pitch", "Pitch angle 俯仰角 (rad)", None),
        ("ground_velocity", "Ground velocity 轮速 (m/s)", None),
    ]
    for ax, (col, ylabel, refcol) in zip(axes, rows):
        # 状态机阶段底纹
        edges = np.where(np.diff(mode) != 0)[0] + 1
        bounds = np.concatenate(([0], edges, [len(t)]))
        for a, b in zip(bounds[:-1], bounds[1:]):
            m = mode[a]
            ax.axvspan(t[a], t[b - 1], color=MODE_COLORS[m % len(MODE_COLORS)], alpha=0.6)
            ax.text((t[a] + t[b - 1]) / 2, ax.get_ylim()[1], MODE_NAMES[m % len(MODE_NAMES)],
                    ha="center", va="bottom", fontsize=8)
        ax.plot(t, d[col], label=col, linewidth=1.2, color="C0")
        if refcol:
            ax.plot(t, d[refcol], "--", label="位置目标 pos_ref", linewidth=1.2, color="C3")
        # 摔倒标记
        fell = d["fell"] > 0
        if fell.any():
            ax.plot(t[fell], d[col][fell], "rx", markersize=8, label="摔倒 fall")
        ax.set_ylabel(ylabel)
        ax.grid(True, alpha=0.3)
        ax.legend(loc="upper right", fontsize=8)
    axes[-1].set_xlabel("Time 时间 (s)  [色块 = 状态机阶段]")
    fig.suptitle("Exp-02 wheel-leg mode switching 轮腿模式切换")
    fig.tight_layout()
    fig.savefig(args.output, dpi=150)
    print(f"曲线图已保存: {args.output}")


if __name__ == "__main__":
    main()