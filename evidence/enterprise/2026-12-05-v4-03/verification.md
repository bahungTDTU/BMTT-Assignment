# V4-03 Student verification

Date 2026-12-05. Working tree based on `43ac059`. No schema or grants changes. The Student overview links its own counts to matching filtered enrollment views. Contact editing uses the permitted fields and a confirmation on redirect. Transcript explicitly labels row groups, filtered downloads, enrollment status and grades unavailable for display.

- 75 focused native tests passed in 22.77 s. The first invocation passed 74 and rejected the new contact test at CSRF before validation. The test now uses the repository's real token helper. No CSRF or product behavior was relaxed.
- Edge visited 125 screen/viewport pairs at 1440, 390 and 320 with no whole-page overflow, page errors or external requests. The Linux Chromium smoke exercised Student contact persistence, grade reads, independent sessions and the other four roles on the live `urs_app` runtime. The targeted scope tests include matching CSV and term filtering and a direct foreign-record denial.

[Desktop workspace](ui/student-overview-1440.png) · [Mobile profile](ui/student-profile-390.png) · [Mobile contact](ui/student-contact-390.png) · [320 px enrollments](ui/student-enrollments-320.png) · [Mobile transcript](ui/transcript-390.png)
