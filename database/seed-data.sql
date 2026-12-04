-- Synthetic data only. Password markers remain unusable until setup_urs --demo
-- replaces new accounts' markers with locally configured Argon2id hashes.
INSERT INTO urs_roledefinition (code) VALUES
    ('STUDENT'), ('LECTURER'), ('REGISTRAR'), ('SECURITY_AUDITOR'), ('SYSTEM_ADMINISTRATOR')
ON CONFLICT DO NOTHING;

INSERT INTO urs_user (username, password, first_name, last_name, email,
                      is_active, is_staff, is_superuser, date_joined, auth_epoch)
SELECT username, '!urs-demo-setup', '', '', '', is_active, false, false, CURRENT_TIMESTAMP, 0
FROM (VALUES ('student01', true), ('student02', true), ('lecturer01', true),
             ('lecturer02', true), ('registrar01', true), ('auditor01', true),
             ('admin01', true), ('dual01', true), ('disabled01', false)) AS demo(username, is_active)
ON CONFLICT (username) DO NOTHING;

INSERT INTO urs_membership (user_id, role_id, assigned_at)
SELECT u.id, assignments.role, CURRENT_TIMESTAMP
FROM (VALUES ('student01','STUDENT'), ('student02','STUDENT'), ('lecturer01','LECTURER'),
             ('lecturer02','LECTURER'), ('registrar01','REGISTRAR'), ('auditor01','SECURITY_AUDITOR'),
             ('admin01','SYSTEM_ADMINISTRATOR'), ('dual01','SYSTEM_ADMINISTRATOR'),
             ('dual01','LECTURER'), ('disabled01','STUDENT')) AS assignments(username, role)
JOIN urs_user u USING (username)
ON CONFLICT DO NOTHING;

INSERT INTO urs_student (user_id, code, full_name, program, email, phone, address)
SELECT u.id, demo.code, demo.full_name, 'Computer Science', demo.email, '', ''
FROM (VALUES ('student01','S-001','Avery Nguyen','avery@example.invalid'),
             ('student02','S-002','Robin Tran','robin@example.invalid')) AS demo(username, code, full_name, email)
JOIN urs_user u USING (username)
ON CONFLICT DO NOTHING;

INSERT INTO urs_academicterm (code, label, phase) VALUES ('LEGACY', 'Legacy term', 'ACTIVE')
ON CONFLICT DO NOTHING;

INSERT INTO urs_catalogcourse (code, title) VALUES
    ('IS101','Information Security'), ('DB201','Database Systems'), ('NW110','Computer Networks')
ON CONFLICT DO NOTHING;

INSERT INTO urs_course (code, title, catalog_id, term_id, section)
SELECT catalog.code, catalog.title, catalog.id, term.id, '01'
FROM urs_catalogcourse catalog
CROSS JOIN urs_academicterm term
WHERE term.code = 'LEGACY' AND catalog.code IN ('IS101', 'DB201', 'NW110')
ON CONFLICT DO NOTHING;

INSERT INTO urs_teaching (lecturer_id, course_id)
SELECT u.id, c.id
FROM (VALUES ('lecturer01','IS101'), ('lecturer02','DB201'), ('dual01','IS101')) AS demo(username, code)
JOIN urs_user u USING (username)
JOIN urs_course c USING (code)
ON CONFLICT DO NOTHING;

INSERT INTO urs_enrollment (student_id, course_id, status, created_at, withdrawal_reason)
SELECT s.id, c.id, 'ACTIVE', CURRENT_TIMESTAMP, ''
FROM (VALUES ('S-001','IS101'), ('S-002','DB201'), ('S-002','IS101')) AS demo(student_code, course_code)
JOIN urs_student s ON s.code = demo.student_code
JOIN urs_course c ON c.code = demo.course_code
ON CONFLICT DO NOTHING;

INSERT INTO urs_grade (enrollment_id, score, updated_by_id, created_at, updated_at, revision)
SELECT e.id, demo.score, u.id, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, 1
FROM (VALUES ('S-001','IS101',8.25,'lecturer01'), ('S-002','DB201',7.50,'lecturer02'))
     AS demo(student_code, course_code, score, username)
JOIN urs_student s ON s.code = demo.student_code
JOIN urs_course c ON c.code = demo.course_code
JOIN urs_enrollment e ON e.student_id = s.id AND e.course_id = c.id
JOIN urs_user u USING (username)
ON CONFLICT DO NOTHING;

INSERT INTO urs_graderevision (grade_id, revision, score, recorded_by_id, recorded_at, source)
SELECT g.id, g.revision, g.score, g.updated_by_id, g.updated_at, 'BASELINE'
FROM urs_grade g
JOIN urs_enrollment e ON e.id = g.enrollment_id
JOIN urs_student s ON s.id = e.student_id
JOIN urs_course c ON c.id = e.course_id
WHERE g.revision = 1 AND (s.code, c.code) IN (('S-001', 'IS101'), ('S-002', 'DB201'))
ON CONFLICT DO NOTHING;
