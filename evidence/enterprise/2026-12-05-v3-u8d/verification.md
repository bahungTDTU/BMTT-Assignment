# U8D scoped security verification

Date 2026-12-05. The review covered local `upgrade/urs-enterprise` work through U8D on entry HEAD `51253ae`. The [route and trust inventory](../../../docs/upgrade/security-verification.md#v3-route-and-trust-inventory) records the policy, method and scope checks. No public system was tested.

- Found that an outstanding enrollment preview could become eligible after revoking and regranting the same permissions. The application now discards pending work on Registrar role removal or account disable. Credential and factor replacement also discard pending state. The new tests use normal authorized account-management actions and verify that regranting the role or re-enabling the account leaves the earlier preview unavailable. There is no migration or grants change.
- Windows/Edge passed 131/131 in 58.51 s and Docker/Chromium passed 131/131 in 48.61 s. No failures or skips. `pip-audit --strict -r source/requirements-staging.txt` returned exit 0 and reported no known vulnerabilities. The redacted check of 238 source and document files found no likely credential material under the selected patterns.
- Loopback HTTPS verified the certificate, CSRF and session cookie flags, HSTS, no-store readiness, safe Host handling and Student access scope. `manage.py check --deploy` reported only the documented loopback warnings `security.W005` and `security.W021`. The reviewed PostgreSQL package and privilege baseline remains scoped to the supported local profile.

| Docker Scout 1.28.0, local `linux/amd64` | Image ID | High and critical |
|---|---|---|
| PostgreSQL staging | `98130a921fbfebc52f60bbb707e7f7758689333e233d1f434ddb86e0a1f65100` | 0 high, 0 critical |
| Django/Gunicorn staging after the preview fix | `a3272ae3cc0d42d83b84e91ac1850ed72628bc7cd91e0f94178d11c6ae68a1ca` | 0 high, 0 critical |
| Nginx staging | `041da81fb8d0fcf511dc76f08de848e99f4db5b65a8ef2ed006040646ffca5db` | 0 high, 0 critical |

No confirmed unresolved critical or high issue was found in this local verification scope. This result is specific to the inspected builds, scan date and supported platform. Public deployment, independent review, phishing-resistant authentication and operational key custody retain separate requirements. T18 and T19 remain separately marked as partial literal assignment matches.
