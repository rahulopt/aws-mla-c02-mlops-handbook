# Day 01 — 20 original practice questions

Attempt after completing the notes and notebook. MSQ counts specify exactly how many options to choose. These are learning questions, not actual AWS exam questions.

### Q1 — MCQ
A multi-node training job reads a 15 TB image corpus repeatedly; storage throughput is the bottleneck. Best option to evaluate?

- A. Double GPU count
- B. FSx for Lustre
- C. RDS
- D. More epochs

### Q2 — MCQ
Which input mode exposes S3 files on demand through a filesystem interface?

- A. File
- B. Pipe
- C. FastFile
- D. Batch Transform

### Q3 — MCQ
A training reader consumes a sequential stream from named pipes. Which mode?

- A. Pipe
- B. EFS
- C. File
- D. Batch

### Q4 — MCQ
Which format best supports analytical column projection and row-group statistics?

- A. CSV
- B. JSON
- C. Parquet
- D. Plain text

### Q5 — MCQ
Which service is best suited for stateful event-time rolling order counts?

- A. IAM
- B. Flink
- C. EBS
- D. CloudTrail

### Q6 — MCQ
Training values 10, 20, 30; min-max transform a validation value of 40 without clipping.

- A. 1
- B. 0.5
- C. 1.5
- D. 2

### Q7 — MCQ
A rare category has 3 positive labels among 4, prior .20, smoothing 6. What encoding?

- A. .75
- B. .42
- C. .20
- D. .60

### Q8 — MCQ
A new category is absent in the fitted target encoder. What fallback?

- A. Validation target mean
- B. Training prior
- C. Always zero
- D. Most frequent category label

### Q9 — MCQ
PCA primarily maximizes what in retained directions?

- A. Label accuracy
- B. Variance
- C. Class balance
- D. Number of categories

### Q10 — MCQ
Which event field is best for deduplicating a replayed business order with a stable unique identifier?

- A. Quantity
- B. Processing timestamp
- C. Event ID
- D. Consumer name

### Q11 — MSQ (2)
Which two are true about File mode?

- A. Assigned objects downloaded before training
- B. Requires sufficient local storage
- C. Always streams named pipes
- D. Automatically shards model weights

### Q12 — MSQ (2)
Which two can prevent target leakage during evaluation?

- A. Fit encoder on full dataset
- B. Fit encoder only on training
- C. OOF encoding within outer training folds
- D. Use validation labels for unknown categories

### Q13 — MSQ (2)
Which two statements about sharding are correct?

- A. ShardedByS3Key distributes objects
- B. FullyReplicated distributes disjoint objects
- C. Uneven object sizes can cause stragglers
- D. Input sharding guarantees gradient synchronization

### Q14 — MSQ (3)
Which three are appropriate for resilient ingestion?

- A. Stable event IDs
- B. Checkpoints
- C. Idempotent sink writes
- D. Assume streams alone guarantee exactly once
- E. Remove retries altogether

### Q15 — MSQ (2)
Which two are true of scaling?

- A. StandardScaler uses training statistics
- B. Min-max necessarily clips all test values
- C. L2 row normalization differs from feature scaling
- D. Tree models universally need standardization

### Q16 — MSQ (2)
Which two are correct for nominal SKU IDs and ordered severity?

- A. One-hot suitable for small nominal SKU vocab
- B. Ordinal appropriate for meaningful severity order
- C. Arbitrary integer IDs always preserve distance
- D. Use test targets to encode new SKU

### Q17 — MSQ (2)
Which two explain low GPU utilization?

- A. Slow CPU decoding
- B. Storage throughput limit
- C. More data always fixes it
- D. Increasing epochs necessarily improves throughput

### Q18 — MSQ (2)
Which two describe analytical lake optimizations?

- A. Column pruning skips unused columns
- B. Partition pruning can skip date partitions
- C. Every small file increases throughput
- D. CSV always gives row-group statistics

### Q19 — MSQ (2)
Which two are appropriate for forecasting features?

- A. Use future orders in past features
- B. Respect event availability
- C. Use forward-only splits when appropriate
- D. Randomly mix future and past by default

### Q20 — MSQ (2)
Which two describe storage selection?

- A. EFS provides shared NFS
- B. S3 is a native block device
- C. EBS provides block storage
- D. FSx for Lustre is a relational database
