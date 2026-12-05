import pytest
from django.urls import reverse

from conftest import post
from urs import session_lifecycle
from urs.models import Audit, Event, Result, TrackedSession


@pytest.mark.django_db
def test_V4_AD_01_account_directory_filters_and_detail_preserve_scope(sample, sign):
    admin = sign(sample.admin)
    response = admin.get(reverse("accounts"), {"status": "disabled", "role": "STUDENT"})
    assert response.context["page"].paginator.count == 1
    assert sample.disabled.username.encode() in response.content
    assert sample.s1.username.encode() not in response.content
    detail = reverse("account_detail", args=[sample.disabled.pk])
    assert b"Disabled" in admin.get(detail).content
    assert b"private" not in admin.get(detail).content
    assert sign(sample.auditor).get(detail).status_code == 403
    own = admin.get(reverse("account_detail", args=[sample.admin.pk]))
    assert b"Manage roles" not in own.content


@pytest.mark.django_db
def test_V4_AU_01_indicators_are_read_only_and_checkpoint_scope_is_explicit(sample, sign):
    Audit.objects.create(event=Event.LOGIN_FAILURE, target="session", result=Result.FAILURE)
    auditor = sign(sample.auditor)
    dashboard = auditor.get(reverse("dashboard"))
    assert dict(dashboard.context["metrics"])["Failed sign-ins"] == 1
    assert b"window=24h&amp;event=LOGIN_FAILURE" in dashboard.content
    activity = auditor.get(reverse("audit_indicators"))
    assert b"Not verified in this view" in activity.content
    assert b"uncheckpointed" in activity.content
    assert sign(sample.admin).get(reverse("audit_indicators")).status_code == 403


@pytest.mark.django_db
def test_V4_ID_05_step_up_resumes_a_get_and_leaves_original_action_unsubmitted(sample, sign):
    current, other = sign(sample.s1), sign(sample.s1)
    other_id = other.session[session_lifecycle.INVENTORY]
    session = current.session
    session.pop(session_lifecycle.VERIFIED, None)
    session.save()
    assert post(current, reverse("account_sessions")).url == reverse("step_up")
    verified = post(current, reverse("step_up") + "?next=https://invalid.example/", {"password": sample.password})
    assert verified.url == reverse("account_sessions")
    assert TrackedSession.objects.filter(pk=other_id, user=sample.s1).exists()
    assert current.get(verified.url).status_code == 200
    assert post(current, reverse("account_sessions")).url == reverse("account_sessions")
    assert not TrackedSession.objects.filter(pk=other_id).exists()
