# Day 01 — Reading guide

No setup or coding required for today's reading. Read the worked materials in order:

1. [Complete notes](day-01.md) — storage, training input modes, ingestion, formats, preprocessing and target encoding (60–75 min).
2. [Worked notebook](../domain-01-data-preparation/notebooks/day-01-data-preparation.ipynb) — inspect code, outputs and assertions (30–45 min).
3. [Practice bank](../practice-questions/day-01.md) and [answer key](../practice-questions/day-01-answers.md) — read as solved examples if desired; reserve scored testing until revision.

## Rapid recall
- Storage access pattern determines I/O performance; more compute cannot fix input starvation.
- File = upfront copy; Pipe = named-pipe stream; FastFile = file interface with on-demand reads.
- Sharding objects does not synchronize model gradients.
- Watermarks estimate event-time progress; checkpoints and idempotent sinks address failure/replay.
- Parquet/ORC are columnar; partition pruning, column pruning and predicate pushdown solve different problems.
- Fit transforms only on training rows; use the same parameters for evaluation and serving.
- PCA retains high-variance directions, not necessarily the most predictive features.
- Smooth rare categories toward a training prior; generate out-of-fold training values without using their labels.
- Chronological/grouped splits must match data dependencies.

## Validation boundary
Eight code blocks executed locally with assertions passing. The optional Parquet branch was skipped because pyarrow could not be installed in the environment. No paid AWS services were deployed or benchmarked. Do not record learner time or scores until actually studied.
