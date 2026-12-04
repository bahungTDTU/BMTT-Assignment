import json

from django.db import OperationalError
from django.urls import reverse

from urs import health


def test_E_OPS_04_liveness_survives_a_database_failure(client, monkeypatch):
    def unavailable():
        raise OperationalError("synthetic sensitive connection diagnostic")

    monkeypatch.setattr(health.transaction, "atomic", unavailable)
    assert client.get(reverse("health_live")).json() == {"status": "ok"}
    response = client.get(reverse("health_ready"))
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}
    assert "no-store" in response["Cache-Control"]


def test_E_OPS_04_readiness_checks_migrated_database(sample, client):
    response = client.get(reverse("health_ready"))
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_E_AUD_04_operational_log_uses_route_name_and_generated_request_id(client, db, settings, caplog):
    settings.URS_OPERATIONAL_LOGGING = True
    marker = "synthetic-private-request-content"
    with caplog.at_level("INFO", logger="urs.operations"):
        response = client.get(reverse("login"), {"next": marker},
                              HTTP_X_REQUEST_ID=marker, HTTP_COOKIE=f"sessionid={marker}")
    entry = json.loads(caplog.records[-1].message)
    assert entry["route"] == "login"
    assert entry["request_id"] == response["X-Request-ID"]
    assert entry["status"] == 200 and entry["duration_ms"] >= 0
    assert marker not in caplog.text
