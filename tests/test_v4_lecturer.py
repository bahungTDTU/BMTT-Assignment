import pytest
from django.urls import reverse

from conftest import post
from urs.models import Audit, Event, Result


@pytest.mark.django_db
def test_V4_LE_01_assigned_offering_shows_only_its_active_roster(sample, sign):
    response = sign(sample.l1).get(reverse("courses"))
    assert response.status_code == 200
    [(cells, actions)] = response.context["rows"]
    assert cells[0] == "IS101" and cells[-1] == 2
    assert actions == [("Open roster", reverse("roster", args=[sample.c1.pk]))]
    assert b"Databases" not in response.content


@pytest.mark.django_db
def test_V4_LE_03_stale_editor_offers_safe_recovery(sample, sign):
    client = sign(sample.l1)
    path = reverse("edit_grade", args=[sample.g1.pk])
    initial = client.get(path)
    assert initial.context["facts"][-1] == ("Current revision", 1)
    assert post(client, path, {"score": "8.50", "revision": "1"}).status_code == 302
    stale = post(client, path, {"score": "9.00", "revision": "1"})
    assert stale.status_code == 409
    assert stale.context["recovery_url"] == path
    assert b"Open current grade" in stale.content
    sample.g1.refresh_from_db()
    assert str(sample.g1.score) == "8.50" and sample.g1.revision == 2
    assert Audit.objects.filter(event=Event.GRADE_MODIFICATION_DENIED, result=Result.DENIED,
                                reason="STALE_GRADE_REVISION", target_id=sample.g1.pk).exists()
    assert sign(sample.l2).get(path).status_code == 404
