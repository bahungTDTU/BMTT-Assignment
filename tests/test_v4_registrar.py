import pytest
from django.urls import reverse

from conftest import post
from test_v3_exchange import new_preview
from urs.models import Audit, Enrollment, EnrollmentPreview, Event, Membership, Role, User


@pytest.mark.django_db
def test_V4_RE_01_record_detail_is_registrar_only_and_grade_is_read_only(sample, sign):
    path = reverse("student_record", args=[sample.p1.pk])
    registrar = sign(sample.registrar)
    response = registrar.get(path)
    assert response.status_code == 200
    assert b"8.25" in response.content and b"Grades are read-only" in response.content
    assert reverse("edit_enrollment", args=[sample.e1.pk]).encode() in response.content
    assert reverse("edit_grade", args=[sample.g1.pk]).encode() not in response.content
    assert sample.p2.full_name.encode() not in response.content
    assert sign(sample.s1).get(path).status_code == 403
    assert sign(sample.admin).get(path).status_code == 403


@pytest.mark.django_db
def test_V4_RE_06_discard_preview_requires_current_owner_and_creates_no_enrollment(sample, sign):
    client = sign(sample.registrar)
    path = new_preview(client, sample)
    before = Enrollment.objects.count()
    user = User.objects.create(username="secondregistrar", password=sample.registrar.password)
    Membership.objects.create(user=user, role_id=Role.REGISTRAR)
    assert post(sign(user), path, {"cancel": "discard"}).status_code == 404
    assert EnrollmentPreview.objects.filter(user=sample.registrar).count() == 1
    assert client.post(path, {"cancel": "discard"}).status_code == 403
    assert post(client, path, {"cancel": "discard"}).status_code == 302
    assert Enrollment.objects.count() == before
    assert not EnrollmentPreview.objects.exists()
    assert post(client, path).status_code == 404
    assert Audit.objects.filter(event=Event.DATA_IMPORT, actor=sample.registrar,
                                reason="PREVIEW_DISCARDED").exists()
