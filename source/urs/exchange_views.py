from datetime import timedelta

from django import forms as django_forms
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.utils import timezone

from . import exchange, forms, policy
from .http import Denial, audit, protected, scoped
from .identity_views import require_recent
from .models import Enrollment, EnrollmentPreview, Event, Result, Role
from .policy import Action
from .views import enrollment_rows, offering_term, score, search, transcript_records


class EnrollmentUploadForm(forms.AllowedFields, django_forms.Form):
    file = django_forms.FileField(label="Enrollment CSV", widget=django_forms.ClearableFileInput(
        attrs={"accept": ".csv,text/csv"},
    ))

    def clean(self):
        cleaned = super().clean()
        if set(self.files) != {"file"} or len(self.files.getlist("file")) != 1:
            raise django_forms.ValidationError("Upload one CSV file.")
        return cleaned


class PreviewDiscardForm(forms.AllowedFields, django_forms.Form):
    cancel = django_forms.ChoiceField(choices=(("discard", "Discard"),))


def audited_export(request, filename, headers, rows, target_id, purpose):
    try:
        response, count = exchange.export_csv(filename, headers, rows)
    except exchange.CsvProblem:
        raise Denial("EXPORT_LIMIT", 400) from None
    audit(request, Event.DATA_EXPORT, "export", target_id, reason=f"{purpose}_ROWS_{count}")
    return response


@protected(Action.GRADE_READ, target="export", denied=Event.DATA_EXPORT)
def transcript_export(request):
    if request.active_role != Role.STUDENT:
        raise Denial("ROLE_NOT_ALLOWED")
    student = policy.students(request.user, request.active_role).first()
    if student is None:
        raise Denial("OUT_OF_SCOPE_OR_MISSING", 404)
    records, _, status = transcript_records(request, student)
    if status != 200:
        raise Denial("INVALID_FILTER", 400)
    rows = ((item.course.code, item.course.title, offering_term(item.course),
             item.get_status_display(), score(item)) for item in records[:exchange.MAX_EXPORT_ROWS + 1])
    return audited_export(request, "student-transcript.csv", ("Offering code", "Offering", "Term", "Status", "Grade / 10"),
                          rows, student.pk, "TRANSCRIPT")


@protected(Action.ROSTER, target="export", denied=Event.DATA_EXPORT)
def roster_export(request, pk):
    course = scoped(policy.courses(request.user), pk)
    records = enrollment_rows(policy.enrollments(request.user, request.active_role).filter(course=course))
    records, _, status = search(request, records, "student__code", "student__full_name")
    if status != 200:
        raise Denial("INVALID_FILTER", 400)
    rows = ((item.student.code, item.student.full_name, item.get_status_display(), score(item))
            for item in records[:exchange.MAX_EXPORT_ROWS + 1])
    return audited_export(request, "assigned-roster.csv", ("Student ID", "Name", "Status", "Grade / 10"),
                          rows, course.pk, "ROSTER")


@protected(Action.ENROLLMENT_MANAGE, target="enrollment", denied=Event.DATA_IMPORT)
def import_template(request):
    response, _ = exchange.export_csv("enrollment-import.csv", exchange.IMPORT_HEADER, [])
    return response


@protected(Action.ENROLLMENT_MANAGE, methods=("GET", "POST"), target="enrollment", denied=Event.DATA_IMPORT)
def enrollment_upload(request):
    form = EnrollmentUploadForm(request.POST, request.FILES) if request.method == "POST" else EnrollmentUploadForm()
    if request.method == "GET":
        pending = EnrollmentPreview.objects.filter(user=request.user, expires_at__gt=timezone.now()).first()
        return render(request, "enrollment_upload.html", {"form": form, "pending": pending})
    if form.is_valid():
        try:
            codes = exchange.read_import(form.cleaned_data["file"])
            rows = exchange.resolve_enrollments(request.user, request.active_role, codes)
        except exchange.CsvProblem as error:
            form.add_error("file", str(error))
        else:
            EnrollmentPreview.objects.filter(user=request.user).delete()
            preview = EnrollmentPreview.objects.create(user=request.user, rows=rows,
                                                        expires_at=timezone.now() + timedelta(minutes=10))
            audit(request, Event.DATA_IMPORT, "enrollment", reason=f"PREVIEW_ROWS_{len(rows)}")
            return redirect("enrollment_preview", preview_id=preview.pk)
    audit(request, Event.DATA_IMPORT, "enrollment", result=Result.DENIED, reason="CSV_REJECTED")
    return render(request, "enrollment_upload.html", {"form": form}, status=400)


@protected(Action.ENROLLMENT_MANAGE, methods=("GET", "POST"), target="enrollment", denied=Event.DATA_IMPORT)
def enrollment_preview(request, preview_id):
    previews = EnrollmentPreview.objects.filter(user=request.user, pk=preview_id, expires_at__gt=timezone.now())
    if request.method == "GET":
        preview = previews.first()
        if preview is None:
            raise Denial("PREVIEW_UNAVAILABLE", 404)
        return render(request, "enrollment_preview.html", {"preview": preview})
    if "cancel" in request.POST:
        if not PreviewDiscardForm(request.POST).is_valid():
            raise Denial("INVALID_CONFIRMATION", 400)
        deleted, _ = previews.delete()
        if not deleted:
            raise Denial("PREVIEW_UNAVAILABLE", 404)
        audit(request, Event.DATA_IMPORT, "enrollment", reason="PREVIEW_DISCARDED")
        messages.success(request, "Enrollment preview discarded.")
        return redirect("enrollment_upload")
    if response := require_recent(request, return_to="enrollment_preview", return_kwargs={"preview_id": preview_id}):
        return response
    if not forms.ConfirmForm(request.POST).is_valid():
        raise Denial("INVALID_CONFIRMATION", 400)
    # The protected POST holds the user's lock, also used when replacing previews.
    preview = previews.first()
    if preview is None:
        raise Denial("PREVIEW_UNAVAILABLE", 404)
    codes = [(row[2], row[3]) for row in preview.rows]
    try:
        rows = exchange.resolve_enrollments(request.user, request.active_role, codes, lock=True)
        if rows != preview.rows:
            raise exchange.CsvProblem("The preview references changed.")
        with transaction.atomic():
            records = Enrollment.objects.bulk_create([
                Enrollment(student_id=row[0], course_id=row[1]) for row in rows
            ])
            for record in records:
                audit(request, Event.ENROLLMENT_CHANGED, "enrollment", record.pk, reason="CREATED")
            audit(request, Event.DATA_IMPORT, "enrollment", reason=f"COMMITTED_ROWS_{len(rows)}")
            preview.delete()
    except (exchange.CsvProblem, IntegrityError):
        raise Denial("PREVIEW_STALE", 409) from None
    return render(request, "enrollment_import_done.html", {
        "count": len(rows), "request_reference": request.correlation_id,
    })
