import json
import re
import secrets
from datetime import UTC, datetime

import pyotp
from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.utils.crypto import constant_time_compare, salted_hmac

from . import session_lifecycle
from .login_throttle import take_slot
from .models import ChallengeKind, IdentityChallenge, RecoveryCode, TotpFactor


class FactorUnavailable(Exception):
    pass


def cipher(key_id):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", key_id):
        raise FactorUnavailable
    try:
        key = json.loads(settings.URS_MFA_KEYS)[key_id]
        if key in (settings.SECRET_KEY, settings.DATABASES["default"]["PASSWORD"]):
            raise ValueError
        return Fernet(key)
    except (KeyError, ValueError, AttributeError, TypeError) as error:
        raise FactorUnavailable from error


def encrypt(user_id, secret):
    key_id = settings.URS_MFA_ACTIVE_KEY
    return key_id, cipher(key_id).encrypt(f"{user_id}:{secret}".encode("ascii")).decode("ascii")


def secret_for(row):
    try:
        owner, secret = cipher(row.key_id).decrypt(row.ciphertext.encode("ascii")).decode("ascii").split(":", 1)
    except (InvalidToken, ValueError, UnicodeError) as error:
        raise FactorUnavailable from error
    if owner != str(row.user_id) or not re.fullmatch(r"[A-Z2-7]{32}", secret):
        raise FactorUnavailable
    return secret


def time_step(secret, code, *, after=-1):
    if not re.fullmatch(r"[0-9]{6}", code):
        return None
    totp = pyotp.TOTP(secret)
    now = datetime.fromtimestamp(session_lifecycle.now_seconds(), UTC)
    current_step = totp.timecode(now)
    for step in (current_step + 1, current_step, current_step - 1):
        if step > after and constant_time_compare(totp.generate_otp(step), code):
            return step
    return None


def consume_factor(factor, code):
    # The caller holds the account lock for the entire transaction.
    try:
        secret = secret_for(factor)
    except FactorUnavailable:
        return False
    if "." in code:
        selector, verifier = code.split(".", 1)
        if not re.fullmatch(r"[0-9a-f]{12}", selector):
            return False
        record = RecoveryCode.objects.filter(factor=factor, selector=selector).first()
        if record is None or not check_password(verifier, record.verifier):
            return False
        record.delete()
        return True
    step = time_step(secret, code, after=factor.last_step)
    if step is None:
        return False
    factor.last_step = step
    factor.save(update_fields=["last_step"])
    return True


def replace_recovery_codes(factor):
    RecoveryCode.objects.filter(factor=factor).delete()
    codes, rows = [], []
    for _ in range(8):
        selector, verifier = secrets.token_hex(6), secrets.token_urlsafe(18)
        codes.append(f"{selector}.{verifier}")
        rows.append(RecoveryCode(factor=factor, selector=selector, verifier=make_password(verifier)))
    RecoveryCode.objects.bulk_create(rows)
    return codes


def challenge_slot(kind):
    return f"urs_factor_{kind.lower()}"


def start_challenge(session, user, kind, *, key_id="", ciphertext=""):
    name = challenge_slot(kind)
    if previous := session.get(name):
        IdentityChallenge.objects.filter(pk=previous[0], user=user, kind=kind).delete()
    duration = settings.URS_MFA_LOGIN_SECONDS if kind == ChallengeKind.LOGIN else settings.URS_MFA_ENROLL_SECONDS
    challenge = IdentityChallenge.objects.create(
        user=user, kind=kind, expires_at=session_lifecycle.now_seconds() + duration,
        key_id=key_id, ciphertext=ciphertext,
    )
    session[name] = [str(challenge.pk), user.get_session_auth_hash()]


def get_challenge(session, kind, *, user=None):
    claim = session.get(challenge_slot(kind))
    if not claim:
        return None
    rows = IdentityChallenge.objects.filter(pk=claim[0], kind=kind,
                                             expires_at__gt=session_lifecycle.now_seconds())
    if user is not None:
        rows = rows.filter(user=user)
    challenge = rows.select_related("user").first()
    if (challenge is None or not challenge.user.is_active
            or not constant_time_compare(claim[1], challenge.user.get_session_auth_hash())):
        return None
    return challenge


def take_attempt(session, challenge):
    # All writes for the account are serialized by its User row.
    if not allow_attempt(challenge.user_id):
        finish_challenge(session, challenge)
        return False
    challenge.attempts += 1
    challenge.save(update_fields=["attempts"])
    return True


def allow_attempt(user_id):
    now = session_lifecycle.now_seconds()
    end = (now // 300 + 1) * 300
    key = salted_hmac("urs.identity.quota", f"{end}:{user_id}", algorithm="sha256").hexdigest()
    return take_slot(key, datetime.fromtimestamp(end, UTC), 12)


def finish_challenge(session, challenge):
    session.pop(challenge_slot(challenge.kind), None)
    challenge.delete()


def reject_challenge(session, challenge):
    if challenge.attempts >= settings.URS_MFA_CHALLENGE_LIMIT:
        finish_challenge(session, challenge)
