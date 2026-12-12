# Day 01 — Storage, ingestion and feature engineering

Status: In progress. These are starter notes, not evidence of completed study.

## Objectives
- Explain S3 object storage, EBS block storage, EFS shared NFS, and FSx for Lustre shared parallel filesystem.
- Distinguish File, Pipe and FastFile input modes for SageMaker training.
- Choose batch or streaming ingestion and explain partitioning, retries and idempotency.
- Fit preprocessing only on training data; implement smoothed out-of-fold target encoding.

## First topic: training data access

| Mode | Mechanism | Trade-off |
|---|---|---|
| File | Copies assigned input objects to local training storage before training | Startup and disk overhead; suitable for repeated reads |
| Pipe | Streams S3 data through named pipes | Sequential reader compatibility required |
| FastFile | Exposes objects through a file interface with on-demand reads | Access pattern and small-file overhead matter |
| FSx for Lustre | Shared high-throughput filesystem | Provisioning and cost; benchmark for repeated multi-node reads |

FullyReplicated gives each instance the complete input channel; ShardedByS3Key partitions objects across instances. Sharding inputs does not automatically implement distributed learning.

## Feature engineering and leakage
Split before fitting scalers, imputers or encoders. Reuse fitted parameters for validation and inference. For skewed numerical data, median imputation can be more robust than mean. Standardization uses training mean and standard deviation; min-max scaling uses training minimum and maximum.

Smoothed target encoding for category c:
`TE(c) = (sum(y_c) + m * global_training_mean) / (count(c) + m)`

Example: 3 positive labels out of 4, global prior 0.20, m=6 → (3+1.2)/10 = 0.42. For each held-out training fold, calculate both category statistics and the prior on the other folds only. Fit a final mapping on all training rows for inference; unseen categories fall back to the training prior. Time-dependent data requires time-aware folds rather than random splits.

## Architecture sketch
Order events → Kinesis Data Streams → Flink (windowed aggregates, deduplication using event IDs) → S3 Parquet → Athena. Design for retries and idempotent writes; streaming alone does not guarantee exactly-once behavior.

## Lab
Run the [OOF encoding example](../domain-01-data-preparation/exercises/oof_target_encoding.py). It uses synthetic independent rows and a standard-library implementation. Inspect rare and unseen categories; change smoothing and explain the result.

## Exam drill — pending
1. A 15 TB image dataset is read repeatedly by multiple GPU instances, with storage throughput limiting utilization. What storage option should be evaluated first, and why?
2. Why does fitting a target encoder on all rows before cross-validation leak information?
3. How do File and FastFile differ?

## Actual results
- Study time: pending
- Lab output: pending
- Questions attempted/correct: pending
- Mistakes: pending

## References
- [SageMaker training data access](https://docs.aws.amazon.com/sagemaker/latest/dg/model-access-training-data.html)
- [AWS MLA-C02 exam guide](https://docs.aws.amazon.com/aws-certification/latest/machine-learning-engineer-associate-02/machine-learning-engineer-associate-02.html)
