# Exp-02 实验报告：简化建模理解与轮腿模式切换

姓名：广旭冬阳　平台：Upkie 13.2.0 + PyBullet（Windows）　控制频率：200 Hz

## 一、实验目的

理解双足轮腿机器人的关键自由度与简化建模；用状态机实现"站立→轮模式移动→切回腿模式站立"；
观察并分析切换瞬间的稳定性问题，提出改进思路。

## 二、模型简化（详见《模型简化说明.md》）

Upkie 有 6 驱动关节（左右髋/膝/轮）。简化为矢状面"轮式倒立摆+可伸缩虚拟腿"：
- 左右对称合并 → 3 有效自由度（髋、膝、轮）
- 髋膝绑定为下蹲量 c：髋角=arccos((2ℓ−c)/2ℓ)，膝角=−2×髋角（ℓ=0.1715 m）
- 上身→重心质点，得 θ̈≈(g/l)θ−(1/l)p̈（l≈0.58 m，整机≈5.34 kg）
- 主流程固定直腿（c=0），只切换运动状态；变腿形单独作稳定性实验

## 三、状态机设计

5 状态按时间切换，每个状态只改位置目标 pos_ref：

```
STAND站立(0-4s) → FORWARD前进(4-12s) → HOLD停驻(12-16s) → RETURN返回(16-24s) → STAND2站立(24-28s)
   pos_ref=0          pos_ref=1m            pos_ref=1m          pos_ref=0           pos_ref=0
```

控制律（沿用 Exp-01 PID）：期望轮速 = kp·θ + kpos·(p−pos_ref) + kvel·ṗ，
取 kp=10, kpos=1, kvel=0.5（kvel 比 Exp-01 的 0.1 大，为位置运动提供阻尼）。
**模式切换 = 改参考目标，而非改控制器。**

## 四、实验结果

### 主流程（mode_flow.png）
位置平滑跟踪 0→1→0，俯仰角 ±0.3 rad 内、末态回零，**0 摔倒**。
返回阶段有约 −0.5 m 过冲（阻尼不足），但未失稳。

### 稳定性实验（mode_crouch.png）
站立中第 6 s 突然下蹲 0.1 m → 约 1 s 后反复摔倒（约 15 次），位置漂移至 3 m。

## 五、问题分析与改进（核心）

### 问题 1：切换瞬间阶跃导致失稳
- 现象：改进前返回切换（16 s）位置目标从 1 m 阶跃到 0，机器人摔倒 1 次。
- 原因：阶跃等于命令"立刻倒退 1 m"，倒立摆需大幅后仰，冲击超出稳定裕度。
- 改进：给位置目标加速率限制（--ref-rate 0.2 m/s），阶跃变斜坡。
- 效果：改进后 0 摔倒（改进前后对照图）。
- 通用原则：切换失稳常源于参考量阶跃，平滑过渡是最直接的改进。

### 问题 2：变腿形（下蹲）破坏平衡
- 现象：突然下蹲后反复摔倒、位置漂移。
- 原因：下蹲使重心前移 + 摆长缩短，直腿调好的 PID 不再匹配新动力学。
- 佐证：官方 crouch.py 注释指出下蹲需"后仰+向前漂移"，并用 −0.4 m/s 补偿、腿增益×2。
- 改进思路：① 缓慢下蹲并同步配平；② 在线调整增益；③ 用 MPC 处理变摆长（官方方案）。

### 进一步改进（未实现，思考）
返回阶段过冲可加位置积分/前馈消除稳态误差；下蹲稳定需 MPC（依赖 proxsuite/qpmpc）。

## 六、复现方式

```
cd exp02
python exp02_mode_switch.py --log logs/flow.csv          # 主流程(默认ref-rate=0.2)
python plot_mode.py logs/flow.csv -o mode_flow.png
python exp02_mode_switch.py --crouch-demo --log logs/crouch.csv   # 稳定性实验
python plot_mode.py logs/crouch.csv -o mode_crouch.png
```

视频：【填：完整切换视频文件名】

## 七、来源声明

- 平台与模型：https://github.com/upkie/upkie （Apache-2.0），upkie_description 2.2.0
- 下蹲漂移与补偿、MPC 方案：官方 examples/crouch.py、go_forward.py
- 逆运动学：upkie/model/model.py