# Local staging operations

This profile is for a disposable local exercise with synthetic records. It serves HTTPS on `127.0.0.1`, with a generated 30-day certificate for `localhost` and `127.0.0.1`. The repository's regular `compose.yaml` still provides the assignment demo and test environment.

## Start and verify

Prerequisites are Docker Desktop or Docker Engine with Compose v2, Python 3.12, OpenSSL and a local Docker context. Use a different Compose project and environment file for each exercise. Store credentials and TLS material under the ignored `.local` directory, using a private OS account and restrictive ACLs for that directory on Windows.

```sh
mkdir -p .local
python scripts/new_demo_env.py .local/stage-origin.env --staging --tls-dir .local/stage-origin-tls --port 8443
docker compose -f compose.staging.yaml --env-file .local/stage-origin.env -p urs-stage-origin config --quiet
docker compose -f compose.staging.yaml --env-file .local/stage-origin.env -p urs-stage-origin up -d --build --wait proxy
docker compose -f compose.staging.yaml --env-file .local/stage-origin.env -p urs-stage-origin exec -T web python source/manage.py check --deploy
curl --fail --cacert .local/stage-origin-tls/loopback.crt https://127.0.0.1:8443/health/ready/
```

PowerShell users can create the directory with `New-Item -ItemType Directory -Force .local` and invoke `curl.exe`. Use `--openssl` with an executable path when OpenSSL is outside PATH. CI uses the hostname verifier and explicit certificate file. For manual browser use, trust the certificate in a dedicated testing environment or use the Playwright smoke with the generated certificate's SPKI pin. Avoid installing the certificate in a system-wide trust store.

The normal staging setup creates the first administrator from `URS_BOOTSTRAP_USER` and `URS_BOOTSTRAP_PASSWORD` using the trusted connection. To test all five built-in users, run the following one-off command on a **fresh synthetic** project before the normal `up`:

```sh
docker compose -f compose.staging.yaml --env-file .local/stage-origin.env -p urs-stage-origin run --build --rm setup python source/manage.py setup_urs --demo
```

Each service uses the same project name in successive commands. `ps -a` shows the completed setup, healthy database and healthy web/proxy. `stop` pauses a project and keeps its volumes. Restart with `up -d --wait proxy`.

## Boundaries and configuration

Only non-root Nginx publishes a port. Gunicorn runs Django as UID 10001, uses a read-only root filesystem and receives requests through a Unix socket mounted only by the web service and proxy. PostgreSQL runs directly as its operating-system user on a separate internal network with a named storage volume. Django serves collected CSS through WhiteNoise. Two synchronous workers and a 30-second timeout are starting values for this local profile. Workload sizing belongs to U6.

Nginx sets the forwarded scheme and source itself and discards other forwarding forms. Django treats the source as the Nginx peer address. Docker Desktop may coalesce loopback clients to a single peer address. Leave TLS and that trusted header boundary intact if adapting the profile. The internal local app receives TLS scheme metadata through the Unix socket. Stage issues Secure, HttpOnly, SameSite=Lax session and CSRF cookies and uses a five-minute HSTS policy on the local certificate. The separate assignment HTTP profile is unchanged.

Django deploy checks report `security.W005` for HSTS subdomains and `security.W021` for preload. Loopback has no delegated subdomains or public preload domain, so those settings remain off. CI leaves both warnings visible and fails on any additional warning.

The owner credential is only available to the PostgreSQL and setup services. The local official PostgreSQL image provisions `urs_owner` as its bootstrap administrator. Web connects only as `urs_app`. The Django Administrator role is an application role. Staging credentials, certificate key and environment file are generated outside tracked files. Update pinned image digests and package versions together with a rebuild, dependency scan and regression run.

## Backup and restore drill

The local recovery tool requires a local daemon and an explicitly named `urs-stage-*` project. It writes an archive and SHA-256 sidecar inside `.local`. Protect these files as data backups. They contain the application records and account password hashes from the database. Django session and login-quota contents are omitted and users sign in again after recovery. The archive omits cluster roles, grants and staging secrets. The destination uses its own generated secrets and runs trusted setup to re-create the runtime role and canonical grants.

For a controlled comparison, quiesce writes to the source with `stop proxy web` while leaving the source database running. Generate a separate target configuration and use a new Compose project. A normal restore populates a fresh empty database. The tool checks the digest and refuses a populated target.

```sh
python scripts/new_demo_env.py .local/stage-restored.env --staging --tls-dir .local/stage-restored-tls --port 8444
docker compose -f compose.staging.yaml --env-file .local/stage-origin.env -p urs-stage-origin stop proxy web
python scripts/local_recovery.py --project urs-stage-origin --env-file .local/stage-origin.env snapshot
python scripts/local_recovery.py --project urs-stage-origin --env-file .local/stage-origin.env backup .local/stage-drill.dump
python scripts/local_recovery.py --project urs-stage-restored --env-file .local/stage-restored.env restore .local/stage-drill.dump
python scripts/local_recovery.py --project urs-stage-restored --env-file .local/stage-restored.env snapshot
docker compose -f compose.staging.yaml --env-file .local/stage-restored.env -p urs-stage-restored up -d --build --wait proxy
curl --fail --cacert .local/stage-restored-tls/loopback.crt https://127.0.0.1:8444/health/ready/
```

Compare row counts and SHA-256 digests before making requests that write on the target, including login. The snapshot reports fingerprints of ordered complete rows from 13 persistent tables, including audit and grade history. After setup, verify the runtime ACLs and run `python scripts/check_staging_https.py 8444 .local/stage-restored-tls/loopback.crt --credential-file .local/stage-origin.env` for a synthetic Student sign-in. The original account password comes from the source database. Measure dump, restore and time until HTTPS and login are usable. The exercise uses illustrative targets of 24 hours for RPO and two hours for RTO. The local drill does not schedule backups or measure data loss under ongoing writes.

## Health, logging and incident handling

- `/health/live/` returns a minimal response without accessing the database. `/health/ready/` checks required database connectivity and audit table access as the runtime role. A failed check returns a generic HTTP 503. `docker compose ps` exposes service state.
- Read logs with `docker compose … logs --since 10m web proxy`. Django operational logs record request ID, UTC time, method, named route, elapsed time, status and error category. Nginx emits response status and duration with the upstream request ID. These formats exclude bodies, cookie values and raw URLs. Routine Django security exception messages and Nginx error messages are suppressed in this staging profile to keep untrusted URL or header text out of exported logs. Use local service and health checks for diagnosis. The protected database audit trail is separate.
- For elevated 503 rates, check database and application health first, then confirm the owner setup completed. If the database is reachable and readiness still fails, inspect migrations and effective runtime grants through the trusted identity. Never retry web requests with the owner credential.
- For repeated login failures, inspect the read-only Auditor history and correlate approved operator troubleshooting with the response's request ID. For suspected account compromise, disable the affected account and use the trusted operator recovery workflow before returning access to its verified owner.
- Check maintenance with `docker compose … run --rm setup python source/manage.py prune_auth_state --dry-run`. Remove expired sessions and quota rows with the same command without `--dry-run`. Audit retention requires a separate approved process.
- To rotate secrets locally, stop the web service and update the staging environment through a protected channel. Rotate the runtime database credential by rerunning setup with the new runtime password. Rotate the PostgreSQL owner credential through the trusted database administration path before changing its environment value. Recreate affected services. A changed Django signing secret requires users to sign in again.
- For a failed migration, preserve the original database and restore the verified pre-change archive to a separate staging project using the matching application revision. Validate data, grants and login before any authorized cutover. A backup cannot recover later writes.

Operations owner and incident contact remain team-assigned. Storage retention, alerting and public TLS require a deployment decision. [U5 verification evidence](../../evidence/enterprise/README.md#u5)
