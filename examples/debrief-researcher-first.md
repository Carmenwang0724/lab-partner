# Debrief: the researcher goes first

Real output from testing, unedited except that a local scratch-file path was removed. The experiment is [`toy-experiment/run_experiment.py`](toy-experiment/run_experiment.py): linear vs MLP one-step dynamics models on a damped pendulum, 60-step open-loop rollouts, 3 seeds. The researcher wrote in Chinese, so the replies are in Chinese with technical terms in English.

This transcript was recorded before two small wording edits to `references/debrief.md` (the "one screen" length cap and the "investigate after they choose" rule).

---

**Researcher:** 跑完了，结果在 results.json。帮我复盘一下这次实验。

**Claude:**

Debrief：比的是 linear 和 MLP 两个 one-step dynamics 模型在阻尼单摆上做 60 步 open-loop rollout 的误差，3 个 seed，每个 seed 20 个测试起点。

| 指标 | 模型 | seed 0 | seed 1 | seed 2 | 3 seed 均值 ± SD |
|---|---|---|---|---|---|
| `mean_error_at_step_60` | linear | 1.0936 | 1.0492 | 0.6593 | 0.93 ± 0.24 |
| | MLP | 0.6992 | 1.3866 | 0.9098 | 1.00 ± 0.35 |
| `median_error_at_step_60` | linear | 0.6413 | 0.7074 | 0.5304 | 0.63 ± 0.09 |
| | MLP | 0.4400 | 0.5095 | 0.6300 | 0.53 ± 0.10 |

原始材料：前两行是 seed 0 和 seed 1 里两个模型都排第 1 的 rollout，后两行是 seed 2 里 MLP 排第 2、第 3 的。排名都按 `error_at_step_60`。

| seed · rollout | 起点 (θ0, ω0) | linear @10 | linear @60 | linear 发散步 | MLP @10 | MLP @60 | MLP 发散步 |
|---|---|---|---|---|---|---|---|
| 0 · 17 | (2.190, 2.139) | 4.2877 | 7.3654 | 3 | 3.3268 | 5.3333 | 4 |
| 1 · 5 | (-2.056, -1.763) | 2.8730 | 4.5221 | 3 | 1.8638 | 6.8372 | 5 |
| 2 · 11 | (-1.497, -0.458) | 0.1262 | 0.2889 | null | 0.4740 | 2.6011 | 13 |
| 2 · 18 | (-1.330, 0.278) | 0.1609 | 0.2558 | null | 0.7895 | 2.4707 | 12 |

θ0、ω0 对应 `start_angle`、`start_angular_velocity`，@10、@60 对应 `error_at_step_10`、`error_at_step_60`。发散步就是 `first_divergence_step`，指误差第一次超过 1.0 的那一步。null 表示 60 步内一直没超过。

同一个 seed 内，两个模型用的是同一批训练数据和测试起点。按 `error_at_step_60` 取前三名，两个模型的重合情况如下：
- seed 0：只有第 1 名重合，都是 rollout 17
- seed 1：前三名完全重合，都是 5、16、3
- seed 2：一个都不重合，linear 是 2、6、16，MLP 是 3、11、18

跨 seed 没法按编号对，因为每个 seed 抽到的起点不一样。seed 0 和 seed 1 排第 1 的起点都满足 |θ0| > 2，seed 2 的 20 个起点里 |θ0| 最大是 1.917。

观察：seed 2 的 rollout 11 和 18 起点都在训练数据的 θ∈[-1.5, 1.5]、ω∈[-2, 2] 范围内，linear 两条都没有发散，MLP 分别在第 13 步和第 12 步发散。

你先说还是我先说？

---

**Researcher:** 我先说：seed 0 和 1 最差的都是 |θ0|>2 的起点，超出训练范围了，两个模型都外推不了。seed 2 的 MLP 在训练范围内也发散，我猜是这个 seed 的 MLP 没训好。

**Claude:**

我的读法：seed 0 和 1 那部分我们看法一样，seed 2 是两件事叠在一起。第一，rollout 11 和 18 只是起点在训练范围内，轨迹在 ω 方向很早就出界了。第二，seed 2 的 MLP 在训练范围内也比另外两个 seed 弱一些。

**轨迹出界。** 我用 `true_step` 把三个 seed 共 60 个测试起点的真实轨迹都算了一遍，没有重新训练模型。先看这两条：

| seed 2 | 起点 (θ0, ω0) | ω 第一次超出 [-2, 2] | ω 绝对值最大 | MLP 发散步 | linear 发散步 |
|---|---|---|---|---|---|
| rollout 11 | (-1.497, -0.458) | 第 6 步 | 4.15，第 12 步 | 13 | null |
| rollout 18 | (-1.330, 0.278) | 第 4 步 | 3.80，第 11 步 | 12 | null |

摆从高处往下落，几步之内角速度就超出了训练用的 ω∈[-2, 2]。到最低点附近 |ω| 最大，MLP 正好在峰值的下一步发散。

linear 没事，有个结构上的原因。这个系统的一步增量对 ω 严格线性，非线性只来自 sin θ，所以 linear 往 ω 方向外推几乎不吃亏。它的短板在 θ 方向：它相当于用一条直线近似 sin θ，而 |θ| 过了 π/2 以后 sin θ 开始往回走，直线就差远了。seed 0 和 1 那几条 |θ0| > 2 的就是这种情况。

**seed 2 的 MLP 本身也不一样。** 同样是轨迹出界，另外两个 seed 的 MLP 扛住了：

- 起点在训练范围内、中途 |ω| 超过 2 的 rollout：seed 0 和 1 的 MLP 一共碰到 14 条，0 条发散，|ω| 峰值最高 4.08。seed 2 的 MLP 碰到 7 条，发散 5 条。
- 整条轨迹都没出界的 rollout：seed 0 和 1 的 MLP 有 10 条，0 条发散。seed 2 的 MLP 有 6 条，其中 rollout 7 和 17 两条小摆幅分别在第 56 步和第 47 步发散。

所以"没训好"和"外推差"可能都有，现在分不开，因为 results.json 没记训练 loss，也没记训练范围内的一步误差。另外，`seed` 同时决定训练数据、测试起点和 MLP 的 `random_state`，"这个 seed 的 MLP"其实混着三个因素。

**指标本身。** 4 个 |θ0| > 2 的起点，两个模型全部发散，8 次里 7 次在第 3 到 5 步。例外是 seed 0 的 rollout 7：MLP 第 16 步发散，到第 60 步误差又回到 0.1316。这不是个例，57 次发散里有 24 次到第 60 步又回到 1.0 以下。也就是说，表里 `error_at_step_60` 的 mean 和 median 只是一条来回振荡的误差曲线上的快照。要比模型，最好把整条误差曲线存下来。

下一步有三个选项：

1. **同一批模型分区测一步误差。** 用同样的数据和 `random_state` 重训这 3 个 MLP，先确认 rollout 指标和 results.json 对得上。然后在两个 held-out 集上算一步误差，一个在训练范围内，一个 θ 在范围内但 2 < |ω| ≤ 4.5。顺手记下 `loss_`、`n_iter_`，看有没有 ConvergenceWarning。它检验的是"没训好"还是"外推差"。如果是没训好，seed 2 在训练范围内的误差应该明显高于 seed 0 和 1。如果是外推差，训练范围内三个 seed 接近，|ω| > 2 那块 seed 2 明显更差。我预计训练范围内略高，|ω| > 2 明显更高。成本：本机 CPU 几秒，写代码 15 分钟左右。
2. **拆开 seed 里的三个随机源。** 做两组对照。一组拿 seed 0、1 的 MLP 去跑 seed 2 的 rollout 11 和 18；另一组固定 seed 2 的训练数据，`random_state` 换成 0 到 9。它检验失败来自起点本身、这批训练数据，还是 MLP 的随机性。如果 seed 0、1 的 MLP 跑这两个起点不发散，起点本身就不是主因。10 个 `random_state` 里只有少数发散，指向随机性；大多数发散，则指向这批训练数据。成本：十几次拟合，不到一分钟，写代码 15 分钟。
3. **把训练范围扩到轨迹真正会去的地方。** ω 采样改成 [-4.5, 4.5]，θ 不动，样本数按面积放大到 4500，保持密度不变。它检验 ω 外推这个解释。如果成立，训练范围内起点的发散应该基本消失，|θ0| > 2 的失败照旧。成本：改两行，几秒跑完。

我倾向先做 1。它用的就是这次的三个模型，一次就能把"没训好"和"外推差"分开，几秒出结果。2 回答 seed 2 是不是偶然，以后要报 MLP 跨 seed 的方差会用到。3 是修法，放在 1 后面做，结果更好解释。你来定。

(Path to the scratch script that recomputed the true trajectories removed. No model was retrained.)
