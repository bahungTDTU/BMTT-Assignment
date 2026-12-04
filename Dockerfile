FROM python:3.12-slim-bookworm AS app
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY source/requirements.txt source/requirements.txt
RUN python -m pip install --no-cache-dir -r source/requirements.txt
COPY source source
COPY database database
RUN useradd --create-home --uid 10001 urs
USER urs

FROM app AS tests
USER root
COPY tests/requirements.txt tests/requirements.txt
RUN apt-get update \
 && apt-get install -y --no-install-recommends libatomic1 \
 && python -m pip install --no-cache-dir -r tests/requirements.txt \
 && PLAYWRIGHT_BROWSERS_PATH=/opt/urs-browser python -m playwright install --with-deps chromium \
 && chmod -R a+rX /opt/urs-browser \
 && rm -rf /var/lib/apt/lists/*
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/urs-browser
COPY tests tests
COPY pytest.ini .
COPY scripts/smoke_demo.py scripts/smoke_demo.py
USER urs
