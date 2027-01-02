# Exp-03 实验报告：强化学习入门（PPO 平衡与 PID 对比）

姓名：广旭冬阳　平台：Upkie 13.2.0 + PyBullet + Stable-Baselines3 2.9.2（CPU）

## 一、实验目的

掌握将仿真环境封装为标准 RL 接口；理解奖励函数设计；用 PPO 训练平衡策略并与经典 PID 定量对比。

## 二、方法

### 2.1 Gymnasium 接口（手册第27条）
直接使用 Upkie 自带的 `Upkie-PyBullet-Pendulum`（已是标准 Gymnasium 接口）：
- 观测空间：4 维 [俯仰角, 位置, 俯仰角速度, 轮速]
- 动作空间：1 维 [期望轮速]，±3 m/s
- step 返回 (观测, 奖励, terminated, truncated, info)

### 2.2 奖励函数设计（手册重点，见 exp03_reward.py）
默认 Upkie 奖励≈0，无法引导学习，故自定义：

| 项 | 公式 | 目的 |
| --- | --- | --- |
| 存活奖励 | +1.0/步 | 鼓励别摔 |
| 姿态惩罚 | −2.0×\|俯仰角\| | 引导站直 |
| 漂移惩罚 | −0.1×\|位置\| | 鼓励原地 |
| 控制惩罚 | −0.01×动作² | 平滑省力 |
| 摔倒重罚 | −20 | 明确摔倒为坏 |

验证：随机策略累计奖励≈345/摔6次，P控制≈978/0摔 → 奖励正确区分好坏行为。

### 2.3 PPO 训练（手册第28条）
- 算法：Stable-Baselines3 PPO，MlpPolicy
- 超参数：learning_rate=3e-4, n_steps=2048, batch_size=64, n_epochs=10, gamma=0.99, seed=0
- 总步数：200000；训练时 regulate_frequency=False 全速仿真
- 用 Monitor 包装器记录每局奖励，TensorBoard 记录训练曲线（手册第30条）

## 三、结果（手册第31条：PID vs RL 定量对比）

评估 20 局，每局 10 s，成功=全程不摔：

| 策略 | 成功率 | 平均存活 | 平均奖励 |
| --- | --- | --- | --- |
| PPO | 100% | 10.00 s | 1770.6 |
| PID（Exp-01） | 100% | 10.00 s | 1936.4 |

训练曲线：training_curve.png（rollout/ep_rew_mean 随训练上升）
策略视频：【填：视频文件名】

## 四、分析

- PPO 成功率 100%，达到并超过手册约定（≥80%），说明 RL 无手工调参即学到平衡。
- PID 平均奖励略高（1936 vs 1771）：PID 是精调的线性律，动作更省力；
  PPO 自学的策略动作稍多，控制成本略高，但稳定性相当。
- 奖励设计决定学习方向：姿态惩罚引导站直、摔倒重罚避免摔倒、控制惩罚抑制剧烈动作。
- 价值函数 explained_variance 训练后期≈0.99，表明 critic 准确预测回报，训练收敛良好。

## 五、问题与思考

- 训练初期奖励低、频繁摔倒，随训练 ep_rew_mean 上升——试错学习的典型过程。
- 奖励权重需平衡：姿态惩罚过大可能让智能体保守不动；控制惩罚过大可能抑制必要纠正。
- 进阶（手册第29/32条，可选）：扩展前进任务、抗干扰恢复、课程学习（从易到难）。

## 六、复现方式

```
cd exp03
pip install stable-baselines3 tensorboard   # 国内加 -i 清华镜像
python exp03_reward.py                       # 奖励设计验证
python exp03_train.py --timesteps 200000     # PPO训练
python exp03_eval.py --model ppo_balance.zip --episodes 20 --duration 10   # 评估对比
python exp03_run_policy.py --model ppo_balance.zip --duration 15           # 录视频
tensorboard --logdir runs                    # 看训练曲线
```

## 七、来源声明

- 平台：https://github.com/upkie/upkie （Apache-2.0）
- 算法库：Stable-Baselines3 https://stable-baselines3.readthedocs.io/
- PPO 参考：Upkie 官方 https://codeberg.org/upkie/ppo_balancer