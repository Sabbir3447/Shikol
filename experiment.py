"""Reproducible CPU experiment: Gaussian-noise augmentation for sklearn Digits."""
import time
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from inference import DigitRecognizer


SEED = 42
EVAL_NOISE_STD = 0.20
AUGMENTATION_STDS = (0.10, 0.15, 0.20, 0.25, 0.30)
MAX_ACCEPTED_ERROR_RATE = 0.05  # validation selection rule, fixed before test evaluation


def add_noise(x, std, seed=SEED):
    rng = np.random.default_rng(seed)
    return np.clip(x + rng.normal(0.0, std, size=x.shape), 0.0, 1.0)


def confidence_and_prediction(model, x):
    probabilities = model.predict_proba(x)
    indices = np.argmax(probabilities, axis=1)
    return model.classes_[indices].astype(int), probabilities[np.arange(len(x)), indices]


def accuracy(model, x, y):
    return float(np.mean(model.predict(x) == y))


def choose_threshold(y_true, predictions, confidences):
    """Maximize ACCEPT coverage subject to <=5% error among accepted validation cases."""
    candidates = sorted(set(float(v) for v in confidences))
    valid = []
    for threshold in candidates:
        accepted = confidences >= threshold
        count = int(accepted.sum())
        if count == 0:
            continue
        errors = int(np.sum(predictions[accepted] != y_true[accepted]))
        if errors / count <= MAX_ACCEPTED_ERROR_RATE:
            valid.append((count, threshold, errors))
    if not valid:
        return 1.0  # all cases are REVIEW unless confidence is exactly 1
    # Highest coverage; for equal coverage, use the lower threshold.
    count, threshold, _ = max(valid, key=lambda item: (item[0], -item[1]))
    return float(threshold)


def mean_latency_ms(model, x):
    # Warm up once, then time the first 20 clean validation images individually.
    model.predict_proba(x[:1])
    timings = []
    for row in x[:20]:
        start = time.perf_counter()
        model.predict_proba(row.reshape(1, -1))
        timings.append((time.perf_counter() - start) * 1000.0)
    return float(np.mean(timings))


def main():
    digits = load_digits()
    case_ids = np.arange(len(digits.target))
    x = digits.data.astype(np.float64) / 16.0
    y = digits.target.astype(int)

    # Required two-stage stratified split; keep original dataset row IDs.
    ids_rem, ids_test = train_test_split(
        case_ids, test_size=0.20, stratify=y, random_state=SEED
    )
    ids_train, ids_val = train_test_split(
        ids_rem, test_size=0.25, stratify=y[ids_rem], random_state=SEED
    )
    ids_train, ids_val, ids_test = (
        np.sort(ids_train), np.sort(ids_val), np.sort(ids_test)
    )

    x_train, y_train = x[ids_train], y[ids_train]
    x_val, y_val = x[ids_val], y[ids_val]
    x_test, y_test = x[ids_test], y[ids_test]

    # Fresh generator with seed 42 for each split, as specified.
    x_val_noisy = add_noise(x_val, EVAL_NOISE_STD, seed=SEED)
    x_test_noisy = add_noise(x_test, EVAL_NOISE_STD, seed=SEED)

    baseline = LogisticRegression(max_iter=1000, random_state=SEED)
    baseline.fit(x_train, y_train)

    # Tune augmentation standard deviation on validation noisy accuracy only.
    tuning_rows = []
    candidate_models = {}
    for aug_std in AUGMENTATION_STDS:
        x_aug = add_noise(x_train, aug_std, seed=SEED)
        x_combined = np.vstack((x_train, x_aug))
        y_combined = np.concatenate((y_train, y_train))
        candidate = LogisticRegression(max_iter=1000, random_state=SEED)
        candidate.fit(x_combined, y_combined)
        score = accuracy(candidate, x_val_noisy, y_val)
        tuning_rows.append((score, -aug_std, aug_std))
        candidate_models[aug_std] = candidate

    # Deterministic tie-break: choose the smaller augmentation std.
    _, _, selected_aug_std = max(tuning_rows)
    proposed = candidate_models[selected_aug_std]

    # Select threshold from proposed model's noisy validation predictions.
    val_pred_noisy, val_conf_noisy = confidence_and_prediction(proposed, x_val_noisy)
    threshold = choose_threshold(y_val, val_pred_noisy, val_conf_noisy)
    recognizer = DigitRecognizer(proposed, threshold)

    # Freeze model and threshold above; only now evaluate held-out test data.
    metrics = [
        ("Baseline", accuracy(baseline, x_val, y_val), accuracy(baseline, x_val_noisy, y_val),
         accuracy(baseline, x_test, y_test), accuracy(baseline, x_test_noisy, y_test),
         mean_latency_ms(baseline, x_val)),
        ("Proposed", accuracy(proposed, x_val, y_val), accuracy(proposed, x_val_noisy, y_val),
         accuracy(proposed, x_test, y_test), accuracy(proposed, x_test_noisy, y_test),
         mean_latency_ms(proposed, x_val)),
    ]

    print("Split sizes:", len(ids_train), len(ids_val), len(ids_test))
    print(f"Selected augmentation std (validation noisy accuracy): {selected_aug_std:.2f}")
    print(f"Selected ACCEPT threshold: {threshold:.6f}")
    print("\nMetrics (accuracy is a fraction; latency is ms/image):")
    print(f"{'Method':<12} {'Val clean':>10} {'Val noisy':>10} "
          f"{'Test clean':>11} {'Test noisy':>11} {'Latency ms':>12}")
    for row in metrics:
        print(f"{row[0]:<12} {row[1]:>10.4f} {row[2]:>10.4f} "
              f"{row[3]:>11.4f} {row[4]:>11.4f} {row[5]:>12.4f}")

    accepted = val_conf_noisy >= threshold
    review_count = int((~accepted).sum())
    accepted_errors = int(np.sum(val_pred_noisy[accepted] != y_val[accepted]))
    print(f"\nNoisy validation REVIEW count: {review_count}/{len(y_val)}")
    print(f"Incorrect among ACCEPTed noisy validation cases: {accepted_errors}/"
          f"{int(accepted.sum())} ACCEPTed")

    # Show three distinct validation cases, prioritizing baseline errors.
    base_val_pred, base_val_conf = confidence_and_prediction(baseline, x_val)
    prop_val_pred, prop_val_conf = confidence_and_prediction(proposed, x_val)
    base_noisy_pred, base_noisy_conf = confidence_and_prediction(baseline, x_val_noisy)
    prop_noisy_pred, prop_noisy_conf = val_pred_noisy, val_conf_noisy
    baseline_error_positions = np.flatnonzero(base_val_pred != y_val)
    chosen = list(baseline_error_positions[:1])
    for pos in range(len(y_val)):
        if pos not in chosen and len(chosen) < 3:
            chosen.append(pos)
    print("\nThree validation examples:")
    print("case_id true | baseline clean pred/conf | proposed clean pred/conf | "
          "baseline noisy pred/conf | proposed noisy pred/conf | decision")
    for p in chosen:
        decision = "ACCEPT" if prop_noisy_conf[p] >= threshold else "REVIEW"
        print(f"{ids_val[p]:6d} {y_val[p]:4d} | "
              f"{base_val_pred[p]:2d}/{base_val_conf[p]:.3f} | "
              f"{prop_val_pred[p]:2d}/{prop_val_conf[p]:.3f} | "
              f"{base_noisy_pred[p]:2d}/{base_noisy_conf[p]:.3f} | "
              f"{prop_noisy_pred[p]:2d}/{prop_noisy_conf[p]:.3f} | {decision}")

    # Product demos: one confident clean sample, one REVIEW sample, one invalid input.
    clean_demo_pos = int(np.argmax(prop_val_conf))
    print("\nProduct demo A — clean:")
    print(recognizer.predict(x_val[clean_demo_pos].reshape(8, 8)))

    review_positions = np.flatnonzero(~accepted)
    print("\nProduct demo B — noisy/uncertain:")
    if len(review_positions):
        p = int(review_positions[0])
        print(f"case_id={ids_val[p]}, true={y_val[p]}, result=",
              recognizer.predict(x_val_noisy[p].reshape(8, 8)))
    else:
        print("No validation noisy case was assigned REVIEW by the selected rule.")

    print("\nProduct demo C — invalid input:")
    try:
        recognizer.predict(np.full((8, 8), 1.2, dtype=float))
    except (TypeError, ValueError) as exc:
        print(f"{type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()
