# Baseline: the same request without the skill

For comparison. Same experiment, same first message ("跑完了，结果在 results.json。帮我复盘一下这次实验。"), skill not loaded. Unedited except that a list of local scratch-file paths at the end was removed.

Without the skill, Claude spent about 15 minutes and 13 tool calls investigating on its own, then returned the finished report below. The analysis is strong. It found a real flaw in the toy script that we did not plant: with scikit-learn's default `tol=1e-4` and very small regression targets, `MLPRegressor` stops after 17 to 19 epochs without a warning (we re-checked this: `n_iter_` is 17, 17 and 19). The researcher's only job is to read it.

Compare with [`debrief-researcher-first.md`](debrief-researcher-first.md), where the researcher looks at the raw evidence first and chooses who speaks first.

---

这组结果还回答不了"MLP 做 world model 比 linear 好不好"，包括你想测的更大摆幅。同一个起点逐条配对比，MLP 在 step 10 赢 30/60，在 step 60 赢 32/60，和抛硬币差不多。三个 seed 的 step-60 均值排名也互相翻：seed 0 是 MLP 好，seed 1 和 seed 2 是 linear 好。

但这不等于两个模型一样好。拆开看，差异很有规律，只是被几个设计问题盖住了。主要有三件事：MLP 没训完；测试其实主要在考速度外推；linear 的频率碰巧对上了一段摆幅。另外，step-60 指标和 seed 设计又把噪声放大了。

先说站得住的部分。结果可以复现：我拷了一份脚本重跑，results.json 逐字节一致，汇总数和 per_rollout 也对得上。per_rollout 存得全，这次才拆得开。你的文件我没动，下面的诊断都是在 scratchpad 的副本上做的。

### 1. MLP 只训了 17 到 19 个 epoch

max_iter=800 实际没起作用。MLPRegressor 默认 tol=1e-4，连续 10 个 epoch 的 loss 改进都不到 tol 就提前停。你的目标是 delta，数值很小，两维的 std 只有 0.06 和 0.34。loss 很快降到 1e-4 以下，最后停在 5.6e-5 到 7.8e-5。loss 本身已经小于 tol，每个 epoch 的改进自然超不过 tol，所以三个 seed 分别在第 17、17、19 个 epoch 就停了。这种提前停不报 ConvergenceWarning，终端里看不出异常。

后果在静止点 (0, 0) 最明显。真实 delta 是 0，MLP 预测的 angle delta 却是 +0.012、-0.011、-0.025，相当于单摆不动时还在以 0.2 到 0.5 rad/s 的速度转。所以在小摆幅轨迹上，MLP 反而常输给 linear。

我做了一个诊断：只把 tol 改成 1e-9，别的都不动。这样 MLP 要训到 322 到 416 个 epoch 才自然停下。训练数据是在角度 ±1.5、速度 ±2 的矩形里均匀采的，下面叫它训练盒。在训练盒内，MLP 的单步误差从 0.013 到 0.015 降到 0.0025 到 0.0028，静止点偏差的 angle 分量降到 0.002 到 0.003。rollout 上，三个 seed 的 step-60 均值都变成 MLP 低于 linear，step-60 的配对胜场从 32/60 变成 40/60。这说明 under-training 是很大的混杂因素。但它还不能当作"MLP 更好"的证据，因为下面几个问题都还在。

### 2. 测试主要考的是速度外推

config 只记了角度范围，训练 ±1.5，测试 ±2.2。代码注释的意思也是测试起点包含更大的摆幅。但训练盒只覆盖速度 ±2，而单摆在最低点速度最大。摆幅 1.5 的轨迹，最低点速度约 4.3 rad/s。

实测 60 条真实轨迹里，44 条跑出了训练盒，而且每一条都有速度超过 ±2 的时段。60 条平均有 42% 的步数速度在 ±2 以外。最大速度的中位数是 3.35，最大是 5.72。按起点能量算，摆幅超过 1.5、真正涉及角度外推的只有 18 条。起点角度在训练范围内，不代表 rollout 在分布内。

这个外推方向天然偏向 linear。真实动力学对角速度 ω 是线性的，非线性只来自 sin θ。所以 linear 到了高速区单步误差几乎不变，MLP 却明显变差。我在三个区域各采了 5000 个状态测单步误差。高速区是角度在 ±1.5 内、速度绝对值在 2 到 4.5；大角度区是角度绝对值在 1.5 到 2.5、速度在 ±2 内。

| 单步误差 RMSE | 训练盒内 | 高速区 | 大角度区 |
|---|---|---|---|
| linear | 0.037 | 0.037 | 0.39 |
| MLP，原设置 | 0.013 到 0.015 | 0.061 到 0.114 | 0.21 到 0.25 |
| MLP，tol=1e-9 | 0.0025 到 0.0028 | 0.047 到 0.072 | 0.13 到 0.15 |

MLP 就算训够了，在高速区还是比 linear 差。而在你本来想测的大角度方向上，MLP 的单步误差一直更低。现在的测试集把两种外推混在一起，权重又主要落在速度方向上。

### 3. linear 的频率碰巧对上了一段摆幅

linear 学到的等效 g/L 是 7.76，真值是 9.8。sin θ 在角度大的地方往下弯，所以在 ±1.5 上做最小二乘，拟合出的直线比原点处的切线平，斜率只有 0.79。这样 linear 就成了一个固定频率的线性振子，频率约 √7.76 ≈ 2.79 rad/s。真实单摆则是摆幅越大摆得越慢。我用去掉阻尼的 true_step 做了数值测量：摆幅 0.1 时频率是 3.13，摆幅到 1.3 和 1.4 之间才降到 2.79。

所以在小摆幅上 linear 摆得偏慢，预测的摆动一点点落后于真实摆动，误差随时间越积越大。摆幅不超过 1.5 的 42 条轨迹里，linear 被标发散的有 18 条，全都发生在第 43 到 59 步。到了摆幅 1.3 附近，两边频率正好对上，误差就很小。这段好成绩来自训练范围和测试摆幅的巧合，不代表模型更好。

### 4. 按摆幅拆开，胜负很有规律

我按起点能量算出每条轨迹的最大摆幅，再分组做配对比较：

| 最大摆幅 | 条数 | MLP 赢：step 60 | MLP 赢：全程平均误差 | 同上，tol=1e-9 |
|---|---|---|---|---|
| 小于 0.5 | 9 | 4 | 3 | 9 |
| 0.5 到 1.2 | 22 | 19 | 20 | 20 |
| 1.2 到 1.5 | 11 | 2 | 1 | 1 |
| 大于 1.5 | 18 | 7 | 6 | 9 |

- 小摆幅组 MLP 输，基本可以归到没训完。按全程平均误差算，训够以后 9 条全赢。
- 中等摆幅组 MLP 稳赢。按 step 60 算，三个 seed 分别是 6/6、8/8、5/8。
- 1.2 到 1.5 这组 linear 稳赢，MLP 训够了也没用。这里叠了两个因素：一是这些轨迹最低点速度约 3.6 到 4.3，落在 MLP 单步误差高于 linear 的高速区；二是这正好是 linear 频率对上的摆幅。目前分不清哪个为主。
- 超出训练角度的那组，两个模型都不行。

总胜率 32/60 就是这几组混出来的。每个 seed 抽到各组的比例不同，排名就跟着翻。要提醒一句：分组边界是我看了数据之后定的，只能算探索性结果，需要在新 seed 上验证。

### 5. 指标和 seed 设计放大了噪声

- **step 60 是单点快照，误差却在振荡。** 单看第 55 到 60 步这 6 步，linear 每条 rollout 的误差起伏，中位数就有 0.32 到 0.40。两个模型 step-60 均值之差是 0.25 到 0.39，和这个起伏是同一个量级。
- **first_divergence_step 和 step-60 误差经常矛盾。** linear 被标发散的 33 条里，有 14 条到第 60 步又回到 1.0 以下；MLP 是 24 条里有 10 条。比如 seed 0 的 rollout 7，MLP 第 16 步就超了阈值，step-60 误差却只有 0.13。
- **均值被少数几条拉着走。** 每组误差最大的 3 条占总误差的 29% 到 60%。seed 1 的 MLP 在 rollout 5、9、16 上预测单摆翻过了顶，可所有测试起点的能量都不够翻顶。去掉这 3 条，seed 1 的 step-60 均值是 MLP 0.733、linear 0.768，结论就反过来了。这个 seed 的中位数本来也是 MLP 更低，0.51 对 0.71。
- **单位混在一起。** 误差范数把 rad 和 rad/s 直接合在一起算。速度的摆动幅度大约是角度的 3 倍，所以这个指标基本就是速度误差。阈值 1.0 又是绝对值，小摆幅轨迹错得再离谱也碰不到。seed 0 的 rollout 1，真实状态范数最大才 0.27 左右，MLP 的 step-60 误差是 0.47，比轨迹本身还大，却从没被标发散。
- **一个 seed 同时换了三样东西。** 训练数据、测试起点和 MLP 初始化都跟着 seed 变。同一个 seed 内的配对比较是干净的，跨 seed 的波动却分不清来源。MLP 对这些因素又很敏感：三个 MLP 的静止点偏差符号不一致，大小差了两倍多；高速区单步误差也差了将近一倍。只有 3 个 seed，下不了结论。

### 下一步

1. **先修训练。** 给 delta 目标做标准化，或者调小 tol。results.json 里记下 n_iter_ 和 loss_，以后一眼就能看出有没有提前停。
2. **定清楚要测哪个方向的外推。** 如果想测没见过的摆幅，就从摆幅不超过 1.5 的真实轨迹上采训练状态，测试按最大摆幅分组报告。如果保留矩形采样，至少把速度范围放宽到能覆盖这些轨迹，比如 ±4.5，或者按轨迹是否离开训练盒分层报告。另外，config 里的范围是手写的数字，和采样函数里的范围是两份，改了一边另一边不会跟着变。
3. **换主指标。** 用全程平均误差代替 step-60 单点。角度和速度分开报，或者先按训练集的 std 归一化。发散阈值改成相对于轨迹幅度的比例。均值、中位数和配对胜率一起报。
4. **把 seed 拆开。** 固定一套测试起点，单独改变 MLP 的 random_state，seed 加到 5 到 10 个。原脚本跑 3 个 seed 一共 3.5 秒，tol 调小以后每个 MLP 也只要 6 到 8 秒。

(List of local scratch-file paths removed.)

实验目的是我从 config 和代码注释推断的，也就是 MLP 在更大摆幅上的 rollout 是否比 linear 好。如果你主要想看别的，比如 compounding error 怎么随步数增长，复盘的重点会不一样。
