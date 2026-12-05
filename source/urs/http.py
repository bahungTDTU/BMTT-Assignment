import json
import logging
from datetime import UTC, datetime
from functools import wraps
from time import perf_counter
from uuid import uuid4

from django.conf import settings
from django.contrib.auth import HASH_SESSION_KEY, logout
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils.cache import add_never_cache_headers
from django.utils.crypto import constant_time_compare
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from . import session_lifecycle
from .models import Audit, Event, Result, Role, User
from .policy import allowed, role_ids
from .workspaces import current_page, navigation_for

operations_log = logging.getLogger("urs.operations")


def limit_enrollment_upload(get_response):
    def middleware(request):
        if request.path_info == "/registrar/enrollments/import/" and request.method == "POST":
            length = request.META.get("CONTENT_LENGTH", "")
            if not isinstance(length, str) or not length.isascii() or not length.isdecimal() or len(length) > 10:
                return error(request, 400)
            if int(length) > settings.FILE_UPLOAD_MAX_MEMORY_SIZE:
                return error(request, 413)
        return get_response(request)
    return middleware


def security_headers(get_response):
    def middleware(request):
        started_at = perf_counter()
        request.correlation_id = uuid4()
        response = get_response(request)
        response.headers["X-Request-ID"] = str(request.correlation_id)
        response.headers.setdefault("Content-Security-Policy",
                                    "default-src 'none'; script-src 'self'; style-src 'self'; form-action 'self'; "
                                    "base-uri 'none'; frame-ancestors 'none'")
        if getattr(settings, "URS_OPERATIONAL_LOGGING", False):
            log_request(request, response, started_at)
        return response
    return middleware


def log_request(request, response, started_at):
    route = request.resolver_match.view_name if request.resolver_match else "unresolved"
    if route in {"health_live", "health_ready"} and response.status_code == 200:
        return
    method = request.method if request.method in {"GET", "HEAD", "POST", "OPTIONS"} else "OTHER"
    status = response.status_code
    operations_log.info(json.dumps({
        "time": datetime.now(UTC).isoformat(timespec="milliseconds"),
        "request_id": str(request.correlation_id),
        "method": method,
        "route": route,
        "status": status,
        "duration_ms": round((perf_counter() - started_at) * 1000, 2),
        "error_category": "service" if status >= 500 else "client" if status >= 400 else None,
    }))


def error(request, status, *, recovery_url=""):
    messages = {
        400: ("Request could not be processed", "Check the submitted information and try again."),
        403: ("Access denied", "Your session does not allow this action."),
        404: ("Page or record unavailable", "Check the address or return to your workspace."),
        409: ("The record changed", "Refresh the page and try again."),
        413: ("File is too large", "Upload a smaller CSV file."),
        500: ("Service temporarily unavailable", "Try again in a moment."),
    }
    title, detail = messages[status]
    if recovery_url:
        detail = "This grade changed during editing. Open the current grade and review its revision before saving again."
    # Rendering a 500 must work even when the database-backed session cannot be read.
    response = render(None if status == 500 else request, "error.html", {
        "title": title, "detail": detail, "status": status,
        "request_reference": getattr(request, "correlation_id", None),
        "recovery_url": recovery_url,
    }, status=status)
    add_never_cache_headers(response)
    return response


def bad_request(request, exception):
    return error(request, 400)


def permission_denied(request, exception):
    return error(request, 403)


def not_found(request, exception):
    return error(request, 404)


def server_error(request):
    return error(request, 500)


def csrf_failure(request, reason=""):
    match = request.resolver_match
    if request.method == "POST" and match and request.user.is_authenticated:
        grade_targets = {"edit_grade": "grade", "new_grade": "enrollment"}
        target = grade_targets.get(match.url_name)
        if target:
            audit(request, Event.GRADE_MODIFICATION_DENIED, target, match.kwargs["pk"],
                  result=Result.DENIED, reason="CSRF_FAILED")
    return error(request, 403)


class Denial(Exception):
    def __init__(self, reason, status=403, *, recovery_url=""):
        self.reason = reason
        self.status = status
        self.recovery_url = recovery_url


def audit(request, event, target, target_id=None, *, result=Result.SUCCESS, reason=""):
    return Audit.objects.create(actor_id=request.user.pk, event=event, target=target,
                                target_id=target_id, result=result,
                                role=getattr(request, "active_role", ""), reason=reason,
                                correlation_id=request.correlation_id)


def account_state(request, lock_user_ids=()):
    if lock_user_ids:
        users = User.objects.filter(pk__in=lock_user_ids).order_by("pk").select_for_update()
        current = next((user for user in list(users) if user.pk == request.user.pk), None)
        if current is not None and not constant_time_compare(
            request.session.get(HASH_SESSION_KEY, ""), current.get_session_auth_hash()
        ):
            current = None
    else:
        current = request.user
    old_activity = request.session.get(session_lifecycle.ACTIVITY)
    if (current is None or not current.is_authenticated or not current.is_active
            or not session_lifecycle.check(request.session)):
        if request.session.session_key is not None:
            logout(request)
        return False
    request.user = current
    if not session_lifecycle.tracked(
        request, touched=old_activity != request.session[session_lifecycle.ACTIVITY],
    ):
        logout(request)
        return False
    request.role_choices = role_ids(current)
    selected = request.session.get("active_role")
    request.active_role = selected if selected in request.role_choices else ""
    request.role_label = Role(request.active_role).label if request.active_role else ""
    request.workspace_navigation = navigation_for(request.active_role)
    match = request.resolver_match
    request.workspace_current = current_page(match.url_name, request.active_role) if match else None
    return True


def protected(action=None, *, methods=("GET",), target="workspace",
              denied=Event.PRIVILEGED_ACTION_DENIED):
    def decorate(view):
        def dispatch(request, **kwargs):
            if request.method == "POST" and request.user.is_authenticated:
                user_ids = [request.user.pk]
                if target == "user" and "pk" in kwargs:
                    user_ids.append(kwargs["pk"])
                with transaction.atomic():
                    return authorize(request, user_ids, kwargs)
            return authorize(request, (), kwargs)

        def authorize(request, user_ids, kwargs):
            if not account_state(request, user_ids):
                return redirect("login")
            if action is not None and not allowed(request.active_role, action):
                raise Denial("ROLE_NOT_ALLOWED" if request.active_role else "SELECT_ACTIVE_ROLE")
            return view(request, **kwargs)

        @wraps(view)
        @never_cache
        @require_http_methods(methods)
        def wrapped(request, **kwargs):
            try:
                return dispatch(request, **kwargs)
            except Denial as exc:
                event = denied
                if denied == Event.GRADE_MODIFICATION_DENIED and request.method != "POST":
                    event = Event.RECORD_ACCESS_DENIED
                audit(request, event, target, kwargs.get("pk"), result=Result.DENIED,
                      reason=exc.reason)
                return error(request, exc.status, recovery_url=exc.recovery_url)
        return wrapped
    return decorate


def scoped(queryset, pk):
    record = queryset.filter(pk=pk).first()
    if record is None:
        raise Denial("OUT_OF_SCOPE_OR_MISSING", 404)
    return record
