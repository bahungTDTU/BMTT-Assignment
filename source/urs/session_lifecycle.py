from datetime import UTC, datetime

from django.conf import settings
from django.utils import timezone


STARTED = "urs_signed_in_at"
ACTIVITY = "urs_last_activity"


def now_seconds():
    return int(timezone.now().timestamp())


def start(session):
    session[STARTED] = session[ACTIVITY] = now_seconds()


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


def summary(session):
    started, activity = session[STARTED], session[ACTIVITY]
    return {
        "started_at": datetime.fromtimestamp(started, UTC),
        "last_activity": datetime.fromtimestamp(activity, UTC),
        "expires_at": datetime.fromtimestamp(expires_at(started, activity), UTC),
    }
