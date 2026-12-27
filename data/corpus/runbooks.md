# Service Runbooks

## Retry & Circuit Breaker Policy
Services must cap retry attempts at 3 with exponential backoff and jitter. When error rate exceeds 5% over 60s, open the circuit breaker for 30s.

## Latency SLOs
P95 read latency must stay below 250ms. Multi-agent orchestration runs enforce a hard wall-clock budget per task.
