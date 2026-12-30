# Search box benchmark

**Host** munin, 32 logical CPUs, Linux-7.0.0-31-generic-x86_64-with-glibc2.43. **Network** isolated-loopback.  
**Date (UTC)** 2026-12-30. **Books** 1000000.  
**Server CPUs** 0-13,16-29. **Client CPUs** 14-15,30-31.  
**Versions** luxir 0.2.0-dev, meilisearch 1.60.2, typesense 30.2

## Single-client latency (p50 / p95 / p99 ms)

### First-seen / typing / readers (22.8% repeated)

| Run | 1 | 2 | 3 | 4+ | 3+ | all |
| --- | --- | --- | --- | --- | --- | --- |
| luxir/documented/default | 1.68 / 2.04 / 2.04 | 1.56 / 3.20 / 4.04 | 1.37 / 2.71 / 3.54 | 1.44 / 4.20 / 5.87 | 1.43 / 4.16 / 5.84 | 1.44 / 4.15 / 5.84 |
| luxir/documented/inline | 1.57 / 1.72 / 1.72 | 1.54 / 3.20 / 4.00 | 1.34 / 2.47 / 3.02 | 1.35 / 4.02 / 5.68 | 1.35 / 3.99 / 5.64 | 1.36 / 3.98 / 5.63 |
| meilisearch/documented | 1.81 / 2.30 / 2.30 | 1.76 / 4.71 / 5.84 | 1.30 / 2.83 / 4.28 | 1.72 / 4.13 / 6.21 | 1.70 / 4.09 / 6.17 | 1.70 / 4.10 / 6.17 |
| meilisearch/tuned | 2.44 / 3.13 / 3.13 | 1.85 / 5.14 / 7.20 | 2.37 / 6.06 / 8.02 | 3.68 / 8.42 / 11.5 | 3.62 / 8.39 / 11.5 | 3.61 / 8.38 / 11.5 |
| typesense/documented | 1.60 / 9.15 / 9.15 | 2.04 / 9.75 / 30.2 | 1.43 / 9.07 / 14.8 | 2.61 / 23.1 / 56.7 | 2.55 / 22.8 / 56.3 | 2.54 / 22.6 / 56.0 |
| typesense/tuned | 2.22 / 10.7 / 10.7 | 4.20 / 11.2 / 32.1 | 2.18 / 11.7 / 18.8 | 11.4 / 84.1 / 166.9 | 10.9 / 83.5 / 164.6 | 10.8 / 83.1 / 164.6 |
| typesense/documented (caches=on) | 2.06 / 9.48 / 9.48 | 2.07 / 9.90 / 30.4 | 1.53 / 8.97 / 15.9 | 2.71 / 23.3 / 56.6 | 2.64 / 22.8 / 55.9 | 2.63 / 22.8 / 55.7 |

### First-seen / typing / alike (20.6% repeated)

| Run | 1 | 2 | 3 | 4+ | 3+ | all |
| --- | --- | --- | --- | --- | --- | --- |
| luxir/documented/default | 1.74 / 1.97 / 1.97 | 1.37 / 3.06 / 3.40 | 1.22 / 2.52 / 3.90 | 1.51 / 4.34 / 6.20 | 1.50 / 4.32 / 6.17 | 1.50 / 4.31 / 6.17 |
| luxir/documented/inline | 1.36 / 1.95 / 1.95 | 1.34 / 2.72 / 3.12 | 1.20 / 2.37 / 3.44 | 1.43 / 4.15 / 6.09 | 1.42 / 4.13 / 6.05 | 1.42 / 4.13 / 6.05 |
| meilisearch/documented | 1.22 / 3.70 / 3.70 | 1.53 / 4.08 / 4.51 | 1.09 / 2.50 / 5.09 | 1.79 / 4.23 / 6.40 | 1.77 / 4.21 / 6.37 | 1.77 / 4.21 / 6.37 |
| meilisearch/tuned | 1.32 / 4.06 / 4.06 | 1.60 / 5.23 / 5.48 | 2.03 / 5.60 / 7.73 | 3.80 / 8.41 / 11.6 | 3.77 / 8.39 / 11.6 | 3.76 / 8.38 / 11.6 |
| typesense/documented | 1.22 / 3.03 / 3.03 | 1.09 / 8.49 / 9.08 | 1.01 / 7.07 / 16.1 | 2.34 / 23.1 / 50.7 | 2.29 / 22.8 / 50.1 | 2.28 / 22.7 / 50.1 |
| typesense/tuned | 1.67 / 4.78 / 4.78 | 3.29 / 9.46 / 13.5 | 1.81 / 10.3 / 19.2 | 12.4 / 90.1 / 166.7 | 12.1 / 88.9 / 166.3 | 12.1 / 88.7 / 166.3 |
| typesense/documented (caches=on) | 1.20 / 3.32 / 3.32 | 1.07 / 8.61 / 8.86 | 0.98 / 7.41 / 16.0 | 2.35 / 23.1 / 50.7 | 2.29 / 22.7 / 50.3 | 2.29 / 22.7 / 50.3 |

### First-seen / finished / readers (12.5% repeated)

| Run | 1 | 2 | 3 | 4+ | 3+ | all |
| --- | --- | --- | --- | --- | --- | --- |
| luxir/documented/default | - | 3.01 / 3.01 / 3.01 | 0.54 / 1.42 / 1.42 | 1.49 / 3.96 / 5.34 | 1.49 / 3.96 / 5.34 | 1.49 / 3.96 / 5.34 |
| luxir/documented/inline | - | 3.06 / 3.06 / 3.06 | 0.51 / 1.38 / 1.38 | 1.38 / 3.74 / 5.18 | 1.38 / 3.74 / 5.18 | 1.38 / 3.74 / 5.18 |
| meilisearch/documented | - | 1.89 / 1.89 / 1.89 | 0.71 / 1.47 / 1.47 | 1.77 / 3.84 / 5.19 | 1.77 / 3.84 / 5.19 | 1.77 / 3.84 / 5.19 |
| meilisearch/tuned | - | 2.65 / 2.65 / 2.65 | 1.43 / 1.95 / 1.95 | 3.69 / 7.83 / 9.92 | 3.69 / 7.83 / 9.92 | 3.69 / 7.83 / 9.92 |
| typesense/documented | - | 1.32 / 1.32 / 1.32 | 0.45 / 0.86 / 0.86 | 1.73 / 29.1 / 90.2 | 1.73 / 29.1 / 90.2 | 1.72 / 29.1 / 90.2 |
| typesense/tuned | - | 4.65 / 4.65 / 4.65 | 0.83 / 3.74 / 3.74 | 18.2 / 105.4 / 193.8 | 18.2 / 105.4 / 193.8 | 18.2 / 105.4 / 193.8 |
| typesense/documented (caches=on) | - | 1.36 / 1.36 / 1.36 | 0.45 / 0.88 / 0.88 | 1.81 / 29.3 / 91.1 | 1.81 / 29.3 / 91.1 | 1.81 / 29.3 / 91.1 |

### First-seen / finished / alike (10.8% repeated)

| Run | 1 | 2 | 3 | 4+ | 3+ | all |
| --- | --- | --- | --- | --- | --- | --- |
| luxir/documented/default | - | - | 0.59 / 2.11 / 2.11 | 1.56 / 4.00 / 5.47 | 1.56 / 3.99 / 5.47 | 1.56 / 3.99 / 5.47 |
| luxir/documented/inline | - | - | 0.59 / 2.09 / 2.09 | 1.47 / 3.85 / 5.31 | 1.47 / 3.85 / 5.31 | 1.47 / 3.85 / 5.31 |
| meilisearch/documented | - | - | 0.86 / 1.40 / 1.40 | 1.94 / 4.13 / 5.32 | 1.93 / 4.13 / 5.32 | 1.93 / 4.13 / 5.32 |
| meilisearch/tuned | - | - | 1.58 / 7.02 / 7.02 | 4.01 / 7.96 / 9.89 | 4.01 / 7.96 / 9.89 | 4.01 / 7.96 / 9.89 |
| typesense/documented | - | - | 0.35 / 0.93 / 0.93 | 1.66 / 28.9 / 78.6 | 1.66 / 28.8 / 78.6 | 1.66 / 28.8 / 78.6 |
| typesense/tuned | - | - | 1.05 / 2.35 / 2.35 | 22.1 / 108.6 / 192.2 | 22.1 / 108.5 / 192.2 | 22.1 / 108.5 / 192.2 |
| typesense/documented (caches=on) | - | - | 0.38 / 0.99 / 0.99 | 1.72 / 29.1 / 79.0 | 1.72 / 29.1 / 79.0 | 1.72 / 29.1 / 79.0 |

### First-seen / mistyped / readers (56.6% repeated)

| Run | 1 | 2 | 3 | 4+ | 3+ | all |
| --- | --- | --- | --- | --- | --- | --- |
| luxir/documented/default | - | 0.92 / 1.82 / 26.5 | 0.87 / 3.12 / 4.25 | 1.55 / 4.24 / 5.88 | 1.53 / 4.22 / 5.82 | 1.52 / 4.21 / 5.82 |
| luxir/documented/inline | - | 0.91 / 1.85 / 27.0 | 0.87 / 3.06 / 4.05 | 1.46 / 4.06 / 5.56 | 1.45 / 4.05 / 5.53 | 1.44 / 4.05 / 5.53 |
| meilisearch/documented | - | 0.96 / 2.38 / 3.80 | 0.82 / 1.83 / 2.56 | 1.66 / 4.12 / 5.78 | 1.64 / 4.10 / 5.72 | 1.64 / 4.09 / 5.72 |
| meilisearch/tuned | - | 1.03 / 2.33 / 4.63 | 1.90 / 4.05 / 5.38 | 3.50 / 8.01 / 10.7 | 3.48 / 8.00 / 10.7 | 3.46 / 7.98 / 10.7 |
| typesense/documented | - | 0.69 / 4.36 / 33.1 | 0.42 / 2.28 / 6.41 | 3.78 / 28.9 / 69.7 | 3.67 / 28.8 / 69.6 | 3.65 / 28.8 / 69.3 |
| typesense/tuned | - | 2.39 / 8.97 / 33.4 | 0.83 / 6.96 / 23.3 | 13.0 / 99.5 / 181.6 | 12.8 / 97.7 / 181.6 | 12.6 / 97.3 / 181.2 |
| typesense/documented (caches=on) | - | 0.51 / 3.83 / 36.9 | 0.39 / 2.24 / 6.66 | 3.80 / 29.0 / 70.5 | 3.70 / 28.8 / 70.5 | 3.68 / 28.6 / 70.1 |

### First-seen / mistyped / alike (56.1% repeated)

| Run | 1 | 2 | 3 | 4+ | 3+ | all |
| --- | --- | --- | --- | --- | --- | --- |
| luxir/documented/default | - | 0.99 / 1.67 / 1.75 | 0.79 / 3.41 / 4.08 | 1.62 / 4.38 / 6.06 | 1.60 / 4.37 / 6.05 | 1.60 / 4.36 / 6.05 |
| luxir/documented/inline | - | 0.96 / 1.66 / 1.66 | 0.78 / 3.41 / 3.72 | 1.53 / 4.17 / 6.02 | 1.52 / 4.16 / 6.00 | 1.51 / 4.16 / 6.00 |
| meilisearch/documented | - | 0.95 / 1.34 / 1.66 | 0.77 / 1.52 / 2.16 | 1.73 / 4.17 / 5.74 | 1.71 / 4.15 / 5.71 | 1.71 / 4.15 / 5.71 |
| meilisearch/tuned | - | 1.06 / 1.54 / 2.00 | 1.89 / 5.35 / 7.81 | 3.72 / 8.12 / 11.1 | 3.70 / 8.11 / 11.0 | 3.68 / 8.10 / 11.0 |
| typesense/documented | - | 0.71 / 1.61 / 5.08 | 0.45 / 1.49 / 2.18 | 3.83 / 30.0 / 62.2 | 3.74 / 29.8 / 61.5 | 3.72 / 29.7 / 61.5 |
| typesense/tuned | - | 2.58 / 7.23 / 15.2 | 0.74 / 4.50 / 23.7 | 15.1 / 109.7 / 184.9 | 14.9 / 109.0 / 183.8 | 14.8 / 108.8 / 183.8 |
| typesense/documented (caches=on) | - | 0.50 / 2.42 / 3.39 | 0.43 / 1.66 / 2.62 | 3.84 / 30.0 / 65.0 | 3.76 / 29.8 / 63.5 | 3.74 / 29.6 / 63.5 |

### All requests / typing / readers (22.8% repeated)

| Run | 1 | 2 | 3 | 4+ | 3+ | all |
| --- | --- | --- | --- | --- | --- | --- |
| luxir/documented/default | 1.45 / 2.06 / 3.31 | 1.41 / 2.33 / 3.44 | 1.43 / 2.31 / 3.21 | 1.42 / 4.14 / 5.79 | 1.42 / 4.08 / 5.70 | 1.43 / 3.95 / 5.59 |
| luxir/documented/inline | 1.39 / 1.83 / 3.02 | 1.39 / 2.30 / 3.20 | 1.40 / 2.21 / 2.85 | 1.34 / 3.97 / 5.61 | 1.35 / 3.90 / 5.53 | 1.37 / 3.78 / 5.40 |
| meilisearch/documented | 2.04 / 2.89 / 3.00 | 2.07 / 3.79 / 5.56 | 1.62 / 2.74 / 4.43 | 1.73 / 4.32 / 6.71 | 1.72 / 4.26 / 6.62 | 1.75 / 4.17 / 6.49 |
| meilisearch/tuned | 1.71 / 3.07 / 3.23 | 1.99 / 4.01 / 6.80 | 2.66 / 6.20 / 8.36 | 3.66 / 8.43 / 11.8 | 3.55 / 8.35 / 11.6 | 3.25 / 8.09 / 11.4 |
| typesense/documented | 10.3 / 88.2 / 90.6 | 3.44 / 58.6 / 66.2 | 2.29 / 68.1 / 69.5 | 2.75 / 22.3 / 57.0 | 2.71 / 26.1 / 68.2 | 3.12 / 54.3 / 79.9 |
| typesense/tuned | 11.0 / 93.0 / 95.4 | 5.81 / 61.5 / 69.9 | 3.40 / 61.7 / 71.0 | 10.8 / 82.4 / 165.2 | 10.3 / 80.0 / 161.2 | 10.1 / 82.4 / 153.5 |
| typesense/documented (caches=on) | 0.09 / 7.74 / 13.2 | 0.72 / 9.90 / 28.4 | 1.16 / 8.87 / 18.5 | 2.65 / 22.2 / 55.9 | 2.46 / 21.6 / 54.7 | 2.08 / 20.3 / 53.0 |

### All requests / typing / alike (20.6% repeated)

| Run | 1 | 2 | 3 | 4+ | 3+ | all |
| --- | --- | --- | --- | --- | --- | --- |
| luxir/documented/default | 1.46 / 1.94 / 2.17 | 1.39 / 2.02 / 2.96 | 1.34 / 2.03 / 3.02 | 1.50 / 4.23 / 6.03 | 1.48 / 4.16 / 6.00 | 1.46 / 4.05 / 5.90 |
| luxir/documented/inline | 1.40 / 1.72 / 1.83 | 1.37 / 1.92 / 2.82 | 1.31 / 1.94 / 2.74 | 1.42 / 4.06 / 5.91 | 1.40 / 4.00 / 5.83 | 1.40 / 3.90 / 5.70 |
| meilisearch/documented | 2.03 / 2.89 / 3.04 | 2.09 / 3.73 / 5.15 | 1.59 / 2.92 / 4.36 | 1.79 / 4.40 / 6.94 | 1.78 / 4.35 / 6.84 | 1.80 / 4.27 / 6.69 |
| meilisearch/tuned | 1.76 / 3.02 / 3.23 | 2.02 / 3.85 / 6.25 | 2.68 / 6.20 / 7.82 | 3.80 / 8.49 / 12.2 | 3.70 / 8.41 / 12.0 | 3.44 / 8.20 / 11.6 |
| typesense/documented | 9.79 / 87.3 / 90.8 | 3.19 / 56.3 / 64.2 | 1.87 / 59.0 / 68.8 | 2.44 / 22.6 / 53.4 | 2.38 / 25.7 / 59.6 | 2.78 / 43.9 / 79.0 |
| typesense/tuned | 10.6 / 91.6 / 95.2 | 5.76 / 60.2 / 69.6 | 3.03 / 60.9 / 70.8 | 11.6 / 86.7 / 162.2 | 11.1 / 84.3 / 160.3 | 10.7 / 83.2 / 155.0 |
| typesense/documented (caches=on) | 0.09 / 8.09 / 51.9 | 0.97 / 8.78 / 29.6 | 1.05 / 7.31 / 18.7 | 2.36 / 22.4 / 51.2 | 2.18 / 21.9 / 50.2 | 1.91 / 21.1 / 50.2 |

### All requests / finished / readers (12.5% repeated)

| Run | 1 | 2 | 3 | 4+ | 3+ | all |
| --- | --- | --- | --- | --- | --- | --- |
| luxir/documented/default | - | 2.49 / 3.01 / 3.01 | 0.54 / 3.02 / 3.02 | 1.47 / 3.96 / 5.33 | 1.47 / 3.96 / 5.33 | 1.47 / 3.96 / 5.33 |
| luxir/documented/inline | - | 2.26 / 3.12 / 3.12 | 0.51 / 3.10 / 3.10 | 1.37 / 3.72 / 5.17 | 1.37 / 3.72 / 5.17 | 1.37 / 3.72 / 5.17 |
| meilisearch/documented | - | 1.25 / 1.95 / 1.95 | 0.72 / 2.23 / 2.23 | 1.77 / 3.81 / 5.17 | 1.77 / 3.81 / 5.17 | 1.77 / 3.81 / 5.17 |
| meilisearch/tuned | - | 1.76 / 2.65 / 2.65 | 1.62 / 2.85 / 2.85 | 3.66 / 7.82 / 9.86 | 3.66 / 7.82 / 9.86 | 3.66 / 7.82 / 9.86 |
| typesense/documented | - | 1.36 / 2.27 / 2.27 | 0.45 / 1.22 / 1.22 | 1.60 / 26.6 / 89.0 | 1.59 / 26.6 / 89.0 | 1.59 / 26.6 / 89.0 |
| typesense/tuned | - | 3.81 / 4.73 / 4.73 | 0.83 / 5.48 / 5.48 | 17.6 / 104.7 / 191.7 | 17.5 / 104.7 / 191.7 | 17.5 / 104.7 / 191.7 |
| typesense/documented (caches=on) | - | 1.41 / 2.38 / 2.38 | 0.45 / 1.42 / 1.42 | 1.68 / 26.9 / 89.2 | 1.68 / 26.9 / 89.2 | 1.68 / 26.9 / 89.2 |

### All requests / finished / alike (10.8% repeated)

| Run | 1 | 2 | 3 | 4+ | 3+ | all |
| --- | --- | --- | --- | --- | --- | --- |
| luxir/documented/default | - | - | 0.59 / 2.40 / 2.40 | 1.57 / 4.00 / 5.47 | 1.57 / 4.00 / 5.47 | 1.57 / 4.00 / 5.47 |
| luxir/documented/inline | - | - | 0.59 / 2.09 / 2.09 | 1.47 / 3.86 / 5.29 | 1.47 / 3.86 / 5.29 | 1.47 / 3.86 / 5.29 |
| meilisearch/documented | - | - | 0.86 / 1.40 / 1.40 | 1.94 / 4.13 / 5.32 | 1.94 / 4.13 / 5.32 | 1.94 / 4.13 / 5.32 |
| meilisearch/tuned | - | - | 2.30 / 7.02 / 7.02 | 4.00 / 7.96 / 9.91 | 4.00 / 7.96 / 9.91 | 4.00 / 7.96 / 9.91 |
| typesense/documented | - | - | 0.39 / 2.18 / 2.18 | 1.52 / 26.9 / 71.2 | 1.52 / 26.9 / 71.2 | 1.52 / 26.9 / 71.2 |
| typesense/tuned | - | - | 1.05 / 2.35 / 2.35 | 21.4 / 107.3 / 188.7 | 21.3 / 107.3 / 188.7 | 21.3 / 107.3 / 188.7 |
| typesense/documented (caches=on) | - | - | 0.38 / 2.27 / 2.27 | 1.58 / 27.0 / 71.3 | 1.58 / 27.0 / 71.3 | 1.58 / 27.0 / 71.3 |

### All requests / mistyped / readers (56.6% repeated)

| Run | 1 | 2 | 3 | 4+ | 3+ | all |
| --- | --- | --- | --- | --- | --- | --- |
| luxir/documented/default | 1.45 / 1.94 / 2.10 | 1.37 / 2.23 / 3.52 | 1.33 / 2.38 / 3.41 | 1.43 / 4.04 / 5.63 | 1.42 / 3.99 / 5.55 | 1.42 / 3.87 / 5.46 |
| luxir/documented/inline | 1.39 / 1.72 / 1.81 | 1.34 / 2.06 / 3.11 | 1.30 / 2.23 / 3.10 | 1.35 / 3.85 / 5.36 | 1.35 / 3.80 / 5.32 | 1.36 / 3.66 / 5.25 |
| meilisearch/documented | 2.04 / 2.87 / 3.01 | 2.01 / 3.91 / 5.69 | 1.54 / 2.71 / 4.41 | 1.64 / 4.24 / 6.50 | 1.63 / 4.17 / 6.42 | 1.68 / 4.08 / 6.33 |
| meilisearch/tuned | 1.70 / 3.07 / 3.24 | 1.89 / 4.37 / 6.79 | 2.64 / 6.15 / 8.15 | 3.51 / 8.11 / 11.3 | 3.40 / 8.00 / 11.1 | 3.11 / 7.82 / 10.8 |
| typesense/documented | 10.1 / 88.2 / 90.8 | 3.14 / 56.1 / 65.8 | 1.96 / 58.6 / 69.0 | 3.39 / 24.7 / 65.1 | 3.31 / 28.6 / 67.1 | 3.61 / 54.8 / 79.9 |
| typesense/tuned | 10.9 / 93.3 / 95.1 | 5.78 / 64.7 / 70.2 | 3.11 / 61.4 / 70.6 | 10.8 / 83.2 / 160.9 | 10.3 / 81.2 / 157.1 | 10.1 / 82.4 / 149.8 |
| typesense/documented (caches=on) | 0.12 / 8.66 / 51.0 | 0.87 / 10.7 / 36.9 | 0.91 / 9.34 / 18.6 | 3.26 / 24.7 / 66.1 | 3.05 / 23.8 / 64.0 | 2.61 / 22.5 / 61.7 |

### All requests / mistyped / alike (56.1% repeated)

| Run | 1 | 2 | 3 | 4+ | 3+ | all |
| --- | --- | --- | --- | --- | --- | --- |
| luxir/documented/default | 1.46 / 1.94 / 2.15 | 1.37 / 2.04 / 3.11 | 1.31 / 2.03 / 3.48 | 1.49 / 4.17 / 5.89 | 1.47 / 4.11 / 5.81 | 1.46 / 3.99 / 5.69 |
| luxir/documented/inline | 1.41 / 1.73 / 1.81 | 1.35 / 1.92 / 2.81 | 1.29 / 1.93 / 3.52 | 1.42 / 4.01 / 5.69 | 1.40 / 3.97 / 5.63 | 1.40 / 3.83 / 5.52 |
| meilisearch/documented | 2.06 / 2.85 / 3.00 | 2.03 / 3.71 / 5.18 | 1.53 / 2.82 / 4.44 | 1.68 / 4.26 / 6.74 | 1.67 / 4.22 / 6.64 | 1.71 / 4.13 / 6.45 |
| meilisearch/tuned | 1.73 / 3.07 / 3.28 | 2.00 / 3.86 / 5.94 | 2.67 / 6.47 / 8.42 | 3.64 / 8.12 / 11.5 | 3.54 / 8.05 / 11.4 | 3.29 / 7.91 / 11.0 |
| typesense/documented | 10.0 / 87.8 / 91.0 | 3.19 / 56.3 / 66.1 | 1.81 / 59.1 / 69.4 | 3.35 / 25.4 / 58.1 | 3.23 / 28.7 / 62.1 | 3.54 / 49.2 / 79.3 |
| typesense/tuned | 10.5 / 91.7 / 94.8 | 5.83 / 61.5 / 69.9 | 2.77 / 60.4 / 70.8 | 11.7 / 88.6 / 162.7 | 11.1 / 86.3 / 161.1 | 10.7 / 83.9 / 155.6 |
| typesense/documented (caches=on) | 0.10 / 9.01 / 52.5 | 1.04 / 9.10 / 55.7 | 0.98 / 7.29 / 19.4 | 3.24 / 25.4 / 57.9 | 3.00 / 24.6 / 57.0 | 2.63 / 23.5 / 56.7 |

## 32 clients (all-busy elapsed / attempts per s / successful per s / whole-run p50 / p99 ms)

| Run | List | readers | alike |
| --- | --- | --- | --- |
| luxir/documented/default | typing | 6.29 / 11559.7 / 11559.7 / 2.36 / 8.59 | 6.55 / 11198.4 / 11198.4 / 2.43 / 8.88 |
| luxir/documented/default | finished | 2.90 / 10691.6 / 10691.6 / 2.62 / 8.81 | 3.15 / 9779.5 / 9779.5 / 2.93 / 8.95 |
| luxir/documented/inline | typing | 5.15 / 12381.6 / 12381.6 / 2.20 / 8.55 | 5.36 / 11875.3 / 11875.3 / 2.27 / 9.27 |
| luxir/documented/inline | finished | 2.43 / 11157.5 / 11157.5 / 2.51 / 9.22 | 2.66 / 10048.4 / 10048.4 / 2.81 / 9.70 |
| meilisearch/documented | typing | 9.64 / 7773.3 / 7773.3 / 3.67 / 11.4 | 10.07 / 7505.1 / 7505.1 / 3.83 / 11.2 |
| meilisearch/documented | finished | 3.78 / 8156.6 / 8156.6 / 3.65 / 8.58 | 4.18 / 7396.4 / 7396.4 / 4.03 / 9.47 |
| meilisearch/tuned | typing | 16.44 / 4614.6 / 4614.6 / 5.99 / 19.4 | 16.85 / 4410.8 / 4410.8 / 6.29 / 19.9 |
| meilisearch/tuned | finished | 6.66 / 4615.1 / 4615.1 / 6.26 / 17.0 | 7.34 / 4139.4 / 4139.4 / 7.05 / 18.6 |
| typesense/documented | typing | 31.51 / 2113.3 / 2113.3 / 6.06 / 126.9 | 32.93 / 2181.2 / 2181.2 / 6.00 / 127.7 |
| typesense/documented | finished | 3.75 / 7641.1 / 7641.1 / 2.22 / 39.0 | 4.01 / 6938.8 / 6938.8 / 2.25 / 51.0 |
| typesense/tuned | typing | 75.64 / 852.4 / 852.4 / 18.0 / 220.0 | 83.08 / 818.1 / 818.1 / 19.6 / 235.7 |
| typesense/tuned | finished | 42.62 / 701.8 / 701.8 / 26.4 / 267.1 | 50.68 / 587.4 / 587.4 / 32.8 / 301.0 |
| typesense/documented (caches=on) | typing | 20.57 / 3395.4 / 3395.4 / 4.21 / 81.6 | 23.17 / 3124.1 / 3124.1 / 4.44 / 90.9 |
| typesense/documented (caches=on) | finished | 3.79 / 7617.9 / 7617.9 / 2.25 / 38.6 | 4.05 / 6912.5 / 6912.5 / 2.26 / 49.5 |

## Server CPU ms per attempt

| Run | List | Phase | readers | alike |
| --- | --- | --- | --- | --- |
| luxir/documented/default | typing | serial | 4.072 | 4.146 |
| luxir/documented/default | finished | serial | 4.663 | 4.905 |
| luxir/documented/default | mistyped | serial | 4.017 | 4.141 |
| luxir/documented/default | typing | parallel | 2.333 | 2.436 |
| luxir/documented/default | finished | parallel | 2.534 | 2.774 |
| luxir/documented/inline | typing | serial | 1.644 | 1.604 |
| luxir/documented/inline | finished | serial | 1.590 | 1.688 |
| luxir/documented/inline | mistyped | serial | 1.554 | 1.610 |
| luxir/documented/inline | typing | parallel | 2.163 | 2.248 |
| luxir/documented/inline | finished | parallel | 2.397 | 2.662 |
| meilisearch/documented | typing | serial | 1.973 | 2.034 |
| meilisearch/documented | finished | serial | 1.901 | 2.066 |
| meilisearch/documented | mistyped | serial | 1.880 | 1.928 |
| meilisearch/documented | typing | parallel | 3.086 | 3.181 |
| meilisearch/documented | finished | parallel | 2.918 | 3.240 |
| meilisearch/tuned | typing | serial | 3.669 | 3.762 |
| meilisearch/tuned | finished | serial | 3.799 | 4.099 |
| meilisearch/tuned | mistyped | serial | 3.504 | 3.610 |
| meilisearch/tuned | typing | parallel | 5.414 | 5.679 |
| meilisearch/tuned | finished | parallel | 5.433 | 6.071 |
| typesense/documented | typing | serial | 8.658 | 7.936 |
| typesense/documented | finished | serial | 6.310 | 6.081 |
| typesense/documented | mistyped | serial | 9.306 | 8.751 |
| typesense/documented | typing | parallel | 12.469 | 12.088 |
| typesense/documented | finished | parallel | 3.228 | 3.586 |
| typesense/tuned | typing | serial | 21.793 | 22.469 |
| typesense/tuned | finished | serial | 30.846 | 34.017 |
| typesense/tuned | mistyped | serial | 21.948 | 23.041 |
| typesense/tuned | typing | parallel | 31.178 | 32.881 |
| typesense/tuned | finished | parallel | 38.146 | 45.869 |
| typesense/documented (caches=on) | typing | serial | 5.216 | 5.094 |
| typesense/documented (caches=on) | finished | serial | 6.408 | 6.160 |
| typesense/documented (caches=on) | mistyped | serial | 6.024 | 5.979 |
| typesense/documented (caches=on) | typing | parallel | 7.559 | 8.316 |
| typesense/documented (caches=on) | finished | parallel | 3.218 | 3.590 |

## Finished titles (n / first / top five with 95% Wilson intervals)

| Run | Text | readers | alike |
| --- | --- | --- | --- |
| luxir/documented/default | right | 1000 / 99.3% [98.6%, 99.7%] / 100.0% [99.6%, 100.0%] | 1000 / 98.5% [97.5%, 99.1%] / 99.9% [99.4%, 100.0%] |
| luxir/documented/default | missing letter | 988 / 91.0% [89.0%, 92.6%] / 95.0% [93.5%, 96.2%] | 992 / 90.5% [88.5%, 92.2%] / 95.6% [94.1%, 96.7%] |
| luxir/documented/default | doubled letter | 988 / 98.0% [96.9%, 98.7%] / 99.4% [98.7%, 99.7%] | 992 / 97.6% [96.4%, 98.4%] / 99.8% [99.3%, 99.9%] |
| luxir/documented/default | added letter | 988 / 98.2% [97.1%, 98.8%] / 99.7% [99.1%, 99.9%] | 992 / 97.3% [96.1%, 98.1%] / 99.5% [98.8%, 99.8%] |
| luxir/documented/default | wrong letter | 988 / 97.6% [96.4%, 98.4%] / 99.4% [98.7%, 99.7%] | 992 / 96.2% [94.8%, 97.2%] / 98.6% [97.6%, 99.2%] |
| luxir/documented/default | swapped letters | 988 / 97.0% [95.7%, 97.9%] / 99.2% [98.4%, 99.6%] | 992 / 96.3% [94.9%, 97.3%] / 99.0% [98.2%, 99.5%] |
| luxir/documented/default | missing word | 654 / 89.8% [87.2%, 91.9%] / 95.4% [93.5%, 96.8%] | 771 / 82.1% [79.2%, 84.6%] / 91.8% [89.7%, 93.6%] |
| luxir/documented/default | extra word | 1000 / 91.0% [89.1%, 92.6%] / 97.2% [96.0%, 98.1%] | 1000 / 95.1% [93.6%, 96.3%] / 98.5% [97.5%, 99.1%] |
| luxir/documented/default | joined words | 892 / 96.3% [94.9%, 97.4%] / 97.8% [96.6%, 98.5%] | 953 / 94.6% [93.0%, 95.9%] / 96.5% [95.2%, 97.5%] |
| luxir/documented/default | split word | 1000 / 96.9% [95.6%, 97.8%] / 98.9% [98.0%, 99.4%] | 1000 / 97.0% [95.7%, 97.9%] / 98.9% [98.0%, 99.4%] |
| luxir/documented/default | title and last name | 955 / 98.8% [97.9%, 99.4%] / 99.9% [99.4%, 100.0%] | 924 / 98.7% [97.7%, 99.3%] / 99.9% [99.4%, 100.0%] |
| luxir/documented/default | full name and title | 955 / 98.1% [97.0%, 98.8%] / 100.0% [99.6%, 100.0%] | 924 / 99.1% [98.3%, 99.6%] / 99.9% [99.4%, 100.0%] |
| luxir/documented/inline | right | 1000 / 99.3% [98.6%, 99.7%] / 100.0% [99.6%, 100.0%] | 1000 / 98.5% [97.5%, 99.1%] / 99.9% [99.4%, 100.0%] |
| luxir/documented/inline | missing letter | 988 / 91.0% [89.0%, 92.6%] / 95.0% [93.5%, 96.2%] | 992 / 90.4% [88.4%, 92.1%] / 95.5% [94.0%, 96.6%] |
| luxir/documented/inline | doubled letter | 988 / 98.0% [96.9%, 98.7%] / 99.4% [98.7%, 99.7%] | 992 / 97.6% [96.4%, 98.4%] / 99.8% [99.3%, 99.9%] |
| luxir/documented/inline | added letter | 988 / 98.2% [97.1%, 98.8%] / 99.7% [99.1%, 99.9%] | 992 / 97.3% [96.1%, 98.1%] / 99.5% [98.8%, 99.8%] |
| luxir/documented/inline | wrong letter | 988 / 97.6% [96.4%, 98.4%] / 99.4% [98.7%, 99.7%] | 992 / 96.2% [94.8%, 97.2%] / 98.6% [97.6%, 99.2%] |
| luxir/documented/inline | swapped letters | 988 / 97.0% [95.7%, 97.9%] / 99.2% [98.4%, 99.6%] | 992 / 96.3% [94.9%, 97.3%] / 99.0% [98.2%, 99.5%] |
| luxir/documented/inline | missing word | 654 / 89.8% [87.2%, 91.9%] / 95.4% [93.5%, 96.8%] | 771 / 82.0% [79.1%, 84.5%] / 91.6% [89.4%, 93.3%] |
| luxir/documented/inline | extra word | 1000 / 91.0% [89.1%, 92.6%] / 97.2% [96.0%, 98.1%] | 1000 / 95.1% [93.6%, 96.3%] / 98.5% [97.5%, 99.1%] |
| luxir/documented/inline | joined words | 892 / 96.3% [94.9%, 97.4%] / 97.8% [96.6%, 98.5%] | 953 / 94.6% [93.0%, 95.9%] / 96.5% [95.2%, 97.5%] |
| luxir/documented/inline | split word | 1000 / 96.9% [95.6%, 97.8%] / 98.9% [98.0%, 99.4%] | 1000 / 97.0% [95.7%, 97.9%] / 98.9% [98.0%, 99.4%] |
| luxir/documented/inline | title and last name | 955 / 98.8% [97.9%, 99.4%] / 99.9% [99.4%, 100.0%] | 924 / 98.7% [97.7%, 99.3%] / 99.9% [99.4%, 100.0%] |
| luxir/documented/inline | full name and title | 955 / 98.1% [97.0%, 98.8%] / 100.0% [99.6%, 100.0%] | 924 / 99.1% [98.3%, 99.6%] / 99.9% [99.4%, 100.0%] |
| meilisearch/documented | right | 1000 / 98.2% [97.2%, 98.9%] / 99.9% [99.4%, 100.0%] | 1000 / 99.3% [98.6%, 99.7%] / 99.7% [99.1%, 99.9%] |
| meilisearch/documented | missing letter | 988 / 65.9% [62.9%, 68.8%] / 75.3% [72.5%, 77.9%] | 992 / 67.1% [64.2%, 70.0%] / 73.2% [70.3%, 75.8%] |
| meilisearch/documented | doubled letter | 988 / 92.7% [90.9%, 94.2%] / 98.2% [97.1%, 98.8%] | 992 / 93.0% [91.3%, 94.5%] / 97.3% [96.1%, 98.1%] |
| meilisearch/documented | added letter | 988 / 85.3% [83.0%, 87.4%] / 91.4% [89.5%, 93.0%] | 992 / 86.2% [83.9%, 88.2%] / 90.7% [88.8%, 92.4%] |
| meilisearch/documented | wrong letter | 988 / 74.9% [72.1%, 77.5%] / 81.7% [79.1%, 84.0%] | 992 / 77.4% [74.7%, 79.9%] / 82.8% [80.3%, 85.0%] |
| meilisearch/documented | swapped letters | 988 / 72.1% [69.2%, 74.8%] / 79.7% [77.0%, 82.0%] | 992 / 75.6% [72.8%, 78.2%] / 81.6% [79.0%, 83.8%] |
| meilisearch/documented | missing word | 654 / 82.6% [79.5%, 85.3%] / 94.2% [92.1%, 95.7%] | 771 / 80.7% [77.7%, 83.3%] / 90.7% [88.4%, 92.5%] |
| meilisearch/documented | extra word | 1000 / 39.8% [36.8%, 42.9%] / 50.3% [47.2%, 53.4%] | 1000 / 39.1% [36.1%, 42.2%] / 46.9% [43.8%, 50.0%] |
| meilisearch/documented | joined words | 892 / 90.6% [88.5%, 92.3%] / 95.2% [93.6%, 96.4%] | 953 / 89.9% [87.9%, 91.7%] / 93.0% [91.2%, 94.4%] |
| meilisearch/documented | split word | 1000 / 89.7% [87.7%, 91.4%] / 97.6% [96.5%, 98.4%] | 1000 / 93.2% [91.5%, 94.6%] / 98.2% [97.2%, 98.9%] |
| meilisearch/documented | title and last name | 955 / 84.3% [81.8%, 86.5%] / 95.8% [94.3%, 96.9%] | 924 / 98.3% [97.2%, 98.9%] / 99.9% [99.4%, 100.0%] |
| meilisearch/documented | full name and title | 955 / 80.0% [77.3%, 82.4%] / 94.7% [93.0%, 95.9%] | 924 / 97.3% [96.0%, 98.2%] / 99.9% [99.4%, 100.0%] |
| meilisearch/tuned | right | 1000 / 98.2% [97.2%, 98.9%] / 99.9% [99.4%, 100.0%] | 1000 / 99.5% [98.8%, 99.8%] / 99.8% [99.3%, 99.9%] |
| meilisearch/tuned | missing letter | 988 / 81.9% [79.4%, 84.2%] / 89.2% [87.1%, 91.0%] | 992 / 84.9% [82.5%, 87.0%] / 90.2% [88.2%, 91.9%] |
| meilisearch/tuned | doubled letter | 988 / 93.4% [91.7%, 94.8%] / 98.7% [97.8%, 99.2%] | 992 / 94.7% [93.1%, 95.9%] / 99.1% [98.3%, 99.5%] |
| meilisearch/tuned | added letter | 988 / 90.6% [88.6%, 92.3%] / 96.0% [94.5%, 97.0%] | 992 / 91.0% [89.1%, 92.7%] / 95.3% [93.8%, 96.4%] |
| meilisearch/tuned | wrong letter | 988 / 85.8% [83.5%, 87.9%] / 91.2% [89.3%, 92.8%] | 992 / 90.1% [88.1%, 91.8%] / 94.0% [92.3%, 95.3%] |
| meilisearch/tuned | swapped letters | 988 / 85.3% [83.0%, 87.4%] / 90.9% [88.9%, 92.5%] | 992 / 85.1% [82.7%, 87.2%] / 89.3% [87.2%, 91.1%] |
| meilisearch/tuned | missing word | 654 / 82.7% [79.6%, 85.4%] / 94.3% [92.3%, 95.9%] | 771 / 80.9% [78.0%, 83.6%] / 90.8% [88.5%, 92.6%] |
| meilisearch/tuned | extra word | 1000 / 45.1% [42.0%, 48.2%] / 57.4% [54.3%, 60.4%] | 1000 / 51.8% [48.7%, 54.9%] / 62.0% [59.0%, 65.0%] |
| meilisearch/tuned | joined words | 892 / 90.5% [88.4%, 92.2%] / 95.2% [93.6%, 96.4%] | 953 / 90.6% [88.5%, 92.3%] / 93.6% [91.9%, 95.0%] |
| meilisearch/tuned | split word | 1000 / 89.1% [87.0%, 90.9%] / 97.4% [96.2%, 98.2%] | 1000 / 93.3% [91.6%, 94.7%] / 98.2% [97.2%, 98.9%] |
| meilisearch/tuned | title and last name | 955 / 83.8% [81.3%, 86.0%] / 95.3% [93.8%, 96.5%] | 924 / 98.3% [97.2%, 98.9%] / 99.9% [99.4%, 100.0%] |
| meilisearch/tuned | full name and title | 955 / 79.9% [77.2%, 82.3%] / 94.8% [93.2%, 96.0%] | 924 / 97.3% [96.0%, 98.2%] / 99.9% [99.4%, 100.0%] |
| typesense/documented | right | 1000 / 97.9% [96.8%, 98.6%] / 99.1% [98.3%, 99.5%] | 1000 / 98.3% [97.3%, 98.9%] / 99.3% [98.6%, 99.7%] |
| typesense/documented | missing letter | 988 / 78.0% [75.3%, 80.5%] / 83.5% [81.1%, 85.7%] | 992 / 81.6% [79.0%, 83.8%] / 84.7% [82.3%, 86.8%] |
| typesense/documented | doubled letter | 988 / 90.9% [88.9%, 92.5%] / 94.8% [93.3%, 96.1%] | 992 / 94.9% [93.3%, 96.1%] / 96.1% [94.7%, 97.1%] |
| typesense/documented | added letter | 988 / 90.2% [88.2%, 91.9%] / 94.5% [92.9%, 95.8%] | 992 / 94.7% [93.1%, 95.9%] / 96.0% [94.6%, 97.0%] |
| typesense/documented | wrong letter | 988 / 88.7% [86.5%, 90.5%] / 92.7% [90.9%, 94.2%] | 992 / 92.9% [91.2%, 94.4%] / 94.8% [93.2%, 96.0%] |
| typesense/documented | swapped letters | 988 / 81.7% [79.1%, 84.0%] / 86.2% [83.9%, 88.2%] | 992 / 85.3% [82.9%, 87.4%] / 87.6% [85.4%, 89.5%] |
| typesense/documented | missing word | 654 / 74.0% [70.5%, 77.2%] / 87.0% [84.2%, 89.4%] | 771 / 73.8% [70.6%, 76.8%] / 85.5% [82.8%, 87.8%] |
| typesense/documented | extra word | 1000 / 43.6% [40.6%, 46.7%] / 44.5% [41.4%, 47.6%] | 1000 / 50.1% [47.0%, 53.2%] / 50.8% [47.7%, 53.9%] |
| typesense/documented | joined words | 892 / 78.6% [75.8%, 81.2%] / 83.3% [80.7%, 85.6%] | 953 / 86.1% [83.8%, 88.2%] / 88.7% [86.5%, 90.5%] |
| typesense/documented | split word | 1000 / 86.8% [84.6%, 88.8%] / 88.4% [86.3%, 90.2%] | 1000 / 91.1% [89.2%, 92.7%] / 92.6% [90.8%, 94.1%] |
| typesense/documented | title and last name | 955 / 84.8% [82.4%, 87.0%] / 94.0% [92.3%, 95.4%] | 924 / 96.8% [95.4%, 97.7%] / 97.9% [96.8%, 98.7%] |
| typesense/documented | full name and title | 955 / 86.5% [84.2%, 88.5%] / 95.9% [94.5%, 97.0%] | 924 / 96.9% [95.5%, 97.8%] / 97.8% [96.7%, 98.6%] |
| typesense/tuned | right | 1000 / 95.8% [94.4%, 96.9%] / 98.1% [97.1%, 98.8%] | 1000 / 97.6% [96.5%, 98.4%] / 99.3% [98.6%, 99.7%] |
| typesense/tuned | missing letter | 988 / 84.4% [82.0%, 86.5%] / 90.5% [88.5%, 92.2%] | 992 / 85.9% [83.6%, 87.9%] / 90.1% [88.1%, 91.8%] |
| typesense/tuned | doubled letter | 988 / 94.0% [92.4%, 95.3%] / 97.1% [95.8%, 97.9%] | 992 / 95.4% [93.9%, 96.5%] / 97.5% [96.3%, 98.3%] |
| typesense/tuned | added letter | 988 / 93.6% [91.9%, 95.0%] / 96.8% [95.5%, 97.7%] | 992 / 95.3% [93.8%, 96.4%] / 97.3% [96.1%, 98.1%] |
| typesense/tuned | wrong letter | 988 / 92.0% [90.1%, 93.5%] / 95.3% [93.8%, 96.5%] | 992 / 93.2% [91.5%, 94.6%] / 96.2% [94.8%, 97.2%] |
| typesense/tuned | swapped letters | 988 / 85.8% [83.5%, 87.9%] / 90.2% [88.2%, 91.9%] | 992 / 87.6% [85.4%, 89.5%] / 90.6% [88.7%, 92.3%] |
| typesense/tuned | missing word | 654 / 77.1% [73.7%, 80.1%] / 90.5% [88.0%, 92.5%] | 771 / 77.2% [74.1%, 80.0%] / 87.2% [84.6%, 89.3%] |
| typesense/tuned | extra word | 1000 / 58.7% [55.6%, 61.7%] / 64.3% [61.3%, 67.2%] | 1000 / 67.3% [64.3%, 70.1%] / 70.7% [67.8%, 73.4%] |
| typesense/tuned | joined words | 892 / 88.1% [85.8%, 90.1%] / 90.4% [88.2%, 92.1%] | 953 / 91.7% [89.8%, 93.3%] / 93.4% [91.6%, 94.8%] |
| typesense/tuned | split word | 1000 / 86.8% [84.6%, 88.8%] / 93.3% [91.6%, 94.7%] | 1000 / 91.0% [89.1%, 92.6%] / 95.7% [94.3%, 96.8%] |
| typesense/tuned | title and last name | 955 / 82.5% [80.0%, 84.8%] / 93.7% [92.0%, 95.1%] | 924 / 96.4% [95.0%, 97.4%] / 98.4% [97.3%, 99.0%] |
| typesense/tuned | full name and title | 955 / 85.0% [82.6%, 87.1%] / 95.5% [94.0%, 96.6%] | 924 / 97.7% [96.6%, 98.5%] / 99.2% [98.4%, 99.6%] |
| typesense/documented (caches=on) | right | 1000 / 97.9% [96.8%, 98.6%] / 99.1% [98.3%, 99.5%] | 1000 / 98.3% [97.3%, 98.9%] / 99.3% [98.6%, 99.7%] |
| typesense/documented (caches=on) | missing letter | 988 / 78.0% [75.3%, 80.5%] / 83.5% [81.1%, 85.7%] | 992 / 81.6% [79.0%, 83.8%] / 84.7% [82.3%, 86.8%] |
| typesense/documented (caches=on) | doubled letter | 988 / 90.9% [88.9%, 92.5%] / 94.8% [93.3%, 96.1%] | 992 / 94.9% [93.3%, 96.1%] / 96.1% [94.7%, 97.1%] |
| typesense/documented (caches=on) | added letter | 988 / 90.2% [88.2%, 91.9%] / 94.5% [92.9%, 95.8%] | 992 / 94.7% [93.1%, 95.9%] / 96.0% [94.6%, 97.0%] |
| typesense/documented (caches=on) | wrong letter | 988 / 88.7% [86.5%, 90.5%] / 92.7% [90.9%, 94.2%] | 992 / 92.9% [91.2%, 94.4%] / 94.8% [93.2%, 96.0%] |
| typesense/documented (caches=on) | swapped letters | 988 / 81.7% [79.1%, 84.0%] / 86.2% [83.9%, 88.2%] | 992 / 85.4% [83.0%, 87.4%] / 87.6% [85.4%, 89.5%] |
| typesense/documented (caches=on) | missing word | 654 / 74.0% [70.5%, 77.2%] / 87.0% [84.2%, 89.4%] | 771 / 73.8% [70.6%, 76.8%] / 85.5% [82.8%, 87.8%] |
| typesense/documented (caches=on) | extra word | 1000 / 43.6% [40.6%, 46.7%] / 44.5% [41.4%, 47.6%] | 1000 / 50.1% [47.0%, 53.2%] / 50.8% [47.7%, 53.9%] |
| typesense/documented (caches=on) | joined words | 892 / 78.6% [75.8%, 81.2%] / 83.3% [80.7%, 85.6%] | 953 / 86.1% [83.8%, 88.2%] / 88.7% [86.5%, 90.5%] |
| typesense/documented (caches=on) | split word | 1000 / 86.8% [84.6%, 88.8%] / 88.4% [86.3%, 90.2%] | 1000 / 91.1% [89.2%, 92.7%] / 92.6% [90.8%, 94.1%] |
| typesense/documented (caches=on) | title and last name | 955 / 84.8% [82.4%, 87.0%] / 94.0% [92.3%, 95.4%] | 924 / 96.8% [95.4%, 97.7%] / 97.9% [96.8%, 98.7%] |
| typesense/documented (caches=on) | full name and title | 955 / 86.5% [84.2%, 88.5%] / 95.9% [94.5%, 97.0%] | 924 / 96.9% [95.5%, 97.8%] / 97.8% [96.7%, 98.6%] |

## Typing with a mistake (n / ever in top five with 95% Wilson interval / mean keys saved)

| Run | Mistake | readers | alike |
| --- | --- | --- | --- |
| luxir/documented/default | all | 988 / 96.9% [95.6%, 97.8%] / 60.7% | 992 / 97.0% [95.7%, 97.9%] / 60.4% |
| luxir/documented/default | missing letter | 198 / 88.4% [83.2%, 92.1%] / 50.5% | 199 / 89.9% [85.0%, 93.4%] / 54.9% |
| luxir/documented/default | doubled letter | 198 / 98.5% [95.6%, 99.5%] / 64.5% | 199 / 99.5% [97.2%, 99.9%] / 64.8% |
| luxir/documented/default | added letter | 198 / 100.0% [98.1%, 100.0%] / 64.0% | 198 / 99.5% [97.2%, 99.9%] / 61.9% |
| luxir/documented/default | wrong letter | 197 / 99.0% [96.4%, 99.7%] / 61.3% | 198 / 97.5% [94.2%, 98.9%] / 58.0% |
| luxir/documented/default | swapped letters | 197 / 98.5% [95.6%, 99.5%] / 63.4% | 198 / 98.5% [95.6%, 99.5%] / 62.5% |
| luxir/documented/inline | all | 988 / 96.9% [95.6%, 97.8%] / 60.8% | 992 / 97.0% [95.7%, 97.9%] / 60.3% |
| luxir/documented/inline | missing letter | 198 / 88.4% [83.2%, 92.1%] / 50.5% | 199 / 89.9% [85.0%, 93.4%] / 54.9% |
| luxir/documented/inline | doubled letter | 198 / 98.5% [95.6%, 99.5%] / 64.5% | 199 / 99.5% [97.2%, 99.9%] / 64.5% |
| luxir/documented/inline | added letter | 198 / 100.0% [98.1%, 100.0%] / 64.0% | 198 / 99.5% [97.2%, 99.9%] / 61.6% |
| luxir/documented/inline | wrong letter | 197 / 99.0% [96.4%, 99.7%] / 61.5% | 198 / 97.5% [94.2%, 98.9%] / 58.1% |
| luxir/documented/inline | swapped letters | 197 / 98.5% [95.6%, 99.5%] / 63.4% | 198 / 98.5% [95.6%, 99.5%] / 62.5% |
| meilisearch/documented | all | 988 / 84.2% [81.8%, 86.4%] / 53.5% | 992 / 83.9% [81.5%, 86.0%] / 54.2% |
| meilisearch/documented | missing letter | 198 / 70.2% [63.5%, 76.1%] / 41.9% | 199 / 69.8% [63.1%, 75.8%] / 44.9% |
| meilisearch/documented | doubled letter | 198 / 98.0% [94.9%, 99.2%] / 63.5% | 199 / 96.5% [92.9%, 98.3%] / 63.0% |
| meilisearch/documented | added letter | 198 / 91.9% [87.3%, 95.0%] / 57.9% | 198 / 91.4% [86.7%, 94.6%] / 58.1% |
| meilisearch/documented | wrong letter | 197 / 79.7% [73.5%, 84.7%] / 48.6% | 198 / 79.8% [73.7%, 84.8%] / 50.2% |
| meilisearch/documented | swapped letters | 197 / 81.2% [75.2%, 86.1%] / 55.4% | 198 / 81.8% [75.9%, 86.6%] / 55.0% |
| meilisearch/tuned | all | 988 / 92.1% [90.3%, 93.6%] / 56.8% | 992 / 91.9% [90.1%, 93.5%] / 56.9% |
| meilisearch/tuned | missing letter | 198 / 82.3% [76.4%, 87.0%] / 48.1% | 199 / 83.9% [78.2%, 88.4%] / 51.9% |
| meilisearch/tuned | doubled letter | 198 / 98.0% [94.9%, 99.2%] / 64.0% | 199 / 98.0% [94.9%, 99.2%] / 63.3% |
| meilisearch/tuned | added letter | 198 / 97.5% [94.2%, 98.9%] / 59.8% | 198 / 96.0% [92.2%, 97.9%] / 58.7% |
| meilisearch/tuned | wrong letter | 197 / 92.9% [88.4%, 95.7%] / 54.9% | 198 / 94.9% [91.0%, 97.2%] / 56.1% |
| meilisearch/tuned | swapped letters | 197 / 89.8% [84.8%, 93.3%] / 57.1% | 198 / 86.9% [81.5%, 90.9%] / 54.4% |
| typesense/documented | all | 988 / 89.9% [87.8%, 91.6%] / 48.3% | 992 / 90.4% [88.4%, 92.1%] / 51.7% |
| typesense/documented | missing letter | 198 / 79.3% [73.1%, 84.4%] / 40.2% | 199 / 78.4% [72.2%, 83.5%] / 46.2% |
| typesense/documented | doubled letter | 198 / 93.9% [89.7%, 96.5%] / 51.4% | 199 / 95.5% [91.6%, 97.6%] / 54.2% |
| typesense/documented | added letter | 198 / 94.4% [90.3%, 96.9%] / 47.9% | 198 / 94.4% [90.3%, 96.9%] / 51.7% |
| typesense/documented | wrong letter | 197 / 93.4% [89.0%, 96.1%] / 50.9% | 198 / 93.9% [89.7%, 96.5%] / 53.6% |
| typesense/documented | swapped letters | 197 / 88.3% [83.1%, 92.1%] / 51.2% | 198 / 89.9% [84.9%, 93.4%] / 53.1% |
| typesense/tuned | all | 988 / 92.7% [90.9%, 94.2%] / 53.7% | 992 / 92.3% [90.5%, 93.8%] / 55.1% |
| typesense/tuned | missing letter | 198 / 84.3% [78.6%, 88.7%] / 44.4% | 199 / 82.9% [77.1%, 87.5%] / 50.1% |
| typesense/tuned | doubled letter | 198 / 97.5% [94.2%, 98.9%] / 57.9% | 199 / 96.5% [92.9%, 98.3%] / 57.8% |
| typesense/tuned | added letter | 198 / 97.0% [93.5%, 98.6%] / 55.0% | 198 / 96.5% [92.9%, 98.3%] / 56.5% |
| typesense/tuned | wrong letter | 197 / 94.9% [90.9%, 97.2%] / 54.5% | 198 / 94.4% [90.3%, 96.9%] / 55.3% |
| typesense/tuned | swapped letters | 197 / 89.8% [84.8%, 93.3%] / 57.0% | 198 / 91.4% [86.7%, 94.6%] / 56.1% |
| typesense/documented (caches=on) | all | 988 / 89.9% [87.8%, 91.6%] / 48.3% | 992 / 90.4% [88.4%, 92.1%] / 51.8% |
| typesense/documented (caches=on) | missing letter | 198 / 79.3% [73.1%, 84.4%] / 40.2% | 199 / 78.4% [72.2%, 83.5%] / 46.2% |
| typesense/documented (caches=on) | doubled letter | 198 / 93.9% [89.7%, 96.5%] / 51.4% | 199 / 95.5% [91.6%, 97.6%] / 54.2% |
| typesense/documented (caches=on) | added letter | 198 / 94.4% [90.3%, 96.9%] / 47.9% | 198 / 94.4% [90.3%, 96.9%] / 51.8% |
| typesense/documented (caches=on) | wrong letter | 197 / 93.4% [89.0%, 96.1%] / 51.0% | 198 / 93.9% [89.7%, 96.5%] / 53.6% |
| typesense/documented (caches=on) | swapped letters | 197 / 88.3% [83.1%, 92.1%] / 51.2% | 198 / 89.9% [84.9%, 93.4%] / 53.1% |

## Resources (MB, RSS total / anonymous / file / shared)

| Run | Loaded / expected | Last visible | Load s | Compact s | Load CPU s | Quiet wait s | Peak RSS indexing | Peak RSS searching | Rested RSS | Disk | Restart s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| luxir/documented/default | 1000000 / 1000000 | yes | 1.21 | 0.79 | 17.06 | 5 (quiet) | 1143.1 / 881.1 / 229.2 / 32.7 | 701.2 / 467.5 / 190.6 / 43.2 | 609.1 / 375.3 / 190.6 / 43.2 | 259.3 | 0.06 |
| luxir/documented/inline | 1000000 / 1000000 | yes | 1.22 | 0.80 | 16.84 | 5 (quiet) | 1194.2 / 933.6 / 227.9 / 32.7 | 668.1 / 434.4 / 190.5 / 43.2 | 589.7 / 356.0 / 190.5 / 43.2 | 259.3 | 0.06 |
| meilisearch/documented | 1000000 / 1000000 | yes | 12.04 | 0.62 | 133.97 | 5 (quiet) | 4212.4 / 3718.9 / 396.3 / 97.1 | 2193.8 / 1108.5 / 987.0 / 98.3 | 1615.2 / 499.7 / 1017.2 / 98.3 | 1115.9 | 0.12 |
| meilisearch/tuned | 1000000 / 1000000 | yes | 12.05 | 0.61 | 132.92 | 5 (quiet) | 4173.9 / 3704.9 / 371.7 / 97.3 | 2258.7 / 1216.5 / 943.8 / 98.4 | 1521.8 / 430.9 / 992.5 / 98.4 | 1112.5 | 0.11 |
| typesense/documented | 1000000 / 1000000 | yes | 23.43 | 0.89 | 56.99 | 5 (quiet) | 610.8 / 563.0 / 3.1 / 44.7 | 1329.1 / 1281.2 / 3.1 / 44.8 | 608.6 / 560.7 / 3.1 / 44.9 | 512.8 | 11.83 |
| typesense/tuned | 1000000 / 1000000 | yes | 23.41 | 1.02 | 56.60 | 5 (quiet) | 605.3 / 557.6 / 3.1 / 44.6 | 1271.9 / 1224.0 / 3.1 / 44.8 | 611.7 / 563.7 / 3.1 / 44.9 | 512.8 | 11.85 |
| typesense/documented (caches=on) | 1000000 / 1000000 | yes | 23.58 | 0.93 | 57.14 | 5 (quiet) | 612.9 / 565.2 / 3.1 / 44.6 | 913.2 / 865.2 / 3.1 / 44.9 | 611.0 / 563.0 / 3.1 / 44.9 | 512.8 | 11.74 |

## Example results

From the finished queries of the readers draw, for every kind of text: the five whose wanted book has the most readers of those on which only Luxir has it first, and the three of those on which Luxir does not and another run does. Each cell shows the first result with its number of readers, and the place of the wanted book if it is on the page.

### Luxir only

| Text (cases) | Typed | Wanted (readers) | luxir/documented/inline | meilisearch/documented | meilisearch/tuned | typesense/documented | typesense/tuned |
| --- | --- | --- | --- | --- | --- | --- | --- |
| missing letter (21) | it tarts with us | It Starts with Us (20131) | It Starts with Us (20131), wanted at 1 | Tart It Up Sweet And Savoury Tarts Pies (3), wanted at 8 | Tart It Up Sweet And Savoury Tarts Pies (3) | Tart It Up Sweet And Savoury Tarts Pies (3) | It Ends with Us / It Starts with Us (7), wanted at 3 |
| missing letter (21) | ugly ove | Ugly Love (7372) | Ugly Love (7372), wanted at 1 | Ugly (26), wanted at 7 | Quite Ugly One Morning (25) | Ugly (26), wanted at 9 | Ugly (26), wanted at 7 |
| missing letter (21) | a god girls guide to murder | A Good Girl&#x27;s Guide to Murder (7034) | A Good Girl&#x27;s Guide to Murder (7034), wanted at 1 | Three girls and a God (3) | Good Girls Guide to Murder Series Collector&#x27;s Edition 4 Books Collection Set by Holly Jackson (a Good Girls Guide to Murder, Good Girl Bad Blood, As Good As Dead and Kill Joy) (14), wanted at 2 | Three girls and a God (3) | A Young Person&#x27;s Guide to Knowing God (4) |
| missing letter (21) | the ord of the rings | The Lord of the Rings (3095) | The Lord of the Rings (3095), wanted at 1 | The Ordeal of Jason Ord (3) | The theory of rings (3) | The Ordeal of Jason Ord (3) | Bored of the Rings (70), wanted at 7 |
| missing letter (21) | new oon | New Moon (1395) | New Moon (1395), wanted at 1 | New (10), wanted at 4 | Perspectives Old and New on Paul (3) | New (4) | New (10), wanted at 4 |
| doubled letter (13) | leviathhan | Leviathan (425) | Leviathan (425), wanted at 1 | Leviathan Wakes (699), wanted at 2 | Leviathan Wakes (699), wanted at 2 | Against His-Story, Against Leviathan! (4), wanted at 5 | Leviathan Wakes (699), wanted at 2 |
| doubled letter (13) | greey | Grey (408) | Grey (408), wanted at 1 | Percy Jackson&#x27;s Greek Gods (1559), wanted at 5 | Percy Jackson&#x27;s Greek Gods (1559), wanted at 5 | Diary of Anna Green Winslow (5), wanted at 9 | Green Eggs and Ham (1401), wanted at 3 |
| doubled letter (13) | rooom | Room (307) | Room (307), wanted at 1 | Room on the Broom (394), wanted at 2 | Room on the Broom (394), wanted at 2 | A cat called Room 8 (48) | Room on the Broom (394), wanted at 2 |
| doubled letter (13) | feveer | Fever (196) | Fever (196), wanted at 1 | Fever 1793 (262), wanted at 2 | Fever 1793 (262), wanted at 2 | Cabin Fever (1864), wanted at 3 | Fever 1793 (262), wanted at 2 |
| doubled letter (13) | mmanipulation | Manipulation (166) | Manipulation (166), wanted at 1 | Manipulation Techniques (288), wanted at 3 | Manipulation Techniques (288), wanted at 3 | The manipulation of human behavior (29) | Manipulation Techniques (288), wanted at 2 |
| added letter (14) | mleviathan | Leviathan (425) | Leviathan (425), wanted at 1 | Leviathan Wakes (699), wanted at 2 | Leviathan Wakes (699), wanted at 2 | Against His-Story, Against Leviathan! (4), wanted at 5 | Leviathan Wakes (699), wanted at 2 |
| added letter (14) | rocom | Room (307) | Room (307), wanted at 1 | Room on the Broom (394), wanted at 2 | Room on the Broom (394), wanted at 2 | A cat called Room 8 (48) | Room on the Broom (394), wanted at 2 |
| added letter (14) | janne of windy poplars | Anne of Windy Poplars (259) | Anne of Windy Poplars (259), wanted at 1 | Messengers of the Wind (5) | Messengers of the Wind (5) | Messengers of the Wind (5) | Messengers of the Wind (5) |
| added letter (14) | ferver | Fever (196) | Fever (196), wanted at 1 | Fever 1793 (262), wanted at 2 | Fever 1793 (262), wanted at 2 | Cabin Fever (1864), wanted at 5 | Fever 1793 (262), wanted at 2 |
| added letter (14) | mainipulation | Manipulation (166) | Manipulation (166), wanted at 1 | Manipulation Techniques (288), wanted at 3 | Manipulation Techniques (288), wanted at 3 | The manipulation of human behavior (29) | Manipulation Techniques (288), wanted at 2 |
| wrong letter (22) | a tame of thrones | A Game of Thrones (14591) | A Game of Thrones (14591), wanted at 1 | To tame a savage (15) | Le tr&#244;ne de fer (A game of Thrones), Tome 10 : Le chaos (6), wanted at 3 | Le tr&#244;ne de fer (A game of Thrones), Tome 10 : Le chaos (6) | Le tr&#244;ne de fer (A game of Thrones), Tome 10 : Le chaos (6) |
| wrong letter (22) | how to yalk to anyone | How to Talk to Anyone (4037) | How to Talk to Anyone (4037), wanted at 1 | How To (156), wanted at 7 | The Royal Diaries Anastasia the Last Grand Dutchess (The Toyal diaries) (17) | How to Talk with Anyone (12), wanted at 2 | How to Talk with Anyone (12), wanted at 2 |
| wrong letter (22) | tich dad poor dad for teens | Rich Dad, Poor Dad for Teens (1804) | Rich Dad, Poor Dad for Teens (1804), wanted at 1 | Simple model locomotive building, introducing LBSC&#x27;s TICH (3) | Gia&#769; tri&#803; va&#768; ti&#769;nh &#273;a da&#803;ng cu&#777;a foklore Cha&#770;u A&#769; trong qua&#769; tri&#768;nh ho&#770;&#803;i nha&#770;&#803;p (2) | Simple model locomotive building, introducing LBSC&#x27;s TICH (3) | Case Interview Questions for Tech Companies (4) |
| wrong letter (22) | kron flame | Iron Flame (1247) | Iron Flame (1247), wanted at 1 | The physics of radiotherapy x-rays and electrons / by Peter Metcalfe, Tomas Kron, and Peter Hoban (6) | The physics of radiotherapy x-rays and electrons / by Peter Metcalfe, Tomas Kron, and Peter Hoban (6) | The physics of radiotherapy x-rays and electrons / by Peter Metcalfe, Tomas Kron, and Peter Hoban (6) | The physics of radiotherapy x-rays and electrons / by Peter Metcalfe, Tomas Kron, and Peter Hoban (6) |
| wrong letter (22) | tuts | Guts (790) | Guts (790), wanted at 1 | Tut&#x27;s mummy (18) | Tums (19) | Tut&#x27;s mummy (18) | Tut&#x27;s mummy (18) |
| swapped letters (59) | a agme of thrones | A Game of Thrones (14591) | A Game of Thrones (14591), wanted at 1 | A (4), wanted at 6 | The Canterbury Tales (530), wanted at 2 | Age of Conan: The Eye of Charon (Age of Conan: a Soldier&#x27;s Quest) (3) | A coming of age (7) |
| swapped letters (59) | igrl in pieces | Girl in Pieces (7549) | Girl in Pieces (7549), wanted at 1 | - | Igra v biser (3) | Calculus Early Transcendentals Single Variable, 9th Edition, Instructor&#x27;s Solutions Manual By Howard Anton, Irl C. Bivens and Stephen Davis (4) | In pieces (22), wanted at 3 |
| swapped letters (59) | ugly olve | Ugly Love (7372) | Ugly Love (7372), wanted at 1 | Ugly (26), wanted at 7 | Ugly (26), wanted at 7 | Ugly (26), wanted at 9 | Ugly (26), wanted at 7 |
| swapped letters (59) | red white oryal blue | Red, White &amp; Royal Blue (5306) | Red, White &amp; Royal Blue (5306), wanted at 1 | Red earth, white lies (13) | Red earth, white lies (13) | Red earth, white lies (13) | Red, white, blue (3), wanted at 4 |
| swapped letters (59) | udne | Dune (5135) | Dune (5135), wanted at 1 | - | Une si longue lettre (347) | Les Mille et une nuits (10) | Une si longue lettre (347) |
| missing word (23) | diary of wimpy kid | Diary of a Wimpy Kid (8691) | Diary of a Wimpy Kid (8691), wanted at 1 | Diary of Wimpy Kid Party Pack (3), wanted at 2 | Diary of Wimpy Kid Party Pack (3), wanted at 2 | Diary of Wimpy Kid Party Pack (3), wanted at 2 | Diary of Wimpy Kid Party Pack (3), wanted at 2 |
| missing word (23) | the gatsby | The Great Gatsby (3824) | The Great Gatsby (3824), wanted at 1 | The great Gatsby, F. Scott Fitzgerald (3), wanted at 3 | The great Gatsby, F. Scott Fitzgerald (3), wanted at 3 | The Great Gatsby / The Last Tycoon (14), wanted at 2 | The Great Gatsby / The Last Tycoon (14), wanted at 2 |
| missing word (23) | the duke i | The Duke and I (1940) | The Duke and I (1940), wanted at 1 | The Duke I Tempted (7), wanted at 3 | The Duke I Tempted (7), wanted at 3 | The Duke I Once Knew (7), wanted at 3 | The Duke I Once Knew (7), wanted at 3 |
| missing word (23) | the of the wild | The Call of the Wild (1146) | The Call of the Wild (1146), wanted at 1 | Man of the Wild (35) | Man of the Wild (35) | Dogs of the Wild (7) | Man of the Wild (35) |
| missing word (23) | the wallpaper | The Yellow Wallpaper (970) | The Yellow Wallpaper (970), wanted at 1 | The wallpaper colouring book (4), wanted at 2 | The wallpaper colouring book (4), wanted at 2 | The wallpaper colouring book (4), wanted at 2 | The wallpaper colouring book (4), wanted at 2 |
| extra word (202) | the crazy 48 laws of power | The 48 Laws of Power (55089) | The 48 Laws of Power (55089), wanted at 1 | The Crazy iris and other stories of the atomic aftermath (11) | The Crazy iris and other stories of the atomic aftermath (11) | Crazy Rich Power Scandal And Tragedy Inside The Johnson Johnson Dynasty (13) | Crazy Rich Power Scandal And Tragedy Inside The Johnson Johnson Dynasty (13) |
| extra word (202) | draw harry potter and the philosophers stone | Harry Potter and the Philosopher&#x27;s Stone (26332) | Harry Potter and the Philosopher&#x27;s Stone (26332), wanted at 1 | Draw (35) | On history and philosophers of history (3) | Harry Potter and the sorcerer&#x27;s stone poster book (175) | Harry Potter and the sorcerer&#x27;s stone poster book (175) |
| extra word (202) | how computer to win friends and influence people | How to Win Friends and Influence People (16545) | How to Win Friends and Influence People (16545), wanted at 1 | How to Win at Nintendo (6) | Summary : How to Win Friends and Influence People by Dale Carnegie (21), wanted at 2 | How to Win at Nintendo (6) | Mastering the Computer Hacking : Guide on How to Hack and the Basics of Ethical Hacking (3) |
| extra word (202) | dragon twisted love | Twisted Love (15808) | Twisted Love (15808), wanted at 1 | 3DO Games Secrets (2) | 3DO Games Secrets (2) | 3DO Games Secrets (2) | I love you, dear dragon (8) |
| extra word (202) | crook a game of thrones | A Game of Thrones (14591) | A Game of Thrones (14591), wanted at 1 | Consult me, to know how to cook meats, poultry, fish, game, vegetables, soups, gravies, sauces, meat pies, puddings, food for the sick, &amp;c.; consult me on confectionary ... consult me on household management and economy; ... consult me on diseases and their remedies ... consult me on how to dye ... consult me also on a thousand other things (3) | Heart Throbs: In Prose and Verse (5), wanted at 8 | Consult me, to know how to cook meats, poultry, fish, game, vegetables, soups, gravies, sauces, meat pies, puddings, food for the sick, &amp;c.; consult me on confectionary ... consult me on household management and economy; ... consult me on diseases and their remedies ... consult me on how to dye ... consult me also on a thousand other things (3) | Consult me, to know how to cook meats, poultry, fish, game, vegetables, soups, gravies, sauces, meat pies, puddings, food for the sick, &amp;c.; consult me on confectionary ... consult me on household management and economy; ... consult me on diseases and their remedies ... consult me on how to dye ... consult me also on a thousand other things (3) |
| joined words (3) | the redbadge of courage | The Red Badge of Courage (256) | The Red Badge of Courage (256), wanted at 1 | The Red Badge of Courage and Selected Short Fiction (4), wanted at 2 | The Red Badge of Courage and Selected Short Fiction (4), wanted at 2 | The Courage of Sarah Noble (149) | The Courage of Sarah Noble (149) |
| joined words (3) | forgetme not | Forget Me Not (28) | Forget Me Not (28), wanted at 1 | Forget Me Not, Stranger (34), wanted at 3 | Forget Me Not, Stranger (34), wanted at 3 | Forget not (4), wanted at 7 | Forget not (4), wanted at 7 |
| joined words (3) | collectedpoems 1934 1952 | Collected Poems, 1934-1952 (20) | Collected Poems, 1934-1952 (20), wanted at 1 | Collected Poems of Dylan Thomas 1934-1952 (New Directions Book) (6), wanted at 2 | Collected Poems of Dylan Thomas 1934-1952 (New Directions Book) (6), wanted at 2 | Many Lives, Many Masters (197) | Complete Short Stories, 1944 -1953 (3) |
| split word (29) | atomic habit s | Atomic Habits (68779) | Atomic Habits (68779), wanted at 1 | Habit Tracker Journal for James Clear&#x27;s Atomic Habits (7), wanted at 2 | Habit Tracker Journal for James Clear&#x27;s Atomic Habits (7), wanted at 2 | Habit Tracker Journal for James Clear&#x27;s Atomic Habits (7) | Habit Tracker Journal for James Clear&#x27;s Atomic Habits (7), wanted at 2 |
| split word (29) | d une | Dune (5135) | Dune (5135), wanted at 1 | D&#x27;une &#233;toile l&#x27;autre (5) | D&#x27;une &#233;toile l&#x27;autre (5) | Une logique de la communication (3) | Une logique de la communication (3), wanted at 2 |
| split word (29) | minds et | Mindset (2821) | Mindset (2821), wanted at 1 | The minds of Billy Milligan (261) | The minds of Billy Milligan (261), wanted at 10 | The minds of Billy Milligan (261) | Minds, brains, and science (14) |
| split word (29) | angels demon s | Angels &amp; Demons (2243) | Angels &amp; Demons (2243), wanted at 1 | God&#x27;s Demon (20), wanted at 2 | God&#x27;s Demon (20), wanted at 2 | The Mammoth Book of Angels &amp; Demons (30) | The Mammoth Book of Angels &amp; Demons (30), wanted at 3 |
| split word (29) | marketing m anagement | Marketing management (1649) | Marketing management (1649), wanted at 1 | Marketing Management First Edition (32), wanted at 2 | Marketing Management First Edition (32), wanted at 2 | Marketing that works (6) | Strategic marketing management (7) |
| title and last name (65) | atomic habits clear | Atomic Habits (68779) | Atomic Habits (68779), wanted at 1 | Summary of Atomic Habits by James Clear (345), wanted at 7 | Summary of Atomic Habits by James Clear (345), wanted at 7 | Summary of Atomic Habits by James Clear (345), wanted at 6 | Summary of Atomic Habits by James Clear (345), wanted at 7 |
| title and last name (65) | the 48 laws of power greene | The 48 Laws of Power (55089) | The 48 Laws of Power (55089), wanted at 1 | Summary : the 48 Laws of Power by Robert Greene (3) | Summary : the 48 Laws of Power by Robert Greene (3) | Summary of the 48 Laws of Power by Robert Greene (343), wanted at 10 | Summary : the 48 Laws of Power by Robert Greene (3) |
| title and last name (65) | it ends with us hoover | It Ends With Us (45836) | It Ends With Us (45836), wanted at 1 | SUMMARY of IT ENDS with US by Colleen Hoover (40), wanted at 4 | SUMMARY of IT ENDS with US by Colleen Hoover (40), wanted at 4 | SUMMARY of IT ENDS with US by Colleen Hoover (40), wanted at 4 | SUMMARY of IT ENDS with US by Colleen Hoover (40), wanted at 4 |
| title and last name (65) | rich dad poor dad kiyosaki | Rich Dad, Poor Dad (40719) | Rich Dad, Poor Dad (40719), wanted at 1 | Summary of Rich Dad Poor Dad by Robert Kiyosaki (65), wanted at 7 | Summary of Rich Dad Poor Dad by Robert Kiyosaki (65), wanted at 7 | Summary of Rich Dad Poor Dad by Robert Kiyosaki (65), wanted at 4 | Summary of Rich Dad Poor Dad by Robert Kiyosaki (65), wanted at 5 |
| title and last name (65) | the psychology of money housel | The Psychology of Money (16929) | The Psychology of Money (16929), wanted at 1 | R&#233;sum&#233; &#171;the Psychology of Money&#187; de Morgan Housel (37), wanted at 3 | R&#233;sum&#233; &#171;the Psychology of Money&#187; de Morgan Housel (37), wanted at 4 | Psychology of Money by Morgan Housel &amp; the Millionaire Next Door by Thomas J. Stanley 2 Books Collection Set (55), wanted at 4 | Psychology of Money by Morgan Housel &amp; the Millionaire Next Door by Thomas J. Stanley 2 Books Collection Set (55), wanted at 4 |
| full name and title (62) | james clear atomic habits | Atomic Habits (68779) | Atomic Habits (68779), wanted at 1 | Habit Tracker Journal for James Clear&#x27;s Atomic Habits (7), wanted at 7 | Habit Tracker Journal for James Clear&#x27;s Atomic Habits (7), wanted at 7 | Summary of Atomic Habits by James Clear (345), wanted at 6 | Summary of Atomic Habits by James Clear (345), wanted at 6 |
| full name and title (62) | robert greene the 48 laws of power | The 48 Laws of Power (55089) | The 48 Laws of Power (55089), wanted at 1 | Summary of the 48 Laws of Power by Robert Greene (343) | Summary of the 48 Laws of Power by Robert Greene (343) | Summary of the 48 Laws of Power by Robert Greene (343) | Summary : the 48 Laws of Power by Robert Greene (3) |
| full name and title (62) | colleen hoover it ends with us | It Ends With Us (45836) | It Ends With Us (45836), wanted at 1 | SUMMARY of IT ENDS with US by Colleen Hoover (40), wanted at 4 | SUMMARY of IT ENDS with US by Colleen Hoover (40), wanted at 4 | SUMMARY of IT ENDS with US by Colleen Hoover (40), wanted at 4 | SUMMARY of IT ENDS with US by Colleen Hoover (40), wanted at 4 |
| full name and title (62) | robert t kiyosaki rich dad poor dad | Rich Dad, Poor Dad (40719) | Rich Dad, Poor Dad (40719), wanted at 1 | Summary of Robert T. Kiyosaki&#x27;s Rich Dad Poor Dad for Teens (8), wanted at 7 | Summary of Robert T. Kiyosaki&#x27;s Rich Dad Poor Dad for Teens (8), wanted at 7 | Summary of Rich Dad Poor Dad by Robert T. Kiyosaki (10), wanted at 2 | Summary of Rich Dad Poor Dad by Robert T. Kiyosaki (10), wanted at 3 |
| full name and title (62) | morgan housel the psychology of money | The Psychology of Money (16929) | The Psychology of Money (16929), wanted at 1 | R&#233;sum&#233; &#171;the Psychology of Money&#187; de Morgan Housel (37), wanted at 4 | R&#233;sum&#233; &#171;the Psychology of Money&#187; de Morgan Housel (37), wanted at 4 | Psychology of Money by Morgan Housel &amp; the Millionaire Next Door by Thomas J. Stanley 2 Books Collection Set (55), wanted at 4 | Psychology of Money by Morgan Housel &amp; the Millionaire Next Door by Thomas J. Stanley 2 Books Collection Set (55), wanted at 4 |

### Luxir wrong

| Text (cases) | Typed | Wanted (readers) | luxir/documented/inline | meilisearch/documented | meilisearch/tuned | typesense/documented | typesense/tuned |
| --- | --- | --- | --- | --- | --- | --- | --- |
| right (7) | programming windows 31 | Programming Windows 3.1 (23) | Programming Windows (12), wanted at 2 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 |
| right (7) | understanding | Understanding (18) | Understanding Comics (445), wanted at 2 | Understanding (18), wanted at 1 | Understanding (18), wanted at 1 | Understanding (18), wanted at 1 | Understanding (18), wanted at 1 |
| right (7) | abnormal | Abnormal (5) | Abnormal Psychology (591), wanted at 4 | Abnormal (5), wanted at 1 | Abnormal (5), wanted at 1 | Abnormal (5), wanted at 1 | Ab Normal (4), wanted at 2 |
| missing letter (48) | the fie print | The Fine Print (1285) | The print (17), wanted at 3 | The (5) | The Fine Print (1285), wanted at 1 | The print (17), wanted at 10 | The print (17), wanted at 10 |
| missing letter (48) | iron fame | Iron Flame (1247) | Fame (54), wanted at 2 | Iron (7), wanted at 4 | Iron Flame (1247), wanted at 1 | Iron Flame (1247), wanted at 1 | Iron Flame (1247), wanted at 1 |
| missing letter (48) | la nit | La Nuit (818) | Nit-pickin&#x27; (3), wanted at 8 | La Peste (1150), wanted at 4 | La Nuit (818), wanted at 1 | La vida es sue&#241;o (74) | La Peste (1150), wanted at 4 |
| doubled letter (14) | caant hurt me | Can&#x27;t Hurt Me (8973) | You Cant Hurt Me (14), wanted at 3 | You Cant Hurt Me (14) | You Cant Hurt Me (14) | Can&#x27;t Hurt Me (8973), wanted at 1 | Can&#x27;t Hurt Me (8973), wanted at 1 |
| doubled letter (14) | prograamming windows 31 | Programming Windows 3.1 (23) | Programming Windows (12), wanted at 2 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 |
| doubled letter (14) | zodiac acadeemy | Zodiac Academy (16) | Zodiac Academy 6 (91), wanted at 7 | Zodiac Academy 6 (91), wanted at 9 | Zodiac Academy 6 (91), wanted at 9 | Zodiac Academy (16), wanted at 1 | Zodiac Academy (16), wanted at 1 |
| added letter (11) | i dosnt love you anymore | I Don&#x27;t Love You Anymore (11479) | I Dont Love You Anymore &gt; the Craziness of Online Celebrity Dating (27), wanted at 2 | I Dont Love You Anymore &gt; the Craziness of Online Celebrity Dating (27) | I Dont Love You Anymore &gt; the Craziness of Online Celebrity Dating (27) | I Don&#x27;t Love You Anymore (11479), wanted at 1 | I Don&#x27;t Love You Anymore (11479), wanted at 1 |
| added letter (11) | fear street super thrillers | Fear Street Super Thriller (28) | Fear Street Super Thriller: Secrets: The Lost Girl; Can You Keep a Secret? (39), wanted at 2 | Fear Street Super Thriller: Secrets: The Lost Girl; Can You Keep a Secret? (39), wanted at 2 | Fear Street Super Thriller: Secrets: The Lost Girl; Can You Keep a Secret? (39), wanted at 2 | Fear Street Super Thriller: Secrets: The Lost Girl; Can You Keep a Secret? (39) | Fear Street Super Thriller (28), wanted at 1 |
| added letter (11) | progxramming windows 31 | Programming Windows 3.1 (23) | Programming Windows (12), wanted at 2 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 |
| wrong letter (12) | cany hurt me | Can&#x27;t Hurt Me (8973) | You Cant Hurt Me (14), wanted at 3 | - | You Cant Hurt Me (14), wanted at 3 | Can&#x27;t Hurt Me (8973), wanted at 1 | Can&#x27;t Hurt Me (8973), wanted at 1 |
| wrong letter (12) | sxile | Exile (439) | Smile (1367), wanted at 2 | Smile (1367) | Smile (1367) | Exile (28), wanted at 1 | Smile (1367), wanted at 2 |
| wrong letter (12) | lkves encore | Love&#x27;s encore (70) | Autumn encore (4), wanted at 2 | Autumn encore (4) | Autumn encore (4) | Love&#x27;s encore (70), wanted at 1 | Love&#x27;s encore (70), wanted at 1 |
| swapped letters (18) | a good girsl guide to murder | A Good Girl&#x27;s Guide to Murder (7034) | Good Girls Guide to Murder Series Collector&#x27;s Edition 4 Books Collection Set by Holly Jackson (a Good Girls Guide to Murder, Good Girl Bad Blood, As Good As Dead and Kill Joy) (14), wanted at 2 | Good Girls Guide to Murder Series Collector&#x27;s Edition 4 Books Collection Set by Holly Jackson (a Good Girls Guide to Murder, Good Girl Bad Blood, As Good As Dead and Kill Joy) (14), wanted at 2 | Good Girls Guide to Murder Series Collector&#x27;s Edition 4 Books Collection Set by Holly Jackson (a Good Girls Guide to Murder, Good Girl Bad Blood, As Good As Dead and Kill Joy) (14), wanted at 2 | A Good Girl&#x27;s Guide to Murder (7034), wanted at 1 | A Good Girl&#x27;s Guide to Murder (7034), wanted at 1 |
| swapped letters (18) | a little lfie | A Little Life (5050) | A little harmless lie (4), wanted at 3 | A Little Life (5050), wanted at 1 | A Little Life (5050), wanted at 1 | A Little Life (5050), wanted at 1 | A Little Life (5050), wanted at 1 |
| swapped letters (18) | new mono | New Moon (1395) | Mono gram&#225;tico (4), wanted at 2 | Mono gram&#225;tico (4), wanted at 5 | Mono gram&#225;tico (4), wanted at 2 | Mono gram&#225;tico (4) | New Moon (1395), wanted at 1 |
| missing word (11) | cant hurt | Can&#x27;t Hurt Me (8973) | You Cant Hurt Me (14), wanted at 2 | You Cant Hurt Me (14), wanted at 3 | You Cant Hurt Me (14), wanted at 3 | Can&#x27;t Hurt Me (8973), wanted at 1 | Can&#x27;t Hurt Me (8973), wanted at 1 |
| missing word (11) | english and composition | English Grammar and Composition (154) | English composition (4), wanted at 4 | English Grammar and Composition (154), wanted at 1 | English Grammar and Composition (154), wanted at 1 | English Composition and Grammar (17), wanted at 6 | English Composition and Grammar (17), wanted at 6 |
| missing word (11) | hotel and design | Hotel planning and design (23) | Hotel design (11), wanted at 8 | Hotel design, planning, and development (19), wanted at 2 | Hotel design, planning, and development (19), wanted at 2 | Hotel planning and design (23), wanted at 1 | Hotel planning and design (23), wanted at 1 |
| extra word (14) | hard times book | Hard Times (482) | The Hard Way (232) | Hard to Kill (8) | Hard to Kill (8) | The worst hard time (39) | Hard Times (482), wanted at 1 |
| extra word (14) | fever panic | Fever (196) | Never Panic Early (5), wanted at 3 | Fever (196), wanted at 1 | From Panic to Power (104) | Never Panic Early (5) | Never Panic Early (5), wanted at 2 |
| extra word (14) | dmt grit | DMT (103) | Grit (771), wanted at 2 | DMT (103), wanted at 1 | Wiccan Journal and Spell Book : Book of Shadows Journal with Blank Line and Dot Grid Pages As Well As Ritual and Spellbook Pages (4), wanted at 3 | DMT (103), wanted at 1 | Grit (771), wanted at 2 |
| joined words (30) | i dontlove you anymore | I Don&#x27;t Love You Anymore (11479) | I Dont Love You Anymore &gt; the Craziness of Online Celebrity Dating (27), wanted at 2 | I Dont Love You Anymore &gt; the Craziness of Online Celebrity Dating (27), wanted at 8 | I Dont Love You Anymore &gt; the Craziness of Online Celebrity Dating (27) | I Don&#x27;t Love You Anymore (11479), wanted at 1 | I Don&#x27;t Love You Anymore (11479), wanted at 1 |
| joined words (30) | canthurt me | Can&#x27;t Hurt Me (8973) | You Cant Hurt Me (14), wanted at 4 | You Cant Hurt Me (14) | You Cant Hurt Me (14) | Can&#x27;t Hurt Me (8973), wanted at 1 | Can&#x27;t Hurt Me (8973), wanted at 1 |
| joined words (30) | charlottesweb | Charlotte&#x27;s Web (4983) | Charlottes Web by E. B. White Student Workbook (15) | Charlottes Web by E. B. White Student Workbook (15) | Charlottes Web by E. B. White Student Workbook (15) | Charlotte&#x27;s Web (4983), wanted at 1 | Charlotte&#x27;s Web (4983), wanted at 1 |
| split word (23) | harry potter and the philo sophers stone | Harry Potter and the Philosopher&#x27;s Stone (26332) | Harry Pot Head and the Philosophers Stoned (4), wanted at 2 | Harry Potter and the Philosopher&#x27;s Stone (26332), wanted at 1 | Harry Potter and the Philosopher&#x27;s Stone (26332), wanted at 1 | Harry Potter and the Philosopher&#x27;s Stone (26332), wanted at 1 | Harry Potter and the Philosopher&#x27;s Stone (26332), wanted at 1 |
| split word (23) | i do nt love you anymore | I Don&#x27;t Love You Anymore (11479) | I Dont Love You Anymore &gt; the Craziness of Online Celebrity Dating (27), wanted at 2 | I Dont Love You Anymore &gt; the Craziness of Online Celebrity Dating (27), wanted at 2 | I Dont Love You Anymore &gt; the Craziness of Online Celebrity Dating (27), wanted at 2 | I Don&#x27;t Love You Anymore (11479), wanted at 1 | I Don&#x27;t Love You Anymore (11479), wanted at 1 |
| split word (23) | a good g irls guide to murder | A Good Girl&#x27;s Guide to Murder (7034) | Good Girls Guide to Murder Series Collector&#x27;s Edition 4 Books Collection Set by Holly Jackson (a Good Girls Guide to Murder, Good Girl Bad Blood, As Good As Dead and Kill Joy) (14), wanted at 2 | Good Girls Guide to Murder Series Collector&#x27;s Edition 4 Books Collection Set by Holly Jackson (a Good Girls Guide to Murder, Good Girl Bad Blood, As Good As Dead and Kill Joy) (14), wanted at 2 | Good Girls Guide to Murder Series Collector&#x27;s Edition 4 Books Collection Set by Holly Jackson (a Good Girls Guide to Murder, Good Girl Bad Blood, As Good As Dead and Kill Joy) (14), wanted at 2 | A Good Girl&#x27;s Guide to Murder (7034), wanted at 1 | A Good Girl&#x27;s Guide to Murder (7034), wanted at 1 |
| title and last name (5) | hitchcock truffaut | Hitchcock (151) | Hitchcock/Truffaut (14), wanted at 2 | Hitchcock/Truffaut (14), wanted at 2 | Hitchcock/Truffaut (14), wanted at 2 | Hitchcock (151), wanted at 1 | Hitchcock (151), wanted at 1 |
| title and last name (5) | programming windows 31 petzold | Programming Windows 3.1 (23) | Programming Windows (12), wanted at 2 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 |
| title and last name (5) | atomic habits journal roo | Atomic Habits Journal (22) | Atomic Habits Daily Journal (242), wanted at 2 | Atomic Habits Journal (22), wanted at 1 | Atomic Habits Journal (22), wanted at 1 | Atomic Habits Journal (22), wanted at 1 | Atomic Habits Journal (22), wanted at 1 |
| full name and title (5) | stephenie meyer twilight | Twilight (7293) | The Stephenie Meyer Twilight companion (4), wanted at 2 | The Stephenie Meyer Twilight companion (4), wanted at 3 | The Stephenie Meyer Twilight companion (4), wanted at 3 | Twilight (7293), wanted at 1 | The Stephenie Meyer Twilight companion (4), wanted at 4 |
| full name and title (5) | e l james grey | Grey (408) | Fifty Shades of Grey (7474), wanted at 2 | Fifty Shades Of Mr Darcy A Parody (7), wanted at 4 | Fifty Shades of Grey (7474), wanted at 2 | Grey (408), wanted at 1 | Grey (408), wanted at 1 |
| full name and title (5) | charles petzold programming windows 31 | Programming Windows 3.1 (23) | Programming Windows (12), wanted at 2 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 | Programming Windows 3.1 (23), wanted at 1 |

## Transport control for luxir/documented/default

## Luxir transport control (c32/t4)

`GET /health` uses the same native HTTP replay driver and client/server CPU sets as the search cells. It measures client, kernel/network, and Luxir HTTP handling without index work. QPS is the median of measured repetitions; search timings are not rescaled by this control.

| Server variant | Median QPS | Rep QPS min-max | Client cores busy | Reps x seconds | Network | Result |
|---|---:|---:|---:|---|---|---|
| default | 690,732 | 676,429-693,510 | 4.00 | 3 x 10.0s | isolated-loopback | `controls/luxir-HEALTH@c32+t4.json` |

- `default` at 2026-12-30T02:13:57.878113+00:00: client CPUs `14-15,30-31`, server CPUs `0-13,16-29`; OS `Linux-7.0.0-31-generic-x86_64-with-glibc2.43`.
  Replay SHA-256 `fb3c239d2e4630c769840c1eae4bb1946911ca74e47ad6410aab5e74bb9a9e0e`; Luxir SHA-256 `7b415bbf5cc216e5061e56bbbe4f63584f0ff7256c954bcd4d643910b924f13c`.

## Transport control for luxir/documented/inline

## Luxir transport control (c32/t4)

`GET /health` uses the same native HTTP replay driver and client/server CPU sets as the search cells. It measures client, kernel/network, and Luxir HTTP handling without index work. QPS is the median of measured repetitions; search timings are not rescaled by this control.

| Server variant | Median QPS | Rep QPS min-max | Client cores busy | Reps x seconds | Network | Result |
|---|---:|---:|---:|---|---|---|
| default | 694,860 | 689,905-704,276 | 4.00 | 3 x 10.0s | isolated-loopback | `controls/luxir-HEALTH@c32+t4.json` |

- `default` at 2026-12-30T02:08:50.931645+00:00: client CPUs `14-15,30-31`, server CPUs `0-13,16-29`; OS `Linux-7.0.0-31-generic-x86_64-with-glibc2.43`.
  Replay SHA-256 `fb3c239d2e4630c769840c1eae4bb1946911ca74e47ad6410aab5e74bb9a9e0e`; Luxir SHA-256 `7b415bbf5cc216e5061e56bbbe4f63584f0ff7256c954bcd4d643910b924f13c`.

## Errors and request flags

### Replay total / failed / completed after the all-busy window

| Run | List | Phase | readers | alike |
| --- | --- | --- | --- | --- |
| luxir/documented/default | typing | serial | 17467 / 0 / 0 | 19777 / 0 / 0 |
| luxir/documented/default | finished | serial | 11396 / 0 / 0 | 11532 / 0 / 0 |
| luxir/documented/default | mistyped | serial | 17589 / 0 / 0 | 19916 / 0 / 0 |
| luxir/documented/default | typing | parallel | 80008 / 0 / 7282 | 80008 / 0 / 6628 |
| luxir/documented/default | finished | parallel | 32000 / 0 / 1006 | 32000 / 0 / 1228 |
| luxir/documented/inline | typing | serial | 17467 / 0 / 0 | 19777 / 0 / 0 |
| luxir/documented/inline | finished | serial | 11396 / 0 / 0 | 11532 / 0 / 0 |
| luxir/documented/inline | mistyped | serial | 17589 / 0 / 0 | 19916 / 0 / 0 |
| luxir/documented/inline | typing | parallel | 80008 / 0 / 16261 | 80008 / 0 / 16353 |
| luxir/documented/inline | finished | parallel | 32000 / 0 / 4929 | 32000 / 0 / 5256 |
| meilisearch/documented | typing | serial | 17467 / 0 / 0 | 19777 / 0 / 0 |
| meilisearch/documented | finished | serial | 11396 / 0 / 0 | 11532 / 0 / 0 |
| meilisearch/documented | mistyped | serial | 17589 / 0 / 0 | 19916 / 0 / 0 |
| meilisearch/documented | typing | parallel | 80008 / 0 / 5073 | 80008 / 0 / 4440 |
| meilisearch/documented | finished | parallel | 32000 / 0 / 1199 | 32000 / 0 / 1091 |
| meilisearch/tuned | typing | serial | 17467 / 0 / 0 | 19777 / 0 / 0 |
| meilisearch/tuned | finished | serial | 11396 / 0 / 0 | 11532 / 0 / 0 |
| meilisearch/tuned | mistyped | serial | 17589 / 0 / 0 | 19916 / 0 / 0 |
| meilisearch/tuned | typing | parallel | 80008 / 0 / 4146 | 80008 / 0 / 5698 |
| meilisearch/tuned | finished | parallel | 32000 / 0 / 1241 | 32000 / 0 / 1597 |
| typesense/documented | typing | serial | 17467 / 0 / 0 | 19777 / 0 / 0 |
| typesense/documented | finished | serial | 11396 / 0 / 0 | 11532 / 0 / 0 |
| typesense/documented | mistyped | serial | 17589 / 0 / 0 | 19916 / 0 / 0 |
| typesense/documented | typing | parallel | 80008 / 0 / 13428 | 80008 / 0 / 8177 |
| typesense/documented | finished | parallel | 32000 / 0 / 3361 | 32000 / 0 / 4166 |
| typesense/tuned | typing | serial | 17467 / 0 / 0 | 19777 / 0 / 0 |
| typesense/tuned | finished | serial | 11396 / 0 / 0 | 11532 / 0 / 0 |
| typesense/tuned | mistyped | serial | 17589 / 0 / 0 | 19916 / 0 / 0 |
| typesense/tuned | typing | parallel | 80008 / 0 / 15526 | 80008 / 0 / 12033 |
| typesense/tuned | finished | parallel | 32000 / 0 / 2089 | 32000 / 0 / 2228 |
| typesense/documented (caches=on) | typing | serial | 17467 / 0 / 0 | 19777 / 0 / 0 |
| typesense/documented (caches=on) | finished | serial | 11396 / 0 / 0 | 11532 / 0 / 0 |
| typesense/documented (caches=on) | mistyped | serial | 17589 / 0 / 0 | 19916 / 0 / 0 |
| typesense/documented (caches=on) | typing | parallel | 80008 / 0 / 10166 | 80008 / 0 / 7626 |
| typesense/documented (caches=on) | finished | parallel | 32000 / 0 / 3136 | 32000 / 0 / 3980 |

### Relevance total / non-200 / transport or decode / cut off / cutoff unknown / short page

| Run | List | readers | alike |
| --- | --- | --- | --- |
| luxir/documented/default | typing | 17467 / 0 / 0 / 0 / 0 / 449 | 19777 / 0 / 0 / 0 / 0 / 611 |
| luxir/documented/default | finished | 11396 / 0 / 0 / 0 / 0 / 1655 | 11532 / 0 / 0 / 0 / 0 / 2214 |
| luxir/documented/default | mistyped | 17589 / 0 / 0 / 0 / 0 / 545 | 19916 / 0 / 0 / 0 / 0 / 744 |
| luxir/documented/inline | typing | 17467 / 0 / 0 / 0 / 0 / 449 | 19777 / 0 / 0 / 0 / 0 / 611 |
| luxir/documented/inline | finished | 11396 / 0 / 0 / 0 / 0 / 1655 | 11532 / 0 / 0 / 0 / 0 / 2214 |
| luxir/documented/inline | mistyped | 17589 / 0 / 0 / 0 / 0 / 545 | 19916 / 0 / 0 / 0 / 0 / 744 |
| meilisearch/documented | typing | 17467 / 0 / 0 / 0 / 17467 / 265 | 19777 / 0 / 0 / 0 / 19777 / 521 |
| meilisearch/documented | finished | 11396 / 0 / 0 / 0 / 11396 / 777 | 11532 / 0 / 0 / 0 / 11532 / 953 |
| meilisearch/documented | mistyped | 17589 / 0 / 0 / 0 / 17589 / 895 | 19916 / 0 / 0 / 0 / 19916 / 1136 |
| meilisearch/tuned | typing | 17467 / 0 / 0 / 0 / 17467 / 257 | 19777 / 0 / 0 / 0 / 19777 / 498 |
| meilisearch/tuned | finished | 11396 / 0 / 0 / 0 / 11396 / 938 | 11532 / 0 / 0 / 0 / 11532 / 1235 |
| meilisearch/tuned | mistyped | 17589 / 0 / 0 / 0 / 17589 / 347 | 19916 / 0 / 0 / 0 / 19916 / 690 |
| typesense/documented | typing | 17467 / 0 / 0 / 0 / 0 / 6960 | 19777 / 0 / 0 / 0 / 0 / 9504 |
| typesense/documented | finished | 11396 / 0 / 0 / 0 / 0 / 8499 | 11532 / 0 / 0 / 0 / 0 / 10122 |
| typesense/documented | mistyped | 17589 / 0 / 0 / 0 / 0 / 6968 | 19916 / 0 / 0 / 0 / 0 / 9467 |
| typesense/tuned | typing | 17467 / 0 / 0 / 0 / 0 / 58 | 19777 / 0 / 0 / 0 / 0 / 79 |
| typesense/tuned | finished | 11396 / 0 / 0 / 0 / 0 / 172 | 11532 / 0 / 0 / 0 / 0 / 218 |
| typesense/tuned | mistyped | 17589 / 0 / 0 / 0 / 0 / 192 | 19916 / 0 / 0 / 0 / 0 / 210 |
| typesense/documented (caches=on) | typing | 17467 / 0 / 0 / 0 / 0 / 6959 | 19777 / 0 / 0 / 0 / 0 / 9503 |
| typesense/documented (caches=on) | finished | 11396 / 0 / 0 / 0 / 0 / 8499 | 11532 / 0 / 0 / 0 / 0 / 10122 |
| typesense/documented (caches=on) | mistyped | 17589 / 0 / 0 / 0 / 0 / 6965 | 19916 / 0 / 0 / 0 / 0 / 9466 |

