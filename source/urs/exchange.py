import csv
import io
import unicodedata

from django.conf import settings
from django.http import HttpResponse

from . import policy
from .models import Course, Enrollment


MAX_EXPORT_ROWS = 500
MAX_EXPORT_BYTES = 256 * 1024
MAX_IMPORT_ROWS = 50
IMPORT_HEADER = ("student_code", "offering_code")


class CsvProblem(ValueError):
    pass


def needs_text_prefix(value):
    if value.startswith(("\t", "\n", "\r")):
        return True
    for character in value:
        if not character.isspace() and not unicodedata.category(character).startswith("C"):
            return unicodedata.normalize("NFKC", character).startswith(("=", "+", "-", "@"))
    return False


def screen_cell(value):
    text = "" if value is None else str(value).replace("\x00", "\ufffd")
    return f"Text: {text}" if needs_text_prefix(text) else text


def export_csv(filename, headers, rows):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, quoting=csv.QUOTE_ALL)
    writer.writerow(headers)
    count = 0
    for count, row in enumerate(rows, 1):
        if count > MAX_EXPORT_ROWS:
            raise CsvProblem("Too many rows for a synchronous CSV export.")
        writer.writerow([screen_cell(value) for value in row])
    payload = buffer.getvalue().encode("utf-8-sig")
    if len(payload) > MAX_EXPORT_BYTES:
        raise CsvProblem("The encoded CSV exceeds the supported size.")
    response = HttpResponse(payload, content_type="text/csv; charset=utf-8",
                            headers={"Content-Disposition": f'attachment; filename="{filename}"'})
    return response, count


def read_import(upload):
    limit = settings.URS_IMPORT_CSV_BYTES
    if upload.size > limit:
        raise CsvProblem("The CSV exceeds the 48 KiB file limit.")
    data = upload.read(limit + 1)
    if len(data) > limit:
        raise CsvProblem("The CSV exceeds the 48 KiB file limit.")
    try:
        text = data.decode("utf-8-sig")
        reader = csv.reader(io.StringIO(text, newline=""), strict=True)
        if tuple(next(reader, ())) != IMPORT_HEADER:
            raise CsvProblem("The header must be student_code,offering_code.")
        rows = []
        for row in reader:
            if len(rows) >= MAX_IMPORT_ROWS:
                raise CsvProblem("An import may contain at most 50 enrollments.")
            if (len(row) != 2 or any(not value or not value.isprintable() or value != value.strip()
                                     or len(value) > 20 or needs_text_prefix(value) for value in row)):
                raise CsvProblem(f"Row {reader.line_num} requires two valid, nonblank codes.")
            pair = tuple(row)
            if pair in rows:
                raise CsvProblem(f"Row {reader.line_num} repeats an earlier enrollment.")
            rows.append(pair)
    except (UnicodeError, csv.Error) as error:
        raise CsvProblem("Use a well-formed UTF-8 CSV file.") from error
    if not rows:
        raise CsvProblem("The CSV contains no enrollments.")
    return rows


def resolve_enrollments(user, role, codes, *, lock=False):
    student_codes, offering_codes = zip(*codes, strict=True)
    students = policy.students(user, role).filter(code__in=student_codes).order_by("pk")
    if lock:
        students = students.select_for_update()
    student_ids = dict(students.values_list("code", "pk"))
    course_ids = dict(Course.objects.filter(code__in=offering_codes).values_list("code", "pk"))
    existing = set(Enrollment.objects.filter(student_id__in=student_ids.values(), course_id__in=course_ids.values())
                   .values_list("student_id", "course_id"))
    rows = []
    for line, (student_code, offering_code) in enumerate(codes, 2):
        student_id, course_id = student_ids.get(student_code), course_ids.get(offering_code)
        if student_id is None or course_id is None:
            raise CsvProblem(f"Row {line} references an unavailable student or offering.")
        if (student_id, course_id) in existing:
            raise CsvProblem(f"Row {line} references an existing enrollment.")
        rows.append([student_id, course_id, student_code, offering_code])
    return rows
