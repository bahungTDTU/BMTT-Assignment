from datetime import UTC, datetime
from uuid import UUID

from django.conf import settings
from django.utils import timezone

from .models import EnrollmentPreview, IdentityChallenge, TrackedSession


STARTED = "urs_signed_in_at"
ACTIVITY = "urs_last_activity"
INVENTORY = "urs_session_id"
VERIFIED = "urs_verified_at"
VERIFIED_ROLE = "urs_verified_role"


def now_seconds():
    return int(timezone.now().timestamp())


def start(session, user, role):
    now = now_seconds()
    session[STARTED] = session[ACTIVITY] = now
    entry = TrackedSession.objects.create(user=user, started_at=now, active_at=now,
                                          expires_at=expires_at(now, now))
    session[INVENTORY] = str(entry.pk)
    mark_verified(session, role)


def expires_at(started, activity):
    return min(started + settings.URS_SESSION_ABSOLUTE_SECONDS,
               activity + settings.SESSION_COOKIE_AGE)


def check(session):
    started, activity = session.get(STARTED), session.get(ACTIVITY)
    now = now_seconds()
    if (type(started) is not int or type(activity) is not int
            or not 0 < started <= activity <= now or now >= expires_at(started, activity)):
        return False
    if now - activity >= min(settings.URS_SESSION_TOUCH_SECONDS, settings.SESSION_COOKIE_AGE):
        session[ACTIVITY] = now
    return True


def tracked(request, *, touched):
    try:
        session_id = UUID(request.session.get(INVENTORY, ""))
    except (ValueError, AttributeError, TypeError):
        return False
    activity = request.session[ACTIVITY]
    entry = TrackedSession.objects.filter(pk=session_id, user=request.user, expires_at__gt=now_seconds())
    if touched and entry.filter(active_at__lt=activity).update(
        active_at=activity, expires_at=expires_at(request.session[STARTED], activity),
    ):
        return True
    return entry.exists()


def mark_verified(session, role):
    session[VERIFIED] = now_seconds()
    session[VERIFIED_ROLE] = role


def recently_verified(session, role):
    verified = session.get(VERIFIED)
    return (session.get(VERIFIED_ROLE) == role and type(verified) is int
            and 0 <= now_seconds() - verified < settings.URS_STEP_UP_SECONDS)


def revoke_user_sessions(user, *, keep=None):
    entries = TrackedSession.objects.filter(user=user)
    if keep is not None:
        entries = entries.exclude(pk=keep)
    entries.delete()


def discard_pending(user):
    IdentityChallenge.objects.filter(user=user).delete()
    EnrollmentPreview.objects.filter(user=user).delete()


def summary(session):
    started, activity = session[STARTED], session[ACTIVITY]
    return {
        "started_at": datetime.fromtimestamp(started, UTC),
        "last_activity": datetime.fromtimestamp(activity, UTC),
        "expires_at": datetime.fromtimestamp(expires_at(started, activity), UTC),
    }
