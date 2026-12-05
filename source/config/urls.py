from django.urls import path, register_converter
from django.urls.converters import IntConverter

from urs import views, exchange_views, health, identity_views


class RecordID(IntConverter):
    regex = "[0-9]{1,19}"

    def to_python(self, value):
        number = super().to_python(value)
        if not 0 < number <= 2**63 - 1:
            raise ValueError
        return number


register_converter(RecordID, "record")

urlpatterns = [
    path("health/live/", health.live, name="health_live"),
    path("health/ready/", health.ready, name="health_ready"),
    path("", views.dashboard, name="dashboard"),
    path("login/", views.sign_in, name="login"),
    path("login/verify/", identity_views.factor_login, name="factor_login"),
    path("logout/", views.sign_out, name="logout"),
    path("roles/select/", views.select_role, name="select_role"),
    path("account/password/", views.change_password, name="change_password"),
    path("account/sessions/", views.account_sessions, name="account_sessions"),
    path("account/sessions/<uuid:session_id>/revoke/", views.revoke_session, name="revoke_session"),
    path("account/security/", identity_views.account_security, name="account_security"),
    path("account/security/verify/", identity_views.step_up, name="step_up"),
    path("account/security/enroll/start/", identity_views.factor_start, name="factor_start"),
    path("account/security/enroll/", identity_views.factor_enroll, name="factor_enroll"),
    path("account/security/codes/", identity_views.factor_change, {"disable": False}, name="factor_codes"),
    path("account/security/disable/", identity_views.factor_change, {"disable": True}, name="factor_disable"),
    path("student/profile/", views.my_profile, name="my_profile"),
    path("student/profile/<record:pk>/contact/", views.contact, name="contact"),
    path("student/enrollments/", views.my_enrollments, name="my_enrollments"),
    path("student/transcript/", views.my_transcript, name="my_transcript"),
    path("student/transcript.csv", exchange_views.transcript_export, name="transcript_export"),
    path("students/<record:pk>/grades/", views.my_enrollments, name="student_grades"),
    path("lecturer/courses/", views.assigned_courses, name="courses"),
    path("lecturer/courses/<record:pk>/roster/", views.roster, name="roster"),
    path("lecturer/courses/<record:pk>/roster.csv", exchange_views.roster_export, name="roster_export"),
    path("grades/<record:pk>/edit/", views.edit_grade, name="edit_grade"),
    path("grades/<record:pk>/history/", views.grade_history, name="grade_history"),
    path("enrollments/<record:pk>/grade/new/", views.new_grade, name="new_grade"),
    path("registrar/students/", views.students, name="students"),
    path("registrar/students/new/", views.create_student, name="create_student"),
    path("registrar/students/<record:pk>/", views.student_record, name="student_record"),
    path("registrar/students/<record:pk>/edit/", views.edit_student, name="edit_student"),
    path("registrar/students/<record:pk>/transcript/", views.registrar_transcript, name="registrar_transcript"),
    path("registrar/enrollments/", views.enrollment_list, name="enrollments"),
    path("registrar/enrollments/new/", views.create_enrollment, name="create_enrollment"),
    path("registrar/enrollments/import/", exchange_views.enrollment_upload, name="enrollment_upload"),
    path("registrar/enrollments/import/template.csv", exchange_views.import_template, name="import_template"),
    path("registrar/enrollments/import/<uuid:preview_id>/", exchange_views.enrollment_preview, name="enrollment_preview"),
    path("registrar/enrollments/<record:pk>/status/", views.edit_enrollment, name="edit_enrollment"),
    path("registrar/grades/", views.registrar_grades, name="registrar_grades"),
    path("auditor/logs/", views.audit_log, name="audit_log"),
    path("auditor/activity/", views.audit_indicators_page, name="audit_indicators"),
    path("auditor/logs/<record:pk>/", views.audit_detail, name="audit_detail"),
    path("auditor/policy/", views.policy_view, name="policy"),
    path("accounts/users/", views.accounts, name="accounts"),
    path("accounts/users/new/", views.create_account, name="create_account"),
    path("accounts/users/<record:pk>/", views.account_detail, name="account_detail"),
    path("accounts/users/<record:pk>/disable/", views.disable_account, name="disable_account"),
    path("accounts/users/<record:pk>/enable/", views.enable_account, name="enable_account"),
    path("accounts/users/<record:pk>/roles/", views.manage_roles, name="manage_roles"),
]

handler400 = "urs.http.bad_request"
handler403 = "urs.http.permission_denied"
handler404 = "urs.http.not_found"
handler500 = "urs.http.server_error"
