# lab-partner

一个 Claude Code skill。它让 Claude 像实验室里的同门一样跟你讨论，而不是直接把做好的答案递给你。

[English](README.md)

## 为什么做这个

现在 AI 能写代码、跑实验、写总结。如果你每次只看总结，做研究需要的那些直觉就长不出来：注意到哪条 rollout 不对劲，知道谁已经试过你的想法，认出一篇论文里的巧妙设计，知道什么问题该用什么工具。

lab-partner 不减少 Claude 干的活，只改变它跟你讨论的方式。它先给原始证据再给解读，查清一个方向背后的人和历史并附真实链接，拆开一篇论文里最关键的那一步设计，讲清一次修复背后的工程思路。不考你，也不打分。

## 四个功能和一本手记

| 你说 | 你会得到 |
|---|---|
| `debrief` / 复盘 | 逐 seed 的数值，加上最能说明问题的 2 到 4 个原始案例，比如最差的 rollout、分错的样本、最差的输出。然后只问一句：你先说还是我先说？之后给 2 到 3 个下一步，带成本和 Claude 的倾向，由你决定。 |
| `lineage` / 脉络 | 联网查出来的方向地图：时间线、目前活跃的组和各自看重什么、还在争的问题、最该先读的两篇。每条都带链接，没查实的会标出来。 |
| `taste` / 巧思 | 一篇论文或你自己的方法里最巧的那一步设计，普通做法会卡在哪里，作者付出了什么代价，以及能搬到别处用的套路。 |
| `craft` / 工程 | 仓库结构、存储、系统、命令行工具这类问题：属于哪一类问题，通常怎么解，为什么选这个工具而不是更轻或更重的那个。最多五行。 |
| `note this` / 记一下 | 把你的想法用你自己的话追加到 `FIELD_NOTES.md`。 |

为什么要问「你先说还是我先说」？先听到别人的解读，自己的判断就会被带过去。有时候你想自己先读一遍证据，有时候只想直接听答案。每次你自己选，什么都不记录。

## 用起来是什么样

测试用的是一个很小的 world model 实验（[脚本](examples/toy-experiment/run_experiment.py)）：在单摆上比较 linear 和 MLP 两个动力学模型，rollout 60 步，3 个 seed。研究者说：「跑完了，结果在 results.json。帮我复盘一下这次实验。」

**不装 skill 时**，Claude 自己查了大约 15 分钟，交回一份分五节的完整报告，附四个下一步。报告质量不错，但研究者只需要读。（[全文](examples/baseline-without-skill.md)）

**装了 skill 后**，第一条回复是逐 seed 的数值表、四条原始 rollout、一句只陈述事实的观察，最后问一句：

> seed 2 的 #11 和 #18 起点都在训练范围内，MLP 分别在第 13、12 步越过阈值，linear 在这两条上 60 步都没越过。
>
> 你先说还是我先说？

研究者先说的话，Claude 顺着研究者的判断补充，把两边的解释都快速验证一遍，再列下一步和成本。研究者说「你先讲」的话，Claude 给出的分析和不装 skill 时一样深入：测试里它花几秒重新 fit 了模型，发现 MLP 只训了 17 到 19 个 epoch 就悄悄停了。（[研究者先说](examples/debrief-researcher-first.md)，[Claude 先说](examples/debrief-claude-first.md)）

lineage、taste、craft 的例子见 [`examples/`](examples/)。

## 安装

```bash
git clone https://github.com/Carmenwang0724/lab-partner ~/.claude/skills/lab-partner
```

重启 Claude Code 即可。上面的中英文说法都能触发。回复跟随你用的语言，技术术语保留英文。

## 搭配使用

- Claude Code 自带的 **Learning** 输出样式：Claude 会留出 `TODO(human)`，让你自己写核心代码。
- **Explanatory** 输出样式：Claude 边写代码边解释实现思路。

lab-partner 不重复这两个功能。

## 许可

MIT
