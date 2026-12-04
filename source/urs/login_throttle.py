from datetime import UTC, datetime

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import salted_hmac

from .models import LoginAttemptWindow


def take_slot(key, expires_at, limit):
    bucket, _ = LoginAttemptWindow.objects.select_for_update().get_or_create(
        key=key, defaults={"expires_at": expires_at},
    )
    if bucket.attempts >= limit:
        return False
    bucket.attempts += 1
    bucket.save(update_fields=["attempts"])
    return True


@transaction.atomic
def retry_after(request, username):
    now = int(timezone.now().timestamp())
    interval = settings.URS_LOGIN_WINDOW_SECONDS
    end = (now // interval + 1) * interval
    expires_at = datetime.fromtimestamp(end, tz=UTC)
    source_field = ("HTTP_X_URS_CLIENT_IP" if getattr(settings, "URS_TRUST_LOCAL_PROXY", False)
                    else "REMOTE_ADDR")
    source = request.META.get(source_field) or "unknown"
    source_key = salted_hmac("urs.login.source", f"{end}|{source}", algorithm="sha256").hexdigest()
    if not take_slot(source_key, expires_at, settings.URS_LOGIN_SOURCE_LIMIT):
        return end - now
    identity_key = salted_hmac("urs.login.identity", f"{end}|{source}|{username}",
                               algorithm="sha256").hexdigest()
    if not take_slot(identity_key, expires_at, settings.URS_LOGIN_IDENTITY_LIMIT):
        return end - now
    return None
