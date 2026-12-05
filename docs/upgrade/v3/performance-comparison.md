# V3 performance comparison

The E2 run used Docker Desktop 29.10.1 on the same Intel Core i7-11800H host reported in U6, with 16 logical CPUs and 8,214,888,448 bytes available to Docker. HTTPS used a trusted loopback certificate, PostgreSQL 16.16 and two synchronous Gunicorn workers. Seed `20261205` added 1,000 Students, 50 Lecturers, 100 offerings, 5,000 enrollments and 15,020 illustrative audit rows to the normal demo data. The previous and current measurements each use ten simulated clients and the same request phases. OS and database caches were retained.

| Metric | U6 | V3 E2 |
|---|---:|---:|
| Warmed reads | 240 | 240 |
| Warmed read throughput | 90.09 requests/s | 84.57 requests/s |
| Warmed read server p95 | 27.95 ms | 35.62 ms |
| Warmed read client p95 | 130.84 ms | 149.57 ms |
| Login wave client p95 | 808.11 ms | 691.89 ms |
| Mixed read/write server p95 | 26.04 ms | 35.53 ms |
| Unexpected responses / HTTP 5xx | 0 / 0 | 0 / 0 |

All 392 requests had matching server timing records. The eight measured grade saves had eight matching audit events and both grade histories reached revision five. All warmed routes stayed below the 500 ms server p95 target for this local benchmark. V3 warm-read latency increased and throughput decreased in the sample. Current PostgreSQL request profiles show one additional lookup for server-side session inventory on ordinary worklists, and an additional aggregate on the roster. This explains added queries, though the measurement does not isolate their contribution to wall-clock latency.

The small and full datasets each used six queries for Students, filtered Student records, enrollments and the grade register, seven for audit history and eight for an assigned roster. The full profile had 1,002 Students, 5,003 enrollments and a database size of 16,366,615 bytes. [Small profile](../../../evidence/enterprise/2026-12-05-v3-e2/queries-small.json) · [Full profile](../../../evidence/enterprise/2026-12-05-v3-e2/queries-full.json)

A separate native measurement checked the limits of the CSV helpers. Encoding 500 rows took 7.74 ms with 253,780 bytes of traced peak allocations. Parsing 50 import rows took 0.51 ms with 26,198 bytes of traced peak allocations. Both attempts one above the row limit were rejected. These are in-process samples without HTTP transport or database validation times. [CSV limit measurements](../../../evidence/enterprise/2026-12-05-v3-e2/csv-limits.json)

These are short, same-host observations on synthetic data. They do not establish public capacity, an SLA or the likely distribution of production traffic. [Prior U6 method](../performance-plan.md) · [E2 measurements](../../../evidence/enterprise/2026-12-05-v3-e2/performance.json)
