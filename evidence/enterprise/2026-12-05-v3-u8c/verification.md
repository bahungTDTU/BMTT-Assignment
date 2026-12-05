# U8C local verification

Date 2026-12-05. `upgrade/urs-enterprise` at entry HEAD `51253ae` with local work through U8C. Migration `0007_csv_enrollment_preview` adds a single temporary preview table and the export/import audit event types. The web role can select, insert and delete preview records. The capability grants no new academic actions to any role.

| Check | Actual outcome |
|---|---|
| Windows/Edge `python -m pytest -v --tb=line --junitxml=.local/v3-u8c-native.xml` | Exit 0, 129 passed in 48.07 s, no failures or skips. |
| Docker/Chromium `docker compose run --rm -T tests` with read-only current source, tests and database mounts | Exit 0, 129 passed in 38.05 s, no failures or skips. |
| Real application `urs-v3-u8c-demo` with PostgreSQL role `urs_app` | Fresh launcher and migration 0007 succeeded. The Registrar uploaded, previewed and confirmed a new enrollment. In a separate browser session, the Student CSV included the new offering and excluded the other student's data. Migration drift reported no changes. |
| Limits and authorization | The tests verified formula-shaped text with Unicode and quoting, filtered roster scope, export row and byte limits, rejected multipart size and malformed or duplicate rows, preview ownership and replacement, stale permissions and references, CSRF and replay. |
| Atomicity | Concurrent confirmations committed one batch. A simulated failure to write the batch audit rolled back enrollment inserts and their individual audit events. |

An intermediate regression occurred when header actions used the row-action CSS class. Separating those classes restored the existing keyboard and 390-pixel row-action test without changing the test. [Test source](../../../tests/test_v3_exchange.py) · [Format, limits and policy](../../../docs/upgrade/adr/0005-data-exchange.md).
