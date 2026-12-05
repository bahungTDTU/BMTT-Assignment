from datetime import date

import pytest
from django.urls import reverse

from urs.models import AcademicTerm, CatalogCourse, Enrollment, Teaching, TermPhase


@pytest.fixture
def scheduled(sample):
    autumn = AcademicTerm.objects.create(code="F26", label="Autumn 2026", starts_on=date(2026, 9, 1),
                                        ends_on=date(2026, 12, 31), phase=TermPhase.CLOSED)
    spring = AcademicTerm.objects.create(code="S27", label="Spring 2027", starts_on=date(2027, 1, 1),
                                        ends_on=date(2027, 5, 31), phase=TermPhase.PLANNED)
    for course, term in ((sample.c1, autumn), (sample.c2, spring), (sample.c3, spring)):
        course.catalog = CatalogCourse.objects.create(code=course.code, title=course.title)
        course.term = term
        course.save(update_fields=["catalog", "term"])
    return autumn, spring


def test_E3_UX_01_lecturer_term_choices_include_only_assigned_offerings(sample, sign, scheduled):
    autumn, spring = scheduled
    lecturer = sign(sample.l1)
    url = reverse("courses")
    overview = lecturer.get(url)
    assert b"Autumn 2026" in overview.content and b"Closed" in overview.content
    assert b"Spring 2027" not in overview.content
    assert lecturer.get(url, {"term": spring.pk}).status_code == 400
    Teaching.objects.create(lecturer=sample.l1, course=sample.c3)
    spring_screen = lecturer.get(url, {"term": spring.pk})
    assert spring_screen.status_code == 200 and b"NW110" in spring_screen.content
    assert b"DB201" not in spring_screen.content and b"IS101" not in spring_screen.content
    assert lecturer.get(url, {"term": autumn.pk, "q": "absent"}).context["page"].paginator.count == 0


def test_E3_UX_02_transcript_grouping_and_csv_share_the_students_term_scope(sample, sign, scheduled):
    autumn, spring = scheduled
    Enrollment.objects.create(student=sample.p1, course=sample.c3)
    client = sign(sample.s1)
    unfiltered = client.get(reverse("my_transcript"))
    assert b'colspan="3">Autumn 2026' in unfiltered.content
    assert b'colspan="3">Spring 2027' in unfiltered.content
    spring_screen = client.get(reverse("my_transcript"), {"term": spring.pk})
    assert spring_screen.status_code == 200 and b"NW110" in spring_screen.content
    assert b"IS101" not in spring_screen.content
    payload = client.get(spring_screen.context["download"])
    assert payload.status_code == 200 and b"NW110" in payload.content
    assert b"IS101" not in payload.content and b"DB201" not in payload.content
    assert sign(sample.s2).get(reverse("transcript_export"), {"term": autumn.pk, "q": "NW110"}
                               ).content.count(b"NW110") == 0


def test_E3_UX_03_roster_totals_describe_the_offering_even_when_search_filters_rows(sample, sign):
    client = sign(sample.l1)
    response = client.get(reverse("roster", args=[sample.c1.pk]), {"q": sample.p1.code})
    assert response.context["page"].paginator.count == 1
    assert dict(response.context["summary"]) == {
        "Active enrollments": 2, "Grades to record": 1, "Withdrawn enrollments": 0,
    }
