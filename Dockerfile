FROM python:3.12-slim AS app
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
COPY tests tests
COPY pytest.ini .
RUN python -m pip install --no-cache-dir -r tests/requirements.txt \
 && PLAYWRIGHT_BROWSERS_PATH=/opt/urs-browser python -m playwright install --with-deps chromium \
 && chmod -R a+rX /opt/urs-browser
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/urs-browser
USER urs
