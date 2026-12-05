import pytest
from django.urls import reverse

from conftest import post


@pytest.mark.django_db
def test_V4_UX_13_grade_return_preserves_only_allowed_roster_context(sample, sign):
    client = sign(sample.l1)
    roster = reverse("roster", args=[sample.c1.pk])
    listing = client.get(roster, {"q": sample.p1.code, "next": "irrelevant"})
    [(cells, links)] = listing.context["rows"]
    assert cells[0] == sample.p1.code
    grade = next(url for label, url in links if label == "Edit grade")
    assert grade.endswith(f"?q={sample.p1.code}") and "next" not in grade
    assert client.get(grade).context["cancel_url"] == f"{roster}?q={sample.p1.code}"
    refreshed = post(client, f"{grade}&next=https://example.invalid/",
                     {"score": "8.75", "revision": "1"})
    assert refreshed.url == f"{roster}?q={sample.p1.code}"


@pytest.mark.django_db
def test_V4_UX_13_audit_and_export_do_not_repeat_unknown_query_keys(sample, sign):
    student = sign(sample.s1)
    transcript = student.get(reverse("my_transcript"), {"q": "IS101", "private": "not-a-filter"})
    assert transcript.context["download"].endswith("?q=IS101")
    auditor = sign(sample.auditor)
    log = auditor.get(reverse("audit_log"), {"window": "24h", "private": "not-a-filter"})
    assert "window=24h" in log.context["query"] and "private" not in log.context["query"]
