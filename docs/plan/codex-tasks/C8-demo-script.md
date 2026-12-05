# Task C8: Demo script aligned with the assignment video requirements

Read `AGENTS.md` first. This task depends on C4.

The video must be at most 8 minutes and contain:
- a group and system introduction;
- an authentication demonstration;
- one authorized operation;
- three unauthorized operations;
- one SQL injection or input-validation test;
- an audit-log inspection;
- a brief contribution statement from each member.

## Work

Rewrite `docs/demo-script.md` as a timed table with columns **Time · Speaker slot (A/B/C) · Screen and action · What to say (one sentence) · Assignment item covered**. The total must be at most 7:45, which leaves a buffer.

- Authentication: show a successful login, a wrong password with the generic message (T02), and a disabled account (T03). Include logout followed by the Back button or a refresh showing the session is gone (T04).
- Authorized operation: the Lecturer edits a grade in the assigned course (T10), then opens grade history.
- Three denials: the Student opens another student's record (T07, 404), the Registrar submits a grade change (T13, 403), and the Administrator opens the grade register (T17, 403).
- Injection: type `' OR '1'='1' --` into the login form (T18/T54) and `<script>alert(1)</script>` into the Student address, then show it rendered as text (T19/T56).
- Audit: the Auditor filters for the grade update and the denials, and opens an event detail (T14, T20).
- Each member gives a 15–20 second contribution statement in their own words. Leave the content as `[member writes]`.

Add a pre-recording checklist: a fresh demo started with `python scripts/run_demo.py start`, separate browser profiles per role, no passwords visible on screen, screen resolution, microphone check, and confirmation that the link is viewable by the instructor before it is pasted into `demo-video-link.txt`.

## Acceptance criteria

- Every required video element appears in the "Assignment item covered" column at least once.
- The row times add up to at most 7:45.
- No member statement text has been invented.
