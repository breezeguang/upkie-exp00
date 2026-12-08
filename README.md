# 双足轮腿机器人仿真实验（Upkie）

姓名：广旭冬阳　平台：Upkie 13.2.0 + PyBullet

## 目录结构

| 文件夹 | 内容 | 状态 |
| --- | --- | --- |
| `exp00/` | 实验0：环境搭建与仿真直觉（参数对比、手动扰动） | 已完成 |
| `exp01/` | 实验1：PID 控制与平衡保持（可重复干扰、定量对比） | 已完成 |

每个文件夹内含：代码、README/实验报告、曲线图、日志（logs/）、演示视频。

## 环境安装

```
pip install upkie pybullet matplotlib numpy
```

Windows 需对 upkie 的 joystick.py 打 fcntl 兼容补丁，命令见 `exp00/README.md`。

## 运行方式

激活虚拟环境后，进入对应实验文件夹运行，例如：

```
cd exp01
python exp01_pid.py --push-force 8 --log logs/demo.csv
python metrics.py logs/demo.csv
```

各实验的详细命令与参数见各自文件夹内的 README/报告。

## 来源

基于开源项目 [Upkie](https://github.com/upkie/upkie)（Apache-2.0）。