from datetime import UTC, datetime, time, timedelta
from typing import NamedTuple

from django.db.models import Count, Q
from django.db.models.functions import TruncDate

from .models import Audit, Event, Result


class Indicator(NamedTuple):
    label: str
    predicate: Q
    threshold: int | None = None


INDICATORS = {
    "sign_ins": Indicator("Failed sign-ins", Q(event=Event.LOGIN_FAILURE), 5),
    "denied_access": Indicator("Denied record and grade access", Q(
        event__in=(Event.RECORD_ACCESS_DENIED, Event.GRADE_MODIFICATION_DENIED), result=Result.DENIED,
    ), 3),
    "account_changes": Indicator("Account and role changes", Q(event__in=(
        Event.USER_CREATED, Event.USER_DISABLED, Event.USER_ENABLED, Event.ROLE_ASSIGNED, Event.ROLE_REMOVED,
    )), 8),
    "revocations": Indicator("Session revocations", Q(event__in=(Event.SESSIONS_REVOKED, Event.SESSION_REVOKED))),
    "authenticator": Indicator("Authenticator and verification events", Q(event__in=(
        Event.MFA_CHANGED, Event.MFA_RECOVERED, Event.STEP_UP,
    ))),
    "grades": Indicator("Grade changes", Q(event__in=(Event.GRADE_CREATED, Event.GRADE_UPDATED))),
}


def aggregation():
    return {key: Count("id", filter=indicator.predicate) for key, indicator in INDICATORS.items()}


def activity(now):
    today = now.astimezone(UTC).date()
    first = today - timedelta(days=6)
    start = datetime.combine(first, time.min, UTC)
    daily = Audit.objects.filter(occurred_at__gte=start, occurred_at__lte=now)
    days = daily.annotate(day=TruncDate("occurred_at", tzinfo=UTC)).values("day").annotate(total=Count("id"))
    day_counts = {row["day"]: row["total"] for row in days}
    peak = max(day_counts.values(), default=1)
    trend = [(first + timedelta(days=offset), day_counts.get(first + timedelta(days=offset), 0))
             for offset in range(7)]
    recent = daily.filter(occurred_at__gte=now - timedelta(hours=24)).aggregate(**aggregation())
    return recent, trend, peak
