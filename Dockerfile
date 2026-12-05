ARG PYTHON_BASE=python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
ARG STAGE_OPENSSL=3.5.10-1~deb13u1
FROM ${PYTHON_BASE} AS python-deps
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY source/requirements.txt source/requirements.txt
RUN python -m pip install --no-cache-dir -r source/requirements.txt \
 && useradd --create-home --uid 10001 urs

FROM python-deps AS app
COPY source source
COPY database database
USER urs

FROM app AS staging
USER root
ARG STAGE_OPENSSL
COPY source/requirements-staging.txt source/requirements-staging.txt
COPY ops/check_web.py ops/check_web.py
RUN apt-get update \
 && apt-get install -y --no-install-recommends --only-upgrade "libssl3t64=${STAGE_OPENSSL}" "openssl=${STAGE_OPENSSL}" \
 && rm -rf /var/lib/apt/lists/* \
 && python -m pip install --no-cache-dir -r source/requirements-staging.txt \
 && install -d -o urs -g urs /run/urs \
 && URS_SECRET_KEY=collectstatic-placeholder URS_DB_PASSWORD=unused URS_STATIC_ROOT=/app/source/collected-static \
    python source/manage.py collectstatic --noinput
USER urs

FROM postgres:16@sha256:ce81150802644ddfac1db4da9e63be6f2a3818aa6ee98a7a28838aeea65dc37a AS staging-db-rootfs
ARG STAGE_OPENSSL
# The upstream entrypoint invokes gosu only when started as root.
RUN apt-get update \
 && apt-get install -y --no-install-recommends --only-upgrade "libssl3t64=${STAGE_OPENSSL}" "openssl=${STAGE_OPENSSL}" \
 && rm -rf /var/lib/apt/lists/* \
 && rm /usr/local/bin/gosu

# Ship the patched filesystem without the upstream layer containing gosu.
# Keep these runtime settings aligned with the pinned PostgreSQL image.
FROM scratch AS staging-db
COPY --from=staging-db-rootfs / /
ENV PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/lib/postgresql/16/bin \
    LANG=en_US.utf8 PG_MAJOR=16 PG_VERSION=16.16-1.pgdg13+1 PGDATA=/var/lib/postgresql/data
USER postgres
VOLUME ["/var/lib/postgresql/data"]
EXPOSE 5432
STOPSIGNAL SIGINT
ENTRYPOINT ["docker-entrypoint.sh"]
CMD ["postgres"]

FROM ghcr.io/nginx/nginx-unprivileged:1.30.8-trixie@sha256:7ade16444ac7cb913655376bf965606e77244aa56e0c1deed4327fc335b0bb10 AS staging-proxy
USER root
ARG STAGE_OPENSSL
RUN apt-get update \
 && apt-get install -y --no-install-recommends --only-upgrade "libssl3t64=${STAGE_OPENSSL}" "openssl=${STAGE_OPENSSL}" \
 && apt-get purge -y --auto-remove nginx-module-image-filter \
 && rm -rf /var/lib/apt/lists/*
USER 101

FROM python-deps AS tests
COPY tests/requirements.txt tests/requirements.txt
RUN apt-get update \
 && apt-get install -y --no-install-recommends libatomic1 \
 && python -m pip install --no-cache-dir -r tests/requirements.txt \
 && PLAYWRIGHT_BROWSERS_PATH=/opt/urs-browser python -m playwright install --with-deps chromium \
 && chmod -R a+rX /opt/urs-browser \
 && rm -rf /var/lib/apt/lists/*
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/urs-browser
COPY source source
COPY database database
COPY tests tests
COPY pytest.ini .
COPY scripts/smoke_demo.py scripts/smoke_demo.py
USER urs
