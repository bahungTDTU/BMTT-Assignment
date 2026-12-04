from django.urls import path, register_converter
from django.urls.converters import IntConverter

from urs import views


class RecordID(IntConverter):
    regex = "[0-9]{1,19}"

    def to_python(self, value):
        number = super().to_python(value)
        if not 0 < number <= 2**63 - 1:
            raise ValueError
        return number


register_converter(RecordID, "record")

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("login/", views.sign_in, name="login"),
    path("logout/", views.sign_out, name="logout"),
    path("roles/select/", views.select_role, name="select_role"),
    path("account/password/", views.change_password, name="change_password"),
    path("student/profile/", views.my_profile, name="my_profile"),
    path("student/profile/<record:pk>/contact/", views.contact, name="contact"),
    path("student/enrollments/", views.my_enrollments, name="my_enrollments"),
    path("students/<record:pk>/grades/", views.my_enrollments, name="student_grades"),
    path("lecturer/courses/", views.assigned_courses, name="courses"),
    path("lecturer/courses/<record:pk>/roster/", views.roster, name="roster"),
    path("grades/<record:pk>/edit/", views.edit_grade, name="edit_grade"),
    path("enrollments/<record:pk>/grade/new/", views.new_grade, name="new_grade"),
    path("registrar/students/", views.students, name="students"),
    path("registrar/students/new/", views.create_student, name="create_student"),
    path("registrar/students/<record:pk>/edit/", views.edit_student, name="edit_student"),
    path("registrar/enrollments/", views.enrollment_list, name="enrollments"),
    path("registrar/enrollments/new/", views.create_enrollment, name="create_enrollment"),
    path("registrar/enrollments/<record:pk>/status/", views.edit_enrollment, name="edit_enrollment"),
    path("registrar/grades/", views.registrar_grades, name="registrar_grades"),
    path("auditor/logs/", views.audit_log, name="audit_log"),
    path("auditor/policy/", views.policy_view, name="policy"),
    path("accounts/users/", views.accounts, name="accounts"),
    path("accounts/users/new/", views.create_account, name="create_account"),
    path("accounts/users/<record:pk>/disable/", views.disable_account, name="disable_account"),
    path("accounts/users/<record:pk>/enable/", views.enable_account, name="enable_account"),
    path("accounts/users/<record:pk>/roles/", views.manage_roles, name="manage_roles"),
]

handler400 = "urs.http.bad_request"
handler403 = "urs.http.permission_denied"
handler404 = "urs.http.not_found"
handler500 = "urs.http.server_error"
