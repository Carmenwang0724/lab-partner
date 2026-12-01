"""Tiny world-model experiment used to demo the lab-partner skill.

Learns one-step dynamics of a damped pendulum with two models
(linear regression and a small MLP), then rolls each model out
open-loop for 60 steps from held-out start states. Runs in a few
seconds on a laptop CPU.
"""

import json
from pathlib import Path

import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.neural_network import MLPRegressor

TIME_STEP = 0.05
DAMPING = 0.1
GRAVITY_OVER_LENGTH = 9.8
ROLLOUT_HORIZON = 60
SEEDS = [0, 1, 2]
TRAIN_TRANSITIONS = 2000
TEST_START_STATES = 20
DIVERGENCE_THRESHOLD = 1.0


def true_step(state):
    angle, angular_velocity = state[..., 0], state[..., 1]
    angular_acceleration = -GRAVITY_OVER_LENGTH * np.sin(angle) - DAMPING * angular_velocity
    next_angular_velocity = angular_velocity + TIME_STEP * angular_acceleration
    next_angle = angle + TIME_STEP * next_angular_velocity
    return np.stack([next_angle, next_angular_velocity], axis=-1)


def sample_training_data(random_generator):
    # Training states cover small and medium swings only
    angles = random_generator.uniform(-1.5, 1.5, size=TRAIN_TRANSITIONS)
    angular_velocities = random_generator.uniform(-2.0, 2.0, size=TRAIN_TRANSITIONS)
    states = np.stack([angles, angular_velocities], axis=-1)
    next_states = true_step(states)
    return states, next_states - states


def sample_test_starts(random_generator):
    # Test starts include some larger swings than training ever saw
    angles = random_generator.uniform(-2.2, 2.2, size=TEST_START_STATES)
    angular_velocities = random_generator.uniform(-2.5, 2.5, size=TEST_START_STATES)
    return np.stack([angles, angular_velocities], axis=-1)


def rollout(model, start_state):
    predicted_states = [start_state]
    true_states = [start_state]
    for _ in range(ROLLOUT_HORIZON):
        predicted_delta = model.predict(predicted_states[-1][None, :])[0]
        predicted_states.append(predicted_states[-1] + predicted_delta)
        true_states.append(true_step(true_states[-1]))
    return np.array(predicted_states), np.array(true_states)


def first_divergence_step(errors):
    over_threshold = np.nonzero(errors > DIVERGENCE_THRESHOLD)[0]
    return int(over_threshold[0]) if len(over_threshold) else None


def evaluate(model, test_starts):
    per_rollout = []
    for index, start_state in enumerate(test_starts):
        predicted, true = rollout(model, start_state)
        errors = np.linalg.norm(predicted - true, axis=-1)
        per_rollout.append({
            "rollout_index": index,
            "start_angle": round(float(start_state[0]), 3),
            "start_angular_velocity": round(float(start_state[1]), 3),
            "error_at_step_10": round(float(errors[10]), 4),
            "error_at_step_60": round(float(errors[ROLLOUT_HORIZON]), 4),
            "first_divergence_step": first_divergence_step(errors),
        })
    return per_rollout


def build_models(seed):
    return {
        "linear": LinearRegression(),
        "mlp": MLPRegressor(hidden_layer_sizes=(64, 64), max_iter=800, random_state=seed),
    }


def main():
    results = {"config": {
        "rollout_horizon": ROLLOUT_HORIZON,
        "divergence_threshold": DIVERGENCE_THRESHOLD,
        "train_angle_range": [-1.5, 1.5],
        "test_angle_range": [-2.2, 2.2],
    }, "runs": []}

    for seed in SEEDS:
        random_generator = np.random.default_rng(seed)
        states, deltas = sample_training_data(random_generator)
        test_starts = sample_test_starts(random_generator)
        for model_name, model in build_models(seed).items():
            model.fit(states, deltas)
            per_rollout = evaluate(model, test_starts)
            step_10_errors = [row["error_at_step_10"] for row in per_rollout]
            step_60_errors = [row["error_at_step_60"] for row in per_rollout]
            results["runs"].append({
                "seed": seed,
                "model": model_name,
                "mean_error_at_step_10": round(float(np.mean(step_10_errors)), 4),
                "mean_error_at_step_60": round(float(np.mean(step_60_errors)), 4),
                "median_error_at_step_60": round(float(np.median(step_60_errors)), 4),
                "per_rollout": per_rollout,
            })
            print(f"seed={seed} model={model_name} "
                  f"step10={np.mean(step_10_errors):.4f} step60={np.mean(step_60_errors):.4f}")

    output_path = Path(__file__).parent / "results.json"
    output_path.write_text(json.dumps(results, indent=2))
    print(f"wrote {output_path}")


if __name__ == "__main__":
    main()
