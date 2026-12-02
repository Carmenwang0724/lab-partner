# Examples

Real outputs recorded while testing the skill in Claude Code, November 2026. Each file says what was asked. Nothing was rewritten; local scratch-file paths were removed.

| File | Mode | Language |
|---|---|---|
| [`debrief-claude-first.md`](debrief-claude-first.md) | debrief, researcher says "you go first", then saves a field note | Chinese |
| [`debrief-researcher-first.md`](debrief-researcher-first.md) | debrief, researcher gives their read first | Chinese |
| [`baseline-without-skill.md`](baseline-without-skill.md) | the same debrief request with the skill not loaded | Chinese |
| [`lineage.md`](lineage.md) | lineage | English |
| [`taste.md`](taste.md) | taste | Chinese |
| [`craft.md`](craft.md) | craft | English |

## The toy experiment

[`toy-experiment/run_experiment.py`](toy-experiment/run_experiment.py) learns the one-step dynamics of a damped pendulum with linear regression and a small MLP, then rolls both out open-loop for 60 steps from 20 start states, for 3 seeds. It needs only numpy and scikit-learn and runs in a few seconds on a laptop.

```bash
python3 examples/toy-experiment/run_experiment.py
```

It has a flaw we did not plant and left in on purpose because it makes a good debrief: with scikit-learn's default `tol=1e-4` and small regression targets, `MLPRegressor` stops after 17 to 19 epochs without any warning. Training starts also cover only |angular velocity| ≤ 2, while many test trajectories swing faster than that.
