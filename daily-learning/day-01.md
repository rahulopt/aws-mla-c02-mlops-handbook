# Day 01 — Storage, ingestion and feature engineering

Status: study material and worked local experiments prepared; learner reading and assessment pending. Scope: Domain 1 tasks 1.1–1.2 of the study handbook. Feature Store, data quality and GenAI data preparation are covered on Day 02.

## 1. Storage and ML I/O

| Service | Internal model | When to choose | Limitation |
|---|---|---|---|
| S3 | Objects addressed by bucket and key, accessed via APIs | Durable datasets, checkpoints, model artifacts | Not a native POSIX filesystem |
| EBS | Network-attached block volume with a filesystem managed by the OS | Instance-local-style training scratch and repeated reads | AZ attachment constraints; not generally shared across training workers |
| EFS | Shared elastic NFS filesystem | Several Linux workers requiring a shared filesystem | Benchmark latency and throughput for intensive training |
| FSx for Lustre | Parallel filesystem distributing data and metadata operations | Large repeated or distributed training reads | Provisioning, capacity and cost; benchmark before choosing |

Training time is constrained by data delivery, compute and synchronization. With overlapping I/O and compute, idealized batch time is approximately max(I/O time, compute time); without overlap it is their sum. For a 15 TB dataset read once across a cluster at 5 GB/s, the ideal sequential read takes 3,000 seconds (50 minutes), ignoring overhead. Re-reading 40 times would be 2,000 minutes if every epoch reads from that same bottleneck without caching. More GPUs do not fix insufficient throughput. Diagnose CPU decoding, small files, network, disk and worker synchronization separately.

## 2. SageMaker training input modes

| Mode | Mechanism | Choose when | Watch out |
|---|---|---|---|
| File | Downloads assigned S3 input objects to local storage before training | Repeated random reads and enough local space | Startup delay and disk capacity |
| Pipe | Streams S3 bytes through named pipes | Compatible sequential streaming readers | Not ordinary seekable file access; algorithm support matters |
| FastFile | Exposes S3 objects through a filesystem interface; reads on demand | File-based readers, avoiding complete upfront download | Access pattern, small-file overhead and support constraints |
| FSx for Lustre input | Shared high-throughput filesystem mounted by training workers | Repeated distributed reads or data larger than convenient local disk | Cost and provisioning |

![SageMaker training input modes](../architectures/day-01/sagemaker-training-input-modes.svg)

*Figure 1. File, Pipe and FastFile differ in how S3 data reaches the training container.*

Data distribution: FullyReplicated supplies the complete channel to each training instance; ShardedByS3Key distributes S3 objects across instances. For 80 equal objects and 4 workers, an ideal balanced assignment is 20 objects each. Uneven object sizes can cause stragglers; fewer objects than workers can leave workers without input. Input sharding is not gradient synchronization: the training algorithm still needs appropriate distributed sampling and communication.

## 3. Batch and streaming ingestion

| Service | Working mechanism | Use |
|---|---|---|
| Glue / EMR Spark | Distributed batch tasks and partitions; shuffles for some joins and aggregations | Historical transactions, large joins and curated features |
| Kinesis Data Streams | Partition keys route records to shards; consumers track progress | Ordered event processing within appropriate shard/partition boundaries |
| MSK | Kafka topics, partitions, offsets, consumer groups | Kafka-compatible durable event ingestion |
| Managed Service for Apache Flink | Stateful stream operators, event-time windows, watermarks and checkpoints | Rolling features, late events and stateful aggregation |
| Lambda | Event-triggered stateless compute (external state when needed) | Lightweight validation and routing |
| Data Firehose | Managed buffering and delivery to destinations | Deliver streams to S3, with supported transformations/format conversion |
| Athena | SQL queries over data in S3 and catalog metadata | Ad hoc analytics, feature exploration |

Event time = when business event occurred. Processing time = when the system processes it. Watermarks estimate event-time progress; late arrivals need an explicit policy. Checkpoints preserve operator progress/state, but retries can replay records; end-to-end exactly-once requires compatible source, processing and sink semantics. Deduplicate stable event IDs and write idempotently. Choose partition keys that distribute load; monitor lag, skew, throttling and small files.

![Streaming feature preparation architecture](../architectures/day-01/streaming-feature-preparation.svg)

*Figure 2. Streaming feature preparation. Solid arrows indicate primary data flow; dashed red arrow indicates a quarantine route. Glue Data Catalog describes S3 tables for Athena.*

<details>
<summary>Editable Mermaid source</summary>

```mermaid
flowchart LR
  A[Order events] --> B[Kinesis Data Streams]
  B --> C[Flink: validate and deduplicate]
  C --> D[Event-time window]
  D --> E[S3 curated Parquet]
  E --> F[Athena / Glue catalog]
  E --> G[SageMaker training]
  C --> H[Quarantine invalid events]
```

</details>

For inventory features, aggregate quantity per SKU and hour; do not use future events for a historical forecast. Glue handles historical backfills and reconciliation.

## 4. Data formats

| Format | Representation | Trade-off |
|---|---|---|
| CSV | Delimited text rows | Easy to inspect, weak schema, parsing overhead |
| JSON | Nested text records | Flexible, verbose; JSON Lines is convenient for streaming |
| Parquet | Typed columnar binary, row groups and statistics | Compression, column pruning and predicate pushdown where supported |
| ORC | Typed columnar binary, stripes and statistics | Similar analytical advantages; choose engine compatibility |
| RecordIO-Protobuf | Serialized record format | Supported SageMaker algorithm input; not a general lake query format |

Partition pruning skips physical partitions (e.g. date); column pruning skips unneeded columns; predicate pushdown uses compatible readers and metadata to avoid unnecessary reads. Too many tiny partitions/files can make metadata and request overhead dominate. Use sensible partition keys, compact small files and preserve schema.

## 5. Preprocessing and feature engineering

Fit on training data only; apply the fitted transformation unchanged to validation, test and serving. In cross-validation fit it again inside each training fold.

| Technique | Internal working / formula | Example / caution |
|---|---|---|
| Imputation | Estimate missing values from training statistics | Median of 10,20,100 = 20; missingness may itself be informative |
| Standardization | z=(x-mean)/standard deviation | Train 10,20,30: mean 20, population SD 8.165; x=40 maps to 2.449 |
| Min-max scaling | (x-min)/(max-min) | Same train values: x=40 maps to 1.5; clipping is optional, not automatic |
| L2 normalization | Divide each nonzero row vector by its Euclidean norm | [3,4] becomes [0.6,0.8]; differs from feature-wise scaling |
| Log transform | log(1+x) for suitable nonnegative values | Compress positive skew; check domain |
| Binning | Assign values to intervals | Demand bands; loses within-bin detail |
| PCA | Center, optionally scale, eigendecompose covariance or use SVD; project onto top components | Reduces dimensions; fit on training data; components may be harder to interpret |
| One-hot encoding | One indicator per category | Nominal low-cardinality values; handle unknowns |
| Ordinal encoding | Map meaningful ordered values to ordered numbers | Low/medium/high; avoid fake order for nominal categories |
| Target encoding | Replace category by smoothed target statistic | High cardinality; OOF to prevent own-label leakage |
| Embeddings | Learn dense vector representations | High-cardinality/text features; train and evaluate without leakage |

Trees typically do not require scaling; distance-based and regularized models often benefit. PCA maximizes explained variance, not necessarily predictive usefulness. Glue/EMR suit large transforms; Data Wrangler supports ML-oriented preparation; verify availability before using managed tools. Keep preprocessing versioned with the model.

## 6. Smoothed target encoding and OOF

TE(c) = (sum of category targets + m × training prior)/(category count + m). For 3 positives in 4 records, prior 0.20 and m=6, TE=0.42 vs raw mean 0.75. Larger m shrinks toward the prior; unseen categories use the training prior. For a continuous target such as demand, use the same mean-based formula.

Five-fold OOF: split independent training rows into F1–F5. For each held-out fold fit both category statistics and global prior using the other four folds, then transform the held-out rows. Concatenate the OOF values to train the estimator. Fit a final mapping on all training data for validation/test/inference. For grouped or temporal data use group-aware or forward-only splits; initial temporal rows may need a prior from earlier data or exclusion. For outer CV, do this procedure inside each outer training fold, never across the outer validation rows.

![Leakage-safe target encoding architecture](../architectures/day-01/leakage-safe-target-encoding.svg)

*Figure 3. OOF features train the estimator; a full-training encoder transforms held-out and future rows.*

<details>
<summary>Editable Mermaid source</summary>

```mermaid
flowchart TD
  A[Raw dataset] --> B[Train / validation / test split]
  B --> C[Training rows only]
  C --> D[Five-fold OOF encoding]
  D --> E[Fit model on OOF features]
  C --> F[Fit full training encoder]
  F --> G[Transform validation / test / serving]
  G --> H[Evaluate or predict]
  E --> H
```

</details>

## 7. Worked local experiments

[Open the full Day 01 notebook](../domain-01-data-preparation/notebooks/day-01-data-preparation.ipynb). Use synthetic data only. It demonstrates file formats, event deduplication, window aggregation, imputation, scaling, encoding, PCA and OOF leakage checks. The optional Parquet example needs pyarrow. No paid cloud resources are created. AWS-specific behavior is explained and illustrated, not measured by the local lab.

### Executed results

| Experiment | Observed result |
|---|---|
| Illustrative I/O | 50 min per pass at assumed 5 GB/s; 40 uncached passes = 2,000 min (not a benchmark) |
| Event deduplication | 6 input rows → 5 unique events; total quantity 20; replay leaves aggregate unchanged |
| File formats | CSV 107,081 bytes; JSONL 397,062 bytes for the synthetic dataset; Parquet skipped (pyarrow unavailable) |
| Scaling | Standardized 40 to 2.44949; min-max 40 to 1.5; L2 [3,4] to [0.6,0.8] |
| PCA | First component explains approximately 99.958% of training variance in this deliberately correlated example |
| Target encoding | Own-label invariance and unseen-category fallback assertions passed |
| Smoothing | m=1: 0.64; m=6: 0.42; m=100: 0.221154, approaching prior 0.20 |

All eight code blocks ran in order using a shared local Python namespace; outputs are captured in the notebook. Optional Parquet execution and live AWS behavior are not validated. These are assistant-run examples, not learner scores.

## 8. Revision and assessment (later)
- [20-question practice bank](../practice-questions/day-01.md): 10 MCQ + 10 MSQ.
- [Answer key](../practice-questions/day-01-answers.md): consult after answering.
- Record actual lab output, duration, accuracy and mistakes in PROGRESS and mistake log.

## References
- [SageMaker training data access](https://docs.aws.amazon.com/sagemaker/latest/dg/model-access-training-data.html)
- [AWS MLA-C02 exam guide](https://docs.aws.amazon.com/aws-certification/latest/machine-learning-engineer-associate-02/machine-learning-engineer-associate-02.html)
- [Scikit-learn preprocessing](https://scikit-learn.org/stable/modules/preprocessing.html)
