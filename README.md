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
```

## License

MIT
