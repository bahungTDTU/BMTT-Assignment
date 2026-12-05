import pytest
from django.urls import reverse
from conftest import post

from urs.models import Enrollment, EnrollmentStatus


@pytest.mark.django_db
def test_V4_ST_01_overview_links_match_scoped_enrollment_filters(sample, sign):
    Enrollment.objects.create(student=sample.p1, course=sample.c3, status=EnrollmentStatus.WITHDRAWN)
    client = sign(sample.s1)

    overview = client.get(reverse("dashboard"))
    assert dict(overview.context["metrics"]) == {"Active enrollments": 1, "Recorded grades": 1}
    assert b"?status=ACTIVE" in overview.content
    assert b"?grade=recorded" in overview.content
    assert b"Databases" not in overview.content

    url = reverse("my_enrollments")
    active = client.get(url, {"status": "ACTIVE"})
    assert active.context["page"].paginator.count == 1
    assert b"Information Security" in active.content and b"Networks" not in active.content
    recorded = client.get(url, {"grade": "recorded"})
    assert recorded.context["page"].paginator.count == 1
    pending = client.get(url, {"status": "WITHDRAWN", "grade": "pending"})
    assert pending.context["page"].paginator.count == 1 and b"Networks" in pending.content
    assert client.get(url, {"q": "Databases"}).context["page"].paginator.count == 0


@pytest.mark.django_db
def test_V4_ST_02_contact_error_summary_and_persisted_result(sample, sign):
    client = sign(sample.s1)
    path = reverse("contact", args=[sample.p1.pk])
    rejected = post(client, path, {"email": "invalid-email", "phone": "0123", "address": "Room 14"})
    assert rejected.status_code == 400
    assert b'data-error-summary' in rejected.content and b'href="#id_email"' in rejected.content
    assert b"Room 14" in rejected.content
    sample.p1.refresh_from_db()
    assert sample.p1.address != "Room 14"

    accepted = post(client, path, {"email": "example@example.invalid", "phone": "0123", "address": "Room 14"})
    assert accepted.status_code == 302
    saved = client.get(accepted["Location"])
    assert saved.status_code == 200 and b"Contact information saved." in saved.content
    assert b'data-field="address">Room 14' in saved.content
    refreshed = client.get(reverse("my_profile"))
    assert b'data-field="address">Room 14' in refreshed.content
    assert b"Contact information saved." not in refreshed.content
    assert client.get(reverse("contact", args=[sample.p2.pk])).status_code == 404
