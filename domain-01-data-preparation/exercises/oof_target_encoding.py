"""Leakage-safe target encoding on independent synthetic rows (standard library)."""
from collections import defaultdict
from math import isclose
from random import Random


def fit_encoder(rows, smoothing=6.0):
    if not rows or smoothing <= 0:
        raise ValueError("Nonempty training rows and positive smoothing required")
    prior = sum(y for _, y in rows) / len(rows)
    sums, counts = defaultdict(float), defaultdict(int)
    for category, y in rows:
        sums[category] += y
        counts[category] += 1
    mapping = {
        c: (sums[c] + smoothing * prior) / (counts[c] + smoothing)
        for c in counts
    }
    return mapping, prior


def out_of_fold(rows, n_folds=5, smoothing=6.0, seed=42):
    if not 2 <= n_folds <= len(rows):
        raise ValueError("Invalid number of folds")
    indices = list(range(len(rows)))
    Random(seed).shuffle(indices)
    folds = [indices[k::n_folds] for k in range(n_folds)]
    encoded = [None] * len(rows)
    for held in folds:
        held_set = set(held)
        train = [row for i, row in enumerate(rows) if i not in held_set]
        mapping, prior = fit_encoder(train, smoothing)
        for i in held:
            encoded[i] = mapping.get(rows[i][0], prior)
    return encoded


if __name__ == "__main__":
    rows = [("A", 1), ("A", 0), ("B", 1), ("B", 1), ("C", 0),
            ("A", 1), ("B", 0), ("C", 0), ("A", 0), ("rare", 1)]
    encoded = out_of_fold(rows)
    assert all(0 <= v <= 1 for v in encoded)
    # Changing the held-out row's own label must not alter its encoding.
    for i, (category, y) in enumerate(rows):
        changed = rows.copy()
        changed[i] = (category, 1 - y)
        assert isclose(out_of_fold(changed)[i], encoded[i])
    mapping, prior = fit_encoder(rows)
    assert isclose(mapping.get("unseen", prior), prior)
    for (category, y), value in zip(rows, encoded):
        print(f"{category:5} target={y} OOF={value:.3f}")
    print(f"Unseen category fallback: {prior:.3f}")
    print("Assertions passed.")
