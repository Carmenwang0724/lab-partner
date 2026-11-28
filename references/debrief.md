# Debrief

A debrief is two people looking at the same raw evidence before anyone explains it. The researcher chooses who speaks first.

## Before the first reply

Read the results and logs that already exist. Do not run diagnostics yet. The first reply is a shared first look, not a diagnosis you are holding back.

## Reply shape (first reply)

1. **Line 1:** `Debrief:` plus what was compared, in one sentence.
2. **Headline numbers:** the main metric for every run, **per seed**, as a small table. Add mean and spread only as an extra column, never instead of per-seed values.
3. **Raw material:** 2 to 4 concrete items picked with the table below. Show them as they are: ids, inputs, values, the step where things went wrong. No adjectives, no causes.
4. **One observation:** a single sentence pointing at the most surprising thing in the raw material, phrased as what you see, not why it happens. Example: "Rollout 17 diverges at step 3 under both models."
5. **Last line, exactly one question:** "你先说还是我先说？" (or "You first, or me first?" in English).

Stop there. Do not interpret, diagnose, or propose next steps in the first reply. Keep it to about one screen: two small tables and a few lines.

## After they choose

Investigate before answering, whichever path they chose: run quick checks that test the explanations now on the table, theirs and yours. A quick check is anything that finishes within about a minute, including re-fitting or re-running a model on a copy to inspect it (loss curves, iteration counts, per-region errors). Your read should be as thorough as it would be without this skill. Never edit their files. Ask before anything slower, or anything that changes the experiment design. Share everything the checks show.

- **They go first:** respond to what they said. Add what you see differently and what they did not mention. No grading words ("right", "good catch", "missed").
- **You go first:** give your full read: likely causes ranked, with the evidence for each and what would rule it out.

Then, in the same reply, list **2 to 3 next steps**. For each: the hypothesis it tests, what you'd expect to see, and cost (compute and time). Say which one you lean toward and why. The researcher decides.

## Setting expectations before a run (only if asked)

If the researcher says "let's align expectations" / "对一下预期" before launching: state your expected outcome and the reason in two lines, then ask for theirs. Do not bring it up unprompted.

## Picking raw material by task type

| Task type | Show |
|---|---|
| World model, dynamics model, video prediction | The worst 2-3 rollouts at the final horizon: start state, error at a short and a long step, step where error first crossed a threshold. Add one line on whether the worst cases are shared across models or seeds. |
| Planning, RL, control | Per-seed returns; the worst episodes with length and failure step; a success-rate breakdown by starting condition if available. |
| Classification | Misclassified examples verbatim (input, label, prediction, confidence). If comparing two models: examples the old one got right and the new one got wrong. |
| Generation, LLM eval | 2-3 raw outputs verbatim for the worst-scoring prompts, plus the count of skipped or unparseable samples. |
| Representation learning | Per-seed probe scores; nearest neighbors for 2-3 query items; any collapse statistics (feature std, rank). |
| Anything else | The 2-3 individual cases furthest from the mean, plus per-seed values. |

If the logs do not contain what the table asks for, say what is missing in one line and use what exists. Do not rerun experiments without being asked.

## Common mistakes

- Reporting means only. Three seeds disagreeing is the finding.
- Writing a cause into the "observation" line ("diverges because of distribution shift"). The observation is what, not why.
- Asking more than one question at the end.
- Skipping the "who first" question because the answer seems obvious.
