#!/usr/bin/env python3
"""从 exp01_pid.py 日志提取定量指标：摔倒、峰值、恢复时间。

用法：
    python metrics.py logs/push8.csv logs/kd1_8.csv logs/ki2_8.csv
"""

import argparse

import numpy as np


def analyze(path, push_time=10.0, settle_band=0.02, hold=1.0):
    d = np.genfromtxt(path, delimiter=",", names=True)
    t, pitch, fell = d["t"], d["pitch"], d["fell"]
    falls = int(fell.sum())
    fall_times = t[fell > 0].tolist()

    # 干扰后的俯仰角峰值（超调量）
    after = t > push_time + 0.1
    peak = float(np.abs(pitch[after]).max()) if after.any() else float("nan")

    # 调节时间：干扰后首次进入 ±settle_band 且连续保持 hold 秒的时刻 - 干扰结束时刻
    # 仅在无摔倒时有意义（摔倒复位会污染统计）
    recovery = float("nan")
    if falls == 0 and after.any():
        ta, pa = t[after], np.abs(pitch[after])
        dt = ta[1] - ta[0]
        n_hold = max(1, int(hold / dt))  # 需要连续保持的步数
        inside = pa <= settle_band
        # 滑动窗口：从第 i 步起连续 n_hold 步都在带内
        for i in range(len(inside) - n_hold + 1):
            if inside[i:i + n_hold].all():
                recovery = float(ta[i]) - (push_time + 0.1)
                break

    print(f"{path}")
    print(f"  摔倒次数: {falls}  时刻: {[round(x, 2) for x in fall_times]}")
    print(f"  干扰后俯仰角峰值: {peak:.3f} rad")
    if falls == 0:
        if np.isnan(recovery):
            print(f"  调节时间: 未稳定(始终未连续{hold}s保持在±{settle_band}内)")
        else:
            print(f"  调节时间(进入±{settle_band} rad并连续保持{hold}s): {recovery:.2f} s")
    else:
        print("  调节时间: 不适用(发生摔倒)")


def main():
    p = argparse.ArgumentParser(description="PID 实验定量指标")
    p.add_argument("logs", nargs="+", help="日志 CSV 文件")
    p.add_argument("--push-time", type=float, default=10.0, help="干扰时刻 (s)")
    args = p.parse_args()
    for path in args.logs:
        analyze(path, args.push_time)


if __name__ == "__main__":
    main()