# Exp-00 环境搭建与仿真直觉（Upkie）

> 模板：把本文件改成你自己的 README，补全「实验记录」部分后提交。

## 环境依赖

- Python 3.9–3.12（建议 3.11）
- 安装依赖：

```bash
pip install upkie pybullet matplotlib numpy
```

- 已验证版本：upkie 13.2.0（请以你实际安装的版本为准，`pip show upkie` 查看）

### Windows 兼容补丁（仅 Windows 需要）

upkie 13.2.0 的 `upkie/utils/joystick.py` 无条件导入 Linux 专用模块 `fcntl`，
导致 Windows 上 `import upkie` 失败。在激活的虚拟环境中执行以下命令，
将该导入改为可选（仅影响手柄功能，不影响 PyBullet 仿真）：

```powershell
python -c "import sysconfig,pathlib; p=pathlib.Path(sysconfig.get_paths()['purelib'])/'upkie/utils/joystick.py'; s=p.read_text(encoding='utf-8'); s=s.replace('from fcntl import ioctl','try:\n    from fcntl import ioctl\nexcept ImportError:\n    ioctl = None'); p.write_text(s,encoding='utf-8'); print('patched:',p)"
```

重装或升级 upkie 后需重新执行。Linux/macOS 无需此补丁。

## 运行方式

```bash
# 1. 默认参数，弹出 PyBullet 仿真窗口，机器人站立 10 秒
python exp00_balance.py

# 2. 记录基线日志（无窗口，跑得快）
python exp00_balance.py --no-gui --log logs/baseline.csv

# 3. 参数变体（示例：减小俯仰增益）
python exp00_balance.py --no-gui --gain-pitch 5 --log logs/low_gain.csv

# 4. 绘制对比曲线
python plot_curves.py logs/baseline.csv logs/low_gain.csv --labels baseline low_gain -o curves.png
```

## 主要参数

| 参数 | 默认值 | 含义 |
| --- | --- | --- |
| `--gain-pitch` | 10.0 | 俯仰角反馈增益 |
| `--gain-position` | 1.0 | 位置反馈增益 |
| `--gain-pitch-vel` | 0.0 | 俯仰角速度反馈增益 |
| `--gain-ground-vel` | 0.1 | 轮速反馈增益 |
| `--frequency` | 200.0 | 控制/仿真频率 (Hz) |
| `--fall-pitch` | 1.0 | 摔倒判定阈值 (rad) |
| `--max-ground-velocity` | 3.0 | 轮速限幅 (m/s) |
| `--duration` | 10.0 | 仿真时长 (s) |

## 实验记录（自己填写）

### 修改的参数与现象

| 组别 | 修改内容 | 观察到的现象 | 曲线特征 |
| --- | --- | --- | --- |
| baseline | 无 | | |
| 变体1 | | | |
| 变体2 | | | |
| 变体3 | | | |

### 问题与思考

- （为什么减小增益后更容易倒？频率降低意味着什么？）

## 来源声明

- 平衡示例改编自 Upkie 官方 README：https://github.com/upkie/upkie （Apache-2.0）
- 环境接口文档：https://upkie.github.io/upkie/environments.html