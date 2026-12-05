# V4 local performance and operational quality

The existing E2 workload ran on a fresh synthetic HTTPS staging project after the final roster query change. Seed `20261205` added 1,000 Students, 50 Lecturers, 100 offerings, 5,000 enrollments and 15,020 audit rows. Ten clients sent 392 requests in each run including 240 warmed reads. [V3 method and baseline](../v3/performance-comparison.md) · [V4 raw summaries](../../../evidence/enterprise/2026-12-05-v4-08/workload-summary.json)

| Run | Warm server p95 | Warm client p95 | Warm requests/s |
|---|---:|---:|---:|
| V3 E2 historical baseline | 35.62 ms | 149.57 ms | 84.57 |
| V4 trial 1 | 34.93 ms | 150.03 ms | 78.48 |
| V4 trial 2 | 33.90 ms | 149.45 ms | 80.24 |
| V4 trial 3 | 35.26 ms | 152.96 ms | 77.10 |
| V4 median | 34.93 ms | 150.03 ms | 78.48 |

All 1,176 requests received the expected status and matched a server timing record. The 24 grade writes matched 24 successful audit events and both histories reached revision 13. The warmed throughput was lower than the historical comparison while p95 stayed near the old values. These brief same-host results estimate local behavior only.

The first V4 profile used nine roster queries. Loading the offering term with its authorized offering removed the lazy lookup. Small and full fixture counts matched at six for Student records, filtered Student records, enrollments and grade register, seven for audit, and eight for the roster. Seven focused tests passed after the query change. [Initial profile](../../../evidence/enterprise/2026-12-05-v4-08/query-profiles-before-roster-fix.json) · [Final profile](../../../evidence/enterprise/2026-12-05-v4-08/query-profiles.json)

The V3 CSS was 7,410 raw bytes. V4 carries 18,106 bytes of CSS and 2,337 bytes of JS for responsive navigation, keyboard handling, password visibility and the redesigned components. Edge Resource Timing measured 21,043 bytes of actual cold CSS/JS transfer and zero warm transfer on sign-in. The 720 CSS px review represents an effective 200% layout width for a 1440 px viewport. [Transfer receipt](../../../evidence/enterprise/2026-12-05-v4-08/asset-transfer.json)
