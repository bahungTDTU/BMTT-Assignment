-- Run as the database owner after the Django migrations. Runtime connects as urs_app.
REVOKE ALL ON SCHEMA public FROM PUBLIC;
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM PUBLIC, urs_app;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM PUBLIC, urs_app;
GRANT USAGE ON SCHEMA public TO urs_app;

GRANT SELECT ON urs_user TO urs_app;
GRANT INSERT ON urs_user TO urs_app;
GRANT UPDATE (password, last_login, is_active, auth_epoch) ON urs_user TO urs_app;
GRANT SELECT ON urs_roledefinition, urs_course, urs_teaching TO urs_app;
GRANT SELECT ON urs_catalogcourse, urs_academicterm TO urs_app;
GRANT SELECT, INSERT, DELETE ON urs_membership TO urs_app;
GRANT SELECT, INSERT ON urs_student, urs_enrollment, urs_grade TO urs_app;
GRANT UPDATE (code, full_name, program, email, phone, address) ON urs_student TO urs_app;
GRANT UPDATE (status, withdrawn_at, withdrawal_reason) ON urs_enrollment TO urs_app;
GRANT UPDATE (score, updated_by_id, updated_at, revision) ON urs_grade TO urs_app;
GRANT SELECT, INSERT ON urs_graderevision TO urs_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON django_session TO urs_app;
GRANT SELECT ON django_migrations TO urs_app;
GRANT SELECT, INSERT ON urs_loginattemptwindow TO urs_app;
GRANT UPDATE (attempts) ON urs_loginattemptwindow TO urs_app;
GRANT SELECT, INSERT ON urs_audit TO urs_app;
GRANT SELECT, INSERT, DELETE ON urs_trackedsession TO urs_app;
GRANT UPDATE (active_at, expires_at) ON urs_trackedsession TO urs_app;
GRANT SELECT, INSERT, DELETE ON urs_totpfactor TO urs_app;
GRANT UPDATE (last_step) ON urs_totpfactor TO urs_app;
GRANT SELECT, INSERT, DELETE ON urs_recoverycode TO urs_app;
GRANT SELECT, INSERT, DELETE ON urs_identitychallenge TO urs_app;
GRANT UPDATE (attempts) ON urs_identitychallenge TO urs_app;
GRANT SELECT, INSERT, DELETE ON urs_enrollmentpreview TO urs_app;

GRANT USAGE ON SEQUENCE urs_user_id_seq, urs_membership_id_seq, urs_student_id_seq,
    urs_enrollment_id_seq, urs_grade_id_seq, urs_graderevision_id_seq, urs_audit_id_seq,
    urs_recoverycode_id_seq TO urs_app;
