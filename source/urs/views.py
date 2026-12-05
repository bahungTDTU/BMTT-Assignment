from datetime import UTC, datetime, time, timedelta
from urllib.parse import urlencode

from django import forms as django_forms
from django.contrib.auth import authenticate, logout, update_session_auth_hash
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Count, F, Prefetch, Q
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from . import audit_indicators, forms, identity, login_throttle, policy, session_lifecycle
from .http import Denial, account_state, audit, error, protected, scoped
from .identity_views import complete_sign_in, require_recent
from .models import (
    AcademicTerm, Audit, ChallengeKind, Enrollment, EnrollmentPreview, EnrollmentStatus, Event, Grade, GradeRevision,
    Membership, Result, RevisionSource, Role, Student, TotpFactor, TrackedSession, User,
)
from .policy import Action
from .workspaces import metrics_for


@never_cache
@require_http_methods(["GET", "POST"])
def sign_in(request):
    if request.user.is_authenticated and account_state(request):
        return redirect("dashboard")
    form = forms.LoginForm(request.POST if request.method == "POST" else None)
    failed = request.method == "POST"
    if failed:
        username = form.cleaned_data.get("username", "").lower() if form.is_valid() else ""
        retry_after = login_throttle.retry_after(request, username)
        if retry_after is not None:
            audit(request, Event.LOGIN_FAILURE, "session", result=Result.FAILURE,
                  reason="RATE_LIMITED")
            response = render(request, "login.html", {"form": forms.LoginForm(), "rate_limited": True},
                              status=429)
            response.headers["Retry-After"] = str(retry_after)
            return response
        user = None
        if form.is_valid():
            user = authenticate(request, username=username,
                                password=form.cleaned_data["password"])
        if user is not None:
            with transaction.atomic():
                current = User.objects.select_for_update().get(pk=user.pk)
                if (current.is_active and current.password == user.password
                        and current.auth_epoch == user.auth_epoch):
                    if TotpFactor.objects.filter(user=current).exists():
                        request.session.flush()
                        identity.start_challenge(request.session, current, ChallengeKind.LOGIN)
                        request.session.save()
                        return redirect("factor_login")
                    return complete_sign_in(request, current, backend=user.backend)
        audit(request, Event.LOGIN_FAILURE, "session", result=Result.FAILURE,
              reason="INVALID_CREDENTIALS")
        form = forms.LoginForm()
    return render(request, "login.html", {"form": form, "failed": failed},
                  status=400 if failed else 200)


@never_cache
@require_POST
def sign_out(request):
    with transaction.atomic():
        account_ids = (request.user.pk,) if request.user.is_authenticated else ()
        if account_state(request, account_ids):
            audit(request, Event.LOGOUT, "session", request.user.pk)
            TrackedSession.objects.filter(pk=request.session[session_lifecycle.INVENTORY], user=request.user).delete()
            logout(request)
    return redirect("login")


@protected(methods=("GET", "POST"), target="user")
def change_password(request):
    enrolled = TotpFactor.objects.filter(user=request.user).exists()
    if enrolled and (response := require_recent(request)):
        return response
    form = forms.ChangePasswordForm(request.user, request.POST if request.method == "POST" else None)
    if form.is_valid():
        user = form.save(commit=False)
        user.save(update_fields=["password"])
        update_session_auth_hash(request, user)
        session_lifecycle.revoke_user_sessions(user, keep=request.session[session_lifecycle.INVENTORY])
        session_lifecycle.discard_pending(user)
        request.session.pop(session_lifecycle.VERIFIED, None)
        if not enrolled:
            session_lifecycle.mark_verified(request.session, request.active_role)
        request.session.save()
        audit(request, Event.PASSWORD_CHANGED, "user", user.pk)
        return redirect("dashboard")
    return edit_page(request, "Change password", form, "Save password")


@protected(methods=("GET", "POST"), target="user")
def account_sessions(request):
    form = forms.ConfirmForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        if response := require_recent(request):
            return response
        user = request.user
        user.auth_epoch += 1
        user.save(update_fields=["auth_epoch"])
        update_session_auth_hash(request, user)
        session_lifecycle.revoke_user_sessions(user, keep=request.session[session_lifecycle.INVENTORY])
        request.session.pop(session_lifecycle.VERIFIED, None)
        request.session.save()
        audit(request, Event.SESSIONS_REVOKED, "user", user.pk)
        return redirect("account_sessions")
    current = request.session[session_lifecycle.INVENTORY]
    entries = TrackedSession.objects.filter(user=request.user, expires_at__gt=session_lifecycle.now_seconds())
    entries = entries.exclude(pk=current).order_by("-active_at", "id")
    page = Paginator(entries, 20).get_page(request.GET.get("page"))
    sessions = [{"id": row.pk, "created": datetime.fromtimestamp(row.started_at, UTC),
                 "active": datetime.fromtimestamp(row.active_at, UTC),
                 "expires": datetime.fromtimestamp(row.expires_at, UTC)} for row in page]
    return render(request, "sessions.html", {"form": form, "page": page, "sessions": sessions,
                                             **session_lifecycle.summary(request.session)},
                  status=400 if request.method == "POST" else 200)


@protected(methods=("POST",), target="user")
def revoke_session(request, session_id):
    if response := require_recent(request):
        return response
    if not forms.ConfirmForm(request.POST).is_valid():
        raise Denial("INVALID_CONFIRMATION", 400)
    entries = TrackedSession.objects.filter(user=request.user, pk=session_id,
                                           expires_at__gt=session_lifecycle.now_seconds())
    deleted, _ = entries.exclude(pk=request.session[session_lifecycle.INVENTORY]).delete()
    if not deleted:
        raise Denial("OUT_OF_SCOPE_OR_MISSING", 404)
    audit(request, Event.SESSION_REVOKED, "user", request.user.pk)
    return redirect("account_sessions")


@protected(methods=("GET", "POST"))
def select_role(request):
    form = forms.RoleSelectForm(
        request.role_choices,
        request.POST if request.method == "POST" else None,
        initial={"role": request.active_role},
    )
    if form.is_valid():
        request.active_role = form.cleaned_data["role"]
        request.session.cycle_key()
        request.session["active_role"] = request.active_role
        request.session.pop(session_lifecycle.VERIFIED, None)
        request.session.save()
        audit(request, Event.ROLE_SWITCHED, "session", request.user.pk)
        return redirect("dashboard")
    return edit_page(request, "Choose an active role", form, "Continue",
                     detail="Choose one role for this session." if request.role_choices
                     else "Ask your administrator to assign a role to this account.",
                     show_form=bool(request.role_choices))


@protected()
def dashboard(request):
    if not request.active_role:
        return redirect("select_role")
    return render(request, "dashboard.html", {
        "metrics": metrics_for(request.user, request.active_role),
        "summary_period": "Last 24 hours" if request.active_role == Role.AUDITOR else "",
    })


def edit_page(request, title, form, submit, *, detail="", show_form=True):
    return render(request, "form.html", {
        "title": title, "form": form, "submit": submit, "detail": detail, "show_form": show_form,
    }, status=400 if request.method == "POST" else 200)


def table(request, title, headers, records, row, *, action=None, secondary=None, summary=None, filters=None, status=200,
          page_params=None):
    page = Paginator(records, 20).get_page(request.GET.get("page"))
    rows = [row(obj) for obj in page.object_list]
    query = request.GET.copy()
    query.pop("page", None)
    filter_query = bool(query)
    for key, value in (page_params or {}).items():
        query[key] = value
    return render(request, "table.html", {
        "title": title, "headers": headers, "rows": rows, "has_actions": any(actions for _, actions in rows),
        "page": page, "action": action, "secondary": secondary, "summary": summary,
        "filters": filters, "query": query.urlencode(),
        "filter_query": filter_query,
    }, status=status)


def search(request, records, *fields, form=None):
    if form is None:
        form = forms.SearchForm(request.GET)
    if not form.is_valid():
        return records.none(), form, 400
    term = form.cleaned_data["q"]
    if term:
        query = Q()
        for field in fields:
            query |= Q(**{f"{field}__icontains": term})
        records = records.filter(query)
    return records, form, 200


def filter_academic(request, records, term_field, *search_fields):
    terms = AcademicTerm.objects.filter(pk__in=records.order_by().values(term_field))
    form = forms.AcademicFilter(request.GET, terms=terms)
    records, form, status = search(request, records, *search_fields, form=form)
    if status == 200 and (term := form.cleaned_data["term"]):
        records = records.filter(**{term_field: term.pk})
    return records, form, status


def link(label, name, pk=None):
    return label, reverse(name, args=[pk] if pk is not None else [])


@protected(Action.PROFILE, target="student", denied=Event.RECORD_ACCESS_DENIED)
def my_profile(request):
    if request.active_role != Role.STUDENT:
        raise Denial("ROLE_NOT_ALLOWED")
    student = policy.students(request.user, request.active_role).first()
    return render(request, "student.html", {"student": student})


@protected(Action.CONTACT, methods=("GET", "POST"), target="student",
           denied=Event.RECORD_ACCESS_DENIED)
def contact(request, pk):
    students = policy.students(request.user, request.active_role)
    if request.method == "POST":
        students = students.select_for_update()
    student = scoped(students, pk)
    form = forms.ContactForm(request.POST if request.method == "POST" else None, instance=student)
    if form.is_valid():
        form.save(commit=False).save(update_fields=forms.ContactForm.Meta.fields)
        audit(request, Event.STUDENT_RECORD_CHANGED, "student", pk, reason="CONTACT_UPDATED")
        return redirect("my_profile")
    return edit_page(request, "Update contact information", form, "Save contact information")


def enrollment_rows(queryset):
    return queryset.select_related("course__term", "student", "grade").order_by("course__code",
                                                                                "student__code")


def score(enrollment):
    return enrollment.grade.score if hasattr(enrollment, "grade") else "Pending"


def offering_term(course):
    return course.term.label if course.term_id else "—"


@protected(Action.GRADE_READ, target="student", denied=Event.RECORD_ACCESS_DENIED)
def my_enrollments(request, pk=None):
    role = request.active_role
    if role != Role.STUDENT:
        raise Denial("ROLE_NOT_ALLOWED")
    records = policy.enrollments(request.user, role)
    if pk is not None:
        records = records.filter(student=scoped(policy.students(request.user, role), pk))
    return table(request, "My enrollments and grades", ["Course", "Title", "Term", "Status", "Grade / 10"],
                 enrollment_rows(records),
                 lambda item: ([item.course.code, item.course.title, offering_term(item.course), item.get_status_display(),
                                score(item)], []))


def transcript_records(request, student):
    rows = enrollment_rows(policy.enrollments(request.user, request.active_role).filter(student=student))
    rows = rows.order_by(F("course__term__starts_on").desc(nulls_last=True), "course__term__code", "course__code", "pk")
    return filter_academic(request, rows, "course__term_id", "course__code", "course__title")


def transcript_page(request, student):
    rows, filters, status = transcript_records(request, student)
    page = Paginator(rows, 50).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    download = ""
    if status == 200 and request.active_role == Role.STUDENT:
        download = f"{reverse('transcript_export')}?{query.urlencode()}"
    return render(request, "transcript.html", {"student": student, "page": page, "filters": filters,
                                               "query": query.urlencode(), "download": download}, status=status)


@protected(Action.GRADE_READ, target="student", denied=Event.RECORD_ACCESS_DENIED)
def my_transcript(request):
    if request.active_role != Role.STUDENT:
        raise Denial("ROLE_NOT_ALLOWED")
    student = policy.students(request.user, request.active_role).first()
    if student is None:
        raise Denial("OUT_OF_SCOPE_OR_MISSING", 404)
    return transcript_page(request, student)


@protected(Action.GRADE_READ, target="student", denied=Event.RECORD_ACCESS_DENIED)
def registrar_transcript(request, pk):
    if request.active_role != Role.REGISTRAR:
        raise Denial("ROLE_NOT_ALLOWED")
    return transcript_page(request, scoped(policy.students(request.user, request.active_role), pk))


@protected(Action.ROSTER, target="course", denied=Event.RECORD_ACCESS_DENIED)
def assigned_courses(request):
    records = policy.courses(request.user).select_related("term").order_by(
        F("term__starts_on").desc(nulls_last=True), "term__code", "code", "pk",
    )
    records, filters, status = filter_academic(request, records, "term_id", "code", "title")
    return table(request, "Assigned courses", ["Code", "Course", "Term", "Term phase"], records,
                 lambda item: ([item.code, item.title, offering_term(item),
                                item.term.get_phase_display() if item.term else "—"],
                               [link("Open roster", "roster", item.pk)]), filters=filters, status=status)


@protected(Action.ROSTER, target="course", denied=Event.RECORD_ACCESS_DENIED)
def roster(request, pk):
    course = scoped(policy.courses(request.user), pk)
    records = enrollment_rows(policy.enrollments(request.user, request.active_role).filter(course=course))
    counts = records.aggregate(active=Count("pk", filter=Q(status=EnrollmentStatus.ACTIVE)),
                               pending=Count("pk", filter=Q(status=EnrollmentStatus.ACTIVE, grade__isnull=True)),
                               withdrawn=Count("pk", filter=Q(status=EnrollmentStatus.WITHDRAWN)))
    records, filters, status = search(request, records, "student__code", "student__full_name")

    def row(item):
        actions = []
        if item.status == EnrollmentStatus.ACTIVE:
            actions = [link("Edit grade", "edit_grade", item.grade.pk)] if hasattr(item, "grade") else [
                link("Record grade", "new_grade", item.pk)]
        if hasattr(item, "grade"):
            actions.append(link("Grade history", "grade_history", item.grade.pk))
        return [item.student.code, item.student.full_name, item.get_status_display(), score(item)], actions

    export_link = None
    if status == 200:
        url = reverse("roster_export", args=[pk])
        export_link = ("Download roster CSV", f"{url}?{urlencode({'q': filters.cleaned_data['q']})}")
    return table(request, str(course), ["Student ID", "Name", "Status", "Grade / 10"], records, row,
                 secondary=export_link, filters=filters, status=status,
                 summary=(("Active enrollments", counts["active"]), ("Grades to record", counts["pending"]),
                          ("Withdrawn enrollments", counts["withdrawn"])))


def grade_page(request, *, enrollment_id=None, grade_id=None):
    role = request.active_role
    if grade_id is not None:
        enrollment_id = scoped(policy.grades(request.user, role), grade_id).enrollment_id
    records = policy.enrollments(request.user, role).filter(status=EnrollmentStatus.ACTIVE)
    if request.method == "POST":
        records = records.select_for_update()
    enrollment = scoped(records, enrollment_id)
    grade = Grade.objects.filter(enrollment=enrollment).first()
    if grade_id is None and grade is not None:
        if request.method == "POST":
            audit(request, Event.GRADE_MODIFICATION_DENIED, "enrollment", enrollment.pk,
                  result=Result.DENIED, reason="GRADE_ALREADY_EXISTS")
        return error(request, 409)
    data = request.POST if request.method == "POST" else None
    form = (forms.GradeEditForm(data, initial={"score": grade.score, "revision": grade.revision})
            if grade is not None else forms.GradeForm(data))
    if form.is_valid():
        if grade is not None and form.cleaned_data["revision"] != grade.revision:
            raise Denial("STALE_GRADE_REVISION", 409)
        creating = grade is None
        if creating:
            grade = Grade(enrollment=enrollment)
        grade.score = form.cleaned_data["score"]
        grade.updated_by = request.user
        if creating:
            grade.save(force_insert=True)
        else:
            grade.revision += 1
            grade.save(update_fields=["score", "updated_by", "updated_at", "revision"])
        GradeRevision.objects.create(
            grade=grade, revision=grade.revision, score=grade.score, recorded_by=request.user,
            recorded_at=grade.updated_at, source=RevisionSource.CREATED if creating else RevisionSource.EDITED,
        )
        audit(request, Event.GRADE_CREATED if creating else Event.GRADE_UPDATED, "grade", grade.pk)
        return redirect("roster", pk=enrollment.course_id)
    if request.method == "POST":
        target, target_id = ("grade", grade_id) if grade_id else ("enrollment", enrollment.pk)
        audit(request, Event.GRADE_MODIFICATION_DENIED, target, target_id,
              result=Result.DENIED, reason="INVALID_SCORE_REQUEST")
    return edit_page(request, "Edit grade" if grade else "Record grade", form, "Save grade",
                     detail=f"{enrollment.student} · {enrollment.course}")


@protected(Action.GRADE_WRITE, methods=("GET", "POST"), target="grade",
           denied=Event.GRADE_MODIFICATION_DENIED)
def edit_grade(request, pk):
    return grade_page(request, grade_id=pk)


@protected(Action.GRADE_WRITE, methods=("GET", "POST"), target="enrollment",
           denied=Event.GRADE_MODIFICATION_DENIED)
def new_grade(request, pk):
    return grade_page(request, enrollment_id=pk)


@protected(Action.GRADE_READ, target="grade", denied=Event.RECORD_ACCESS_DENIED)
def grade_history(request, pk):
    allowed = policy.grades(request.user, request.active_role).select_related("enrollment__course")
    grade = scoped(allowed, pk)
    return table(request, f"Grade history · {grade.enrollment.course.code}",
                 ["Revision", "Grade / 10", "Recorded (UTC)", "Source"], grade.history.all(),
                 lambda item: ([item.revision, item.score, item.recorded_at.strftime("%Y-%m-%d %H:%M:%S"),
                                item.get_source_display()], []))


@protected(Action.STUDENT_EDIT, target="student")
def students(request):
    records, filters, status = search(request, policy.students(request.user, request.active_role),
                                      "code", "full_name", "program")
    return table(request, "Student records", ["Student ID", "Name", "Program"],
                 records,
                 lambda item: ([item.code, item.full_name, item.program],
                               [link("Transcript", "registrar_transcript", item.pk),
                                link("Edit record", "edit_student", item.pk)]),
                 action=link("Create student record", "create_student"), filters=filters, status=status)


@protected(Action.STUDENT_CREATE, methods=("GET", "POST"), target="student")
def create_student(request):
    form = forms.StudentCreateForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        user = form.cleaned_data["user"]
        locked = User.objects.select_for_update().get(pk=user.pk)
        if not locked.is_active or Role.STUDENT not in policy.role_ids(locked):
            raise Denial("STUDENT_LINK_INELIGIBLE")
        try:
            with transaction.atomic():
                student = form.save()
        except IntegrityError:
            return error(request, 409)
        audit(request, Event.STUDENT_RECORD_CHANGED, "student", student.pk, reason="CREATED")
        return redirect("students")
    return edit_page(request, "Create student record", form, "Create record")


@protected(Action.STUDENT_EDIT, methods=("GET", "POST"), target="student",
           denied=Event.RECORD_ACCESS_DENIED)
def edit_student(request, pk):
    records = policy.students(request.user, request.active_role)
    if request.method == "POST":
        records = records.select_for_update()
    student = scoped(records, pk)
    form = forms.StudentForm(request.POST if request.method == "POST" else None, instance=student)
    if form.is_valid():
        try:
            with transaction.atomic():
                form.save(commit=False).save(update_fields=forms.StudentForm.Meta.fields)
        except IntegrityError:
            return error(request, 409)
        audit(request, Event.STUDENT_RECORD_CHANGED, "student", pk, reason="UPDATED")
        return redirect("students")
    return edit_page(request, "Edit student record", form, "Save record")


@protected(Action.ENROLLMENT_MANAGE, target="enrollment")
def enrollment_list(request):
    records = enrollment_rows(policy.enrollments(request.user, request.active_role))
    records, filters, status = search(request, records, "student__code", "student__full_name",
                                      "course__code", "course__title", "course__term__code")
    return table(request, "Enrollments", ["Student", "Course", "Term", "Status"], records,
                 lambda item: ([item.student, item.course, offering_term(item.course), item.get_status_display()],
                               [link("Change status", "edit_enrollment", item.pk)]),
                 action=link("Create enrollment", "create_enrollment"),
                 secondary=link("Import enrollment CSV", "enrollment_upload"), filters=filters, status=status)


@protected(Action.ENROLLMENT_MANAGE, methods=("GET", "POST"), target="enrollment")
def create_enrollment(request):
    form = forms.EnrollmentCreateForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        try:
            with transaction.atomic():
                record = form.save()
        except IntegrityError:
            form.add_error(None, "This student already has an enrollment for this course.")
        else:
            audit(request, Event.ENROLLMENT_CHANGED, "enrollment", record.pk, reason="CREATED")
            return redirect("enrollments")
    return edit_page(request, "Create enrollment", form, "Create enrollment")


@protected(Action.ENROLLMENT_MANAGE, methods=("GET", "POST"), target="enrollment")
def edit_enrollment(request, pk):
    records = policy.enrollments(request.user, request.active_role)
    if request.method == "POST":
        records = records.select_for_update()
    enrollment = scoped(records, pk)
    form = forms.EnrollmentStatusForm(request.POST if request.method == "POST" else None,
                                      initial={"status": enrollment.status})
    if form.is_valid():
        status = form.cleaned_data["status"]
        if enrollment.status != status:
            enrollment.status = status
            if status == EnrollmentStatus.WITHDRAWN:
                enrollment.withdrawn_at = timezone.now()
                enrollment.withdrawal_reason = form.cleaned_data["reason"]
            enrollment.save(update_fields=["status", "withdrawn_at", "withdrawal_reason"])
            audit(request, Event.ENROLLMENT_CHANGED, "enrollment", pk, reason=status)
        return redirect("enrollments")
    return edit_page(request, "Change enrollment status", form, "Save status",
                     detail=f"{enrollment.student} · {enrollment.course}")


@protected(Action.GRADE_READ, target="grade", denied=Event.RECORD_ACCESS_DENIED)
def registrar_grades(request):
    if request.active_role != Role.REGISTRAR:
        raise Denial("ROLE_NOT_ALLOWED")
    records = policy.grades(request.user, request.active_role).select_related(
        "enrollment__student", "enrollment__course__term").order_by("enrollment__course__code",
                                                             "enrollment__student__code")
    records, filters, status = search(request, records, "enrollment__student__code",
                                      "enrollment__student__full_name", "enrollment__course__code")
    return table(request, "Grade register", ["Student", "Course", "Term", "Grade / 10"], records,
                 lambda grade: ([grade.enrollment.student, grade.enrollment.course,
                                 offering_term(grade.enrollment.course), grade.score], []),
                 filters=filters, status=status)


@protected(Action.AUDIT, target="audit")
def audit_log(request):
    filters = forms.AuditFilter(request.GET)
    records = Audit.objects.all()
    valid = filters.is_valid()
    ceiling = None
    if valid:
        try:
            ceiling = django_forms.IntegerField(required=False, min_value=0, max_value=2**63 - 1).clean(
                request.GET.get("through"))
        except ValidationError:
            filters.add_error(None, "The page reference is invalid. Clear filters and try again.")
            valid = False
    if valid:
        if ceiling is None:
            ceiling = records.order_by("-pk").values_list("pk", flat=True).first() or 0
        records = records.filter(pk__lte=ceiling)
        filters_by_field = {"event": "event", "result": "result",
                            "actor": "actor_id", "request_id": "correlation_id"}
        for filter_name, field in filters_by_field.items():
            value = filters.cleaned_data[filter_name]
            if value:
                records = records.filter(**{field: value})
        start, end = filters.cleaned_data["from_date"], filters.cleaned_data["to_date"]
        if start:
            records = records.filter(occurred_at__gte=datetime.combine(start, time.min, UTC))
        if end:
            records = records.filter(occurred_at__lte=datetime.combine(end, time.max, UTC))
        if filters.cleaned_data["window"] == "24h":
            now = timezone.now()
            records = records.filter(occurred_at__gte=now - timedelta(hours=24), occurred_at__lte=now)
        if signal := filters.cleaned_data["signal"]:
            records = records.filter(audit_indicators.INDICATORS[signal].predicate)
    else:
        records = records.none()
    return table(request, "Audit history",
                 ["Time (UTC)", "Actor ID", "Role", "Event", "Target", "Result", "Reason"], records,
                 lambda item: ([item.occurred_at.strftime("%Y-%m-%d %H:%M:%S"), item.actor_id or "—",
                                item.get_role_display() or "—",
                                format_html('<a href="{}">{}</a>', reverse("audit_detail", args=[item.pk]),
                                            item.get_event_display()),
                                audit_target(item),
                                item.get_result_display(), item.reason or "—"], []),
                 filters=filters, status=200 if valid else 400,
                 page_params={"through": ceiling} if ceiling is not None else None)


def audit_target(item):
    return f"{item.target} #{item.target_id}" if item.target_id else item.target


@protected(Action.AUDIT, target="audit")
def audit_indicators_page(request):
    recent, trend, peak = audit_indicators.activity(timezone.now())
    history = reverse("audit_log")
    indicators = [{"label": indicator.label, "count": recent[key], "threshold": indicator.threshold,
                   "signal": indicator.threshold is not None and recent[key] >= indicator.threshold,
                   "url": f"{history}?{urlencode({'window': '24h', 'signal': key})}"}
                  for key, indicator in audit_indicators.INDICATORS.items()]
    return render(request, "audit_indicators.html", {"indicators": indicators, "trend": trend, "peak": peak})


@protected(Action.AUDIT, target="audit")
def audit_detail(request, pk):
    item = scoped(Audit.objects.all(), pk)
    if item.event in {Event.LOGIN_SUCCESS, Event.LOGIN_FAILURE, Event.LOGOUT,
                      Event.PASSWORD_CHANGED, Event.SESSIONS_REVOKED, Event.SESSION_REVOKED,
                      Event.ACCOUNT_RECOVERED, Event.MFA_CHANGED, Event.MFA_RECOVERED, Event.STEP_UP}:
        category = "Authentication and sessions"
    elif item.event in {Event.USER_CREATED, Event.USER_DISABLED, Event.USER_ENABLED,
                        Event.ROLE_ASSIGNED, Event.ROLE_REMOVED, Event.ROLE_SWITCHED}:
        category = "Account and role administration"
    elif item.event in {Event.GRADE_CREATED, Event.GRADE_UPDATED, Event.STUDENT_RECORD_CHANGED,
                        Event.ENROLLMENT_CHANGED}:
        category = "Academic operations"
    elif item.event == Event.CATALOG_PROVISIONED:
        category = "Trusted provisioning"
    else:
        category = "Access controls"
    timeline = []
    if item.correlation_id:
        timeline = Audit.objects.filter(correlation_id=item.correlation_id).order_by("occurred_at", "pk")[:20]
    return render(request, "audit_detail.html", {
        "item": item, "target": audit_target(item), "category": category,
        "severity": "Information" if item.result == Result.SUCCESS else "Warning",
        "timeline": timeline,
    })


@protected(Action.POLICY, target="policy")
def policy_view(request):
    definitions = [(role.label, sorted(policy.PERMISSIONS[role])) for role in Role]
    members = Membership.objects.select_related("user", "role").order_by("user__username", "role_id")
    page = Paginator(members, 20).get_page(request.GET.get("page"))
    return render(request, "policy.html", {"definitions": definitions, "page": page})


@protected(Action.ACCOUNT_READ, target="user")
def accounts(request):
    memberships = Membership.objects.only("user_id", "role_id").order_by("role_id")
    records = User.objects.only("id", "username", "is_active").order_by("username").prefetch_related(
        Prefetch("memberships", queryset=memberships))
    records, filters, status = search(request, records, "username")

    def row(user):
        actions = []
        if user.pk != request.user.pk:
            actions.append(link("Manage roles", "manage_roles", user.pk))
            if user.is_active:
                actions.append(link("Disable", "disable_account", user.pk))
            else:
                actions.append(link("Re-enable", "enable_account", user.pk))
        labels = ", ".join(Role(item.role_id).label for item in user.memberships.all())
        return [user.username, "Enabled" if user.is_active else "Disabled", labels or "—"], actions

    return table(request, "Accounts and roles", ["Username", "Status", "Assigned roles"], records,
                 row, action=link("Create account", "create_account"), filters=filters, status=status)


@protected(Action.ACCOUNT_CREATE, methods=("GET", "POST"), target="user")
def create_account(request):
    form = forms.AccountForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        try:
            with transaction.atomic():
                user = User.objects.create_user(**form.cleaned_data)
        except IntegrityError:
            return error(request, 409)
        audit(request, Event.USER_CREATED, "user", user.pk)
        return redirect("accounts")
    return edit_page(request, "Create account", form, "Create account")


def other_account(request, pk):
    if pk == request.user.pk:
        raise Denial("SELF_MANAGEMENT_PROHIBITED")
    return scoped(User.objects.only("id", "username", "is_active", "auth_epoch"), pk)


@protected(Action.ACCOUNT_DISABLE, methods=("GET", "POST"), target="user")
def disable_account(request, pk):
    return set_account_status(request, pk, enable=False)


@protected(Action.ACCOUNT_ENABLE, methods=("GET", "POST"), target="user")
def enable_account(request, pk):
    return set_account_status(request, pk, enable=True)


def set_account_status(request, pk, *, enable):
    user = other_account(request, pk)
    form = forms.ConfirmForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        if user.is_active != enable:
            user.is_active = enable
            if not enable:
                user.auth_epoch += 1
                session_lifecycle.revoke_user_sessions(user)
                session_lifecycle.discard_pending(user)
            user.save(update_fields=["is_active", "auth_epoch"])
            audit(request, Event.USER_ENABLED if enable else Event.USER_DISABLED, "user", user.pk)
        return redirect("accounts")
    label = "Re-enable account" if enable else "Disable account"
    return edit_page(request, label, form, label, detail=user.username)


@protected(Action.ROLE_MANAGE, methods=("GET", "POST"), target="user")
def manage_roles(request, pk):
    user = other_account(request, pk)
    form = forms.MembershipForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        role = form.cleaned_data["role"]
        if form.cleaned_data["operation"] == "add":
            _, changed = Membership.objects.get_or_create(user=user, role_id=role,
                                                           defaults={"assigned_by": request.user})
            event = Event.ROLE_ASSIGNED
        else:
            changed, _ = Membership.objects.filter(user=user, role_id=role).delete()
            event = Event.ROLE_REMOVED
        if changed:
            if event == Event.ROLE_REMOVED and role == Role.REGISTRAR:
                EnrollmentPreview.objects.filter(user=user).delete()
            audit(request, event, "user", user.pk, reason=role)
        return redirect("accounts")
    current = ", ".join(Role(value).label for value in policy.role_ids(user)) or "No assigned roles"
    return edit_page(request, "Manage account roles", form, "Save role change",
                     detail=f"{user.username} · {current}")
