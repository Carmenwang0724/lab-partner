# Taste

Real output from testing, unedited. Same conversation as [`lineage.md`](lineage.md); the researcher switched to Chinese, so the reply switched too. The agent read the full RSS 2023 paper before answering.

---

**Researcher:** 巧思：Diffusion Policy 这篇（Chi et al., RSS 2023），最巧的那一步是什么？

**Claude:**

Taste：[Diffusion Policy: Visuomotor Policy Learning via Action Diffusion](https://roboticsproceedings.org/rss19/p026.html)

我读的是 RSS 2023 proceedings 版全文，下面的节号、图号、表号都按这一版。[arXiv v5](https://arxiv.org/abs/2303.04137) 是 IJRR 扩展版，编号和这一版对不上。

**最巧的一步：一次生成一整段 action sequence，只执行前一截就重新生成。**
每次决策时，policy 看最近 To=2 帧观测，去噪生成未来 Tp=16 步的动作。它只执行前 Ta=8 步，然后重新观测、重新生成。定义在 Sec. II-C 和图 3a，取值在附录表 VI。同一段里的动作出自同一次采样，所以只会走一个 mode。diffusion 的作用是让这么高维的输出采得出来。Push-T 的动作只有 2 维，一段就是 32 维；robomimic 的单臂任务一段就上百维。作者在结论里列关键设计，第一条就是这个 receding-horizon 预测（Sec. IX）。

**普通做法：每一步独立采一个动作。**
每步看一眼新观测再决定，这是控制上最自然的默认。论文对比的 LSTM-GMM 每步输出一个高斯混合，BET 每步先选 k-means 的 bin 再加 offset，两者都能表达多峰。问题出在每一步都重新选，Sec. IV-C 写了两处：
- 相邻两步可能抽到不同的 mode。Push-T 里 T 块从左边绕、从右边绕都对，BET 在两条路线之间来回抖，一直不选定（图 4）。
- 遥操作数据里有停顿，倒酱这种任务还必须停。单步 policy 容易学成停在原地。实机 Push-T 里 LSTM-GMM 20 次有 8 次卡在 T 块旁边，作者认为没删停顿数据是原因之一（Sec. VI-A）。

那为什么不直接让 GMM 输出整段？GMM 和 k-means 要事先定好 mode 的个数，整段动作的组合会爆炸。IBC 则很难在高维、不光滑的能量面上采样（Sec. IV-C 第一段）。

这一步值多少，论文在同一个 diffusion 模型里量过。图 6 左把 action horizon 设成 1，等于每步重新采样一次。这时 Square 的成功率比最好的 8 步低约 0.27，这个数是我读图估的。

**代价：段内开环。**
执行这 8 步时 policy 不看新观测。实机 policy 跑在 10 Hz，等于每次开环 0.6 到 0.8 秒。action horizon 拉到 128，Square 低约 0.5，作者最后取 8（Sec. V-C）。另外每次决策都要迭代去噪，实机用 DDIM 后在 3080 上约 0.1 秒一次（Sec. III-D）。Sec. VIII 也承认，靠 action sequence 摊薄延迟，未必撑得住高频控制。

两种情况下这个选择不再划算。一是环境在零点几秒内就会变，开环那一段来不及反应。二是演示来自 Markov 的脚本 oracle 而不是人。Block Push 就是这样：表 VI 里它的 Ta 是 1，附录 D 也说它的最优 horizon 和人类遥操作任务差得很远。

还有一点是我的推断，论文没讨论：一致性只在段内成立，相邻两段仍可能换 mode，所以衔接处成了新问题。后来 [RTC](https://arxiv.org/abs/2506.07339) 专门处理段与段衔接处的停顿和跳变。

**可以搬走的套路**
逐步采样会在几个等价方案之间来回跳时，就改成一次采一整段、只执行前一截再重采。一致性靠联合采样，闭环靠重采样，执行多长用扫参曲线定。

另外两处也巧，一是观测只当条件、不进去噪的输出（Sec. II-C），二是学 score 绕开 IBC 的配分函数（Sec. IV-D）。想拆哪个再说。
