# Release follow-up verification

Run date 2026-12-05 on Windows with Docker Desktop and `linux/amd64` containers. Values below belong to local synthetic environments.

| Check | Result |
|---|---|
| Local Docker inventory before verification | 55 stopped containers across 17 Compose projects and zero running. The 15 URS projects accounted for 53 of those stopped containers. |
| Clean demo `urs-release-finish-demo` | `db` and `web` were both running and healthy. One-time `setup` and five-role `smoke` ran with `--rm`. `docker compose ps -a` reported just the two services in that project after the acceptance flow. |
| HTTPS staging `urs-stage-release-finish` | `db`, `web` and `proxy` were running and healthy. `setup` finished and exited. TLS 1.3 verified the certificate and hostname. Readiness returned 200 with HSTS and `Cache-Control: no-store`. |
| Fresh staging | Startup on an empty database succeeded with no migration drift. For the Student check, `setup_urs --demo` was run first on a separate empty volume. HTTPS Student login and role isolation passed. |
| Restored sample | Loaded the prior 70,494-byte U5 backup into a separately named database volume. All 13 persistent table fingerprints matched the [original snapshot](../2026-12-05-u5/source-snapshot.txt) after restarting with the image below. Verified HTTPS login with the restored synthetic Student account, session flags and role isolation. |
| PostgreSQL runtime | Version 16.16, UID 999, no `/usr/local/bin/gosu` and one filesystem layer. The container image ID matched the scanned image. |
| Docker Scout 1.28.0 | Indexed 205 packages and reported zero critical and high findings on this image when filtered to those two severities. |

The image ID was `sha256:4119b16eda7e023a5b7e36ce71f7297180ccaf97f9c926a10fc8da09793f3b9e`. Its single filesystem layer was `sha256:b6f375ee315e937fe645f97922eac73a0a41e700ac1597fc7fe50878ed402ae2`. The [U5 scan](../2026-12-05-u5/security-scan.md) documents the previous result for the earlier layered PostgreSQL image.

The merged U0–U7 baseline passed both GitHub Actions jobs on the [PR head](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47403761415) and passed the [merge-commit run](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47403789293). Each later commit is checked in the [upgrade branch history for this workflow](https://github.com/bahungTDTU/BMTT-Assignment/actions/workflows/verification.yml?query=branch%3Aupgrade%2Furs-enterprise).
