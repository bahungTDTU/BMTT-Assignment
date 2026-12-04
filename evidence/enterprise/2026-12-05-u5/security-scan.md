# U5 dependency and image review

## Scope and results

| Check | Actual result |
|---|---|
| `pip-audit 2.10.1 --strict -r source/requirements-staging.txt` | No known vulnerabilities reported. [Output](pip-audit.txt) |
| Docker Scout 1.28.0, HIGH and CRITICAL, staged web image | Zero reported at the selected severities after switching to Debian Trixie and applying the OpenSSL update. [Output](scout-web.txt) |
| Docker Scout 1.28.0, HIGH and CRITICAL, staged Nginx image | Zero reported at the selected severities after switching to Trixie, applying the OpenSSL update and removing the unused image filter and its dependencies. HTTPS was reverified after the rebuild. [Scanner](scout-proxy.txt), [HTTPS retest](proxy-https.txt) |
| Docker Scout 1.28.0, HIGH and CRITICAL, staged PostgreSQL image | 4 critical and 30 high matches for one inherited Go stdlib component. Scout points to `/usr/local/bin/gosu` in an upstream layer. The final filesystem has no `gosu` file and the retained upstream entrypoint ran as non-root through fresh start, backup and recovery. The image still contains the original lower layer. [Scanner](scout-db.txt), [finding location](scout-db-locations.txt), [runtime verification](db-layer-check.txt) |

Initial Bookworm web findings covered PAM and zlib. The local staging images pin OpenSSL and libssl to Debian's security build `3.5.10-1~deb13u1`. The initial Alpine proxy scan covered OS libraries, and the Debian replacement's remaining Expat findings were removed with the unused image filter. [Debian PAM tracker](https://security-tracker.debian.org/tracker/CVE-2025-6020), [Debian zlib tracker](https://security-tracker.debian.org/tracker/CVE-2026-85091), [Debian OpenSSL tracker](https://security-tracker.debian.org/tracker/CVE-2026-107496).

The database finding remains visible for release review. The operational conclusion is limited to the tested runtime filesystem and entrypoint. These results apply to the staging Python dependencies and the three local Linux/amd64 images at the time of the scan. They do not cover other profiles, lower severities, a hosted workflow run, a penetration test or public production approval.
