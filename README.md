# lab-partner

A Claude Code skill that turns Claude into a peer in your lab instead of a machine that hands you finished answers.

[中文说明](README.zh-CN.md)

## Why

AI can now write the code, run the experiment and summarize the result. If you only ever read the summary, you stop building the instincts that make a researcher: noticing the odd rollout, knowing who already tried your idea, recognizing a clever trick, knowing which tool fits which problem.

lab-partner keeps Claude doing the work, but changes how it talks to you about it. It shows you the raw evidence before its interpretation, maps the people and history behind a direction with real links, unpacks the one design choice that makes a paper work, and explains the engineering playbook behind a fix. No quizzes, no scores.

## Four modes and a notebook

| Say | What you get |
|---|---|
| `debrief` / 复盘 | Per-seed numbers and the 2-4 most telling raw cases (worst rollouts, wrong predictions, bad outputs), then one question: *you first, or me first?* After that, 2-3 next steps with cost and Claude's pick. You decide. |
| `lineage` / 脉络 | A searched, linked map of a research direction: timeline, active groups and what each optimizes for, open disagreements, two papers to read first. Anything unverified is marked. |
| `taste` / 巧思 | The single cleverest design choice in a paper (or your own method), the naive version and where it breaks, the trade-off, and the reusable trick. |
| `craft` / 工程 | For repo layout, storage, systems, CLI tools: problem class, usual playbook, why this tool over a lighter and a heavier option. Five lines max. |
| `note this` / 记一下 | Appends your insight, in your words, to `FIELD_NOTES.md`. |

Why "you first, or me first?" Hearing an expert's reading first anchors yours. Some days you want to practice reading the evidence cold; some days you just want the answer. You choose each time, and nothing is recorded.

## What it looks like

### Lineage

Asked "lineage: diffusion policies for robot manipulation. Who's pushing this and how did we get here?", Claude searched the web, opened the sources, and came back with a timeline from Implicit BC (2021) through Diffusion Policy (Chi et al., RSS 2023) to TRI's Large Behavior Models (2025), four active groups and what each optimizes for, three open fights, and two papers to read first. Every claim carries a link. One of the open fights:

> *Distribution or iteration?* Chi et al. lead with multimodality. [OpenVLA-OFT](https://arxiv.org/abs/2502.19645) (RSS 2025) gets 95.3% on LIBERO with L1 regression vs 95.4% with a diffusion head, at far lower latency. [Much Ado](https://arxiv.org/abs/2512.01809) traces the gain to supervised iterative steps plus some noise, not to multimodality. [He et al.](https://arxiv.org/abs/2505.05787) (ICLR 2026) argue that with little data, Diffusion Policy acts as a lookup table over training chunks.

We spot-checked four of the most error-prone claims against the sources; all four held up. ([full output](examples/lineage.md))

### Debrief, with and without the skill

A tiny world-model experiment ([script](examples/toy-experiment/run_experiment.py)): linear vs MLP dynamics models on a pendulum, 60-step rollouts, 3 seeds. The researcher types "Ran it, results are in results.json. Debrief this with me." (in Chinese, so Claude replies in Chinese).

**Without the skill**, Claude investigates on its own for about 15 minutes and returns a five-section finished report with four next steps. It is a good report. The researcher's only job is to read it. ([full output](examples/baseline-without-skill.md))

**With the skill**, the first reply is a per-seed table, four raw rollouts (start state, error at steps 10 and 60, step where error first crossed 1.0), one observation stated as a fact, and one question:

> seed 2 的 #11 和 #18 起点都在训练范围内，MLP 分别在第 13、12 步越过阈值，linear 在这两条上 60 步都没越过。
>
> 你先说还是我先说？
>
> *(Seed 2's rollouts 11 and 18 start inside the training range. The MLP crosses the threshold at steps 13 and 12; linear never does. You first, or me first?)*

If the researcher goes first, Claude responds to their reading, runs quick checks on both views, and lists next steps with costs. If they say "you go first", Claude's read is as thorough as the no-skill report: in testing it re-fit the models in seconds and found that the MLPs had silently stopped training after 17 to 19 epochs. ([researcher first](examples/debrief-researcher-first.md), [Claude first](examples/debrief-claude-first.md))

More, including taste and craft: [`examples/`](examples/)

## Install

```bash
git clone https://github.com/Carmenwang0724/lab-partner ~/.claude/skills/lab-partner
```

Restart Claude Code. The skill triggers on the phrases above in English or Chinese. Replies follow your language; technical terms stay in English.

## Pairs well with

- **Learning output style** (built into Claude Code): Claude leaves `TODO(human)` spots for you to write the core lines yourself.
- **Explanatory output style**: Claude explains implementation choices as it codes.

lab-partner does not duplicate either.

## Files

```
SKILL.md                    persona rules and mode router
references/debrief.md       what raw evidence to show per task type
references/lineage.md       sourcing rules and map shape
references/taste.md
references/craft.md
references/field-notes.md
examples/                   real outputs from testing
```

## License

MIT
