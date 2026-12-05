import pyotp
from django.conf import settings
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.hashers import check_password
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from . import forms, identity, policy, session_lifecycle
from .http import Denial, audit, protected
from .models import ChallengeKind, Event, Result, Role, TotpFactor, User


STEP_UP_RETURN = "urs_step_up_return"


def complete_sign_in(request, user, *, backend=None):
    request.user = user
    roles = policy.role_ids(user)
    request.active_role = roles[0] if len(roles) == 1 else ""
    login(request, user, backend=backend)
    request.session["active_role"] = request.active_role
    session_lifecycle.start(request.session, user, request.active_role)
    request.session.save()
    audit(request, Event.LOGIN_SUCCESS, "session", user.pk)
    return redirect("dashboard")


@never_cache
@require_http_methods(["GET", "POST"])
def factor_login(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    challenge = identity.get_challenge(request.session, ChallengeKind.LOGIN)
    if challenge is None:
        request.session.pop(identity.challenge_slot(ChallengeKind.LOGIN), None)
        return redirect("login")
    if request.method == "GET":
        return render(request, "factor_login.html", {"form": forms.FactorCodeForm()})

    with transaction.atomic():
        user = User.objects.select_for_update().get(pk=challenge.user_id)
        challenge = identity.get_challenge(request.session, ChallengeKind.LOGIN, user=user)
        if challenge is None:
            return redirect("login")
        form = forms.FactorCodeForm(request.POST)
        if identity.take_attempt(request.session, challenge):
            factor = TotpFactor.objects.filter(user=user).first()
            if form.is_valid() and factor is not None and identity.consume_factor(factor, form.cleaned_data["code"]):
                identity.finish_challenge(request.session, challenge)
                return complete_sign_in(request, user)
            identity.reject_challenge(request.session, challenge)
        audit(request, Event.LOGIN_FAILURE, "session", result=Result.FAILURE, reason="FACTOR_REJECTED")
    return render(request, "factor_login.html", {"form": forms.FactorCodeForm(), "failed": True}, status=400)


@protected(methods=("GET", "POST"), target="user")
def step_up(request):
    factor = TotpFactor.objects.filter(user=request.user).first()
    form = forms.StepUpForm(request.POST if request.method == "POST" else None,
                            enrolled=factor is not None)
    if request.method == "POST":
        allowed = (identity.allow_attempt(request.user.pk) and form.is_valid()
                   and check_password(form.cleaned_data["password"], request.user.password))
        if allowed and (factor is None or identity.consume_factor(factor, form.cleaned_data["code"])):
            session_lifecycle.mark_verified(request.session, request.active_role)
            audit(request, Event.STEP_UP, "user", request.user.pk)
            destination = request.session.pop(STEP_UP_RETURN, {})
            path = destination.get("path", "")
            if (destination.get("role") == request.active_role and path.startswith("/")
                    and url_has_allowed_host_and_scheme(path, allowed_hosts=set())):
                return redirect(path)
            return redirect("account_security")
        audit(request, Event.STEP_UP, "user", request.user.pk, result=Result.FAILURE,
              reason="VERIFICATION_REJECTED")
        form = forms.StepUpForm(enrolled=factor is not None)
        return render(request, "verify_identity.html", {"form": form, "failed": True}, status=400)
    return render(request, "verify_identity.html", {"form": form})


def require_recent(request, *, return_to="account_security", return_kwargs=None):
    if not session_lifecycle.recently_verified(request.session, request.active_role):
        request.session[STEP_UP_RETURN] = {
            "role": request.active_role, "path": reverse(return_to, kwargs=return_kwargs),
        }
        return redirect("step_up")
    return None


@protected()
def account_security(request):
    try:
        identity.cipher(settings.URS_MFA_ACTIVE_KEY)
        available = True
    except identity.FactorUnavailable:
        available = False
    return render(request, "account_security.html", {
        "enabled": TotpFactor.objects.filter(user=request.user).exists(),
        "key_available": available,
        "verified": session_lifecycle.recently_verified(request.session, request.active_role),
        "assigned_roles": [Role(role).label for role in request.role_choices],
    })


@protected(methods=("POST",), target="user")
def factor_start(request):
    if response := require_recent(request):
        return response
    if not forms.ConfirmForm(request.POST).is_valid() or TotpFactor.objects.filter(user=request.user).exists():
        raise Denial("FACTOR_UNAVAILABLE", 400)
    try:
        key_id, ciphertext = identity.encrypt(request.user.pk, pyotp.random_base32())
    except identity.FactorUnavailable:
        raise Denial("FACTOR_UNAVAILABLE", 403) from None
    identity.start_challenge(request.session, request.user, ChallengeKind.ENROLL,
                             key_id=key_id, ciphertext=ciphertext)
    return redirect("factor_enroll")


def revoke_on_factor_change(request):
    user = request.user
    user.auth_epoch += 1
    user.save(update_fields=["auth_epoch"])
    session_lifecycle.revoke_user_sessions(user, keep=request.session[session_lifecycle.INVENTORY])
    session_lifecycle.discard_pending(user)
    update_session_auth_hash(request, user)
    request.session.pop(session_lifecycle.VERIFIED, None)
    request.session.save()


@protected(methods=("GET", "POST"), target="user")
def factor_enroll(request):
    if response := require_recent(request):
        return response
    challenge = identity.get_challenge(request.session, ChallengeKind.ENROLL, user=request.user)
    if challenge is None or TotpFactor.objects.filter(user=request.user).exists():
        return redirect("account_security")
    try:
        secret = identity.secret_for(challenge)
    except identity.FactorUnavailable:
        raise Denial("FACTOR_UNAVAILABLE", 403) from None
    form = forms.FactorCodeForm()
    form.fields["code"].label = "Authenticator code"
    if request.method == "GET":
        return render(request, "factor_enroll.html", {"form": form, "setup_key": secret})
    if not identity.take_attempt(request.session, challenge):
        return redirect("account_security")
    submitted = forms.FactorCodeForm(request.POST)
    step = identity.time_step(secret, submitted.cleaned_data["code"]) if submitted.is_valid() else None
    if step is None:
        identity.reject_challenge(request.session, challenge)
        audit(request, Event.MFA_CHANGED, "user", request.user.pk, result=Result.FAILURE, reason="INVALID_FACTOR")
        return render(request, "factor_enroll.html", {"form": form, "failed": True}, status=400)
    factor = TotpFactor.objects.create(user=request.user, key_id=challenge.key_id,
                                       ciphertext=challenge.ciphertext, last_step=step)
    identity.finish_challenge(request.session, challenge)
    codes = identity.replace_recovery_codes(factor)
    revoke_on_factor_change(request)
    audit(request, Event.MFA_CHANGED, "user", request.user.pk, reason="FACTOR_ENABLED")
    return render(request, "recovery_codes.html", {"codes": codes})


@protected(methods=("POST",), target="user")
def factor_change(request, *, disable):
    if response := require_recent(request):
        return response
    factor = TotpFactor.objects.filter(user=request.user).first()
    if not forms.ConfirmForm(request.POST).is_valid() or factor is None:
        raise Denial("FACTOR_UNAVAILABLE", 400)
    try:
        identity.secret_for(factor)
    except identity.FactorUnavailable:
        raise Denial("FACTOR_UNAVAILABLE", 403) from None
    if disable:
        factor.delete()
        response = redirect("account_security")
    else:
        response = render(request, "recovery_codes.html", {"codes": identity.replace_recovery_codes(factor)})
    revoke_on_factor_change(request)
    audit(request, Event.MFA_CHANGED, "user", request.user.pk,
          reason="FACTOR_DISABLED" if disable else "RECOVERY_CODES_REPLACED")
    return response
