# Demo recording script

Planned runtime is **7:30**, leaving 30 seconds under the assignment's 8:00 limit. Use synthetic records throughout. [Test plan](test-plan.md) · [Final verification](../evidence/final/2026-12-05/verification.md)

| Time | Speaker slot (A/B/C) | Screen and action | What to say (one sentence) | Assignment item covered |
|---|---|---|---|---|
| 0:00–0:25 | A | Show the verified group roster and point out the five roles. [System diagram](diagrams/system-flow.png) | We are [PENDING: verified group and member details], and our University Records System controls access to student records and grades through five roles. | Group and system introduction |
| 0:25–0:55 | A | Sign in as `student01` with the password masked and complete any factor prompt off camera, then show the Student workspace and profile. | Successful sign-in opens the Student workspace and lets me view my own profile. | Authentication demonstration · successful login (T01) |
| 0:55–1:15 | A | In a separate signed-out login profile, submit a wrong password for `student01` and show “Invalid username or password.” | A wrong password leaves me signed out and returns a generic error. | Authentication demonstration · wrong password (T02) |
| 1:15–1:35 | A | In the signed-out profile, submit the correct demo credentials for `disabled01` with the password masked and show the same error. | The disabled account also stays signed out and receives the same generic error. | Authentication demonstration · disabled account (T03) |
| 1:35–1:55 | A | Back in the signed-in Student profile, sign out, press Back from the resulting public page and refresh the protected page if needed, then show the sign-in screen. | Revisiting the protected page after logout sends me to sign-in because the session has ended. | Authentication demonstration · logout and session invalidation (T04) |
| 1:55–2:40 | B | In the Lecturer profile, open the assigned IS101 roster, edit an existing synthetic grade, save it, then open **Grade history** and show the new revision. | The assigned Lecturer can update this grade, and grade history shows the saved revision. | Authorized operation · Lecturer grade edit and grade history (T10) |
| 2:40–3:05 | B | In the Student profile, signed back in off camera, open the prepared grade-detail URL for `student02` and show HTTP 404. | The Student receives a 404 when opening another student's record. | Unauthorized operation 1 of 3 · Student opens another student's record (T07) |
| 3:05–3:35 | B | From the signed-in Registrar session, submit the rehearsed T13 grade-change request for the same grade and show HTTP 403, then refresh the Lecturer roster to show that the saved grade is unchanged. | The Registrar's grade-change submission returns 403 and leaves the grade unchanged. | Unauthorized operation 2 of 3 · Registrar submits a grade change (T13) |
| 3:35–4:00 | B | In the Administrator profile, open the prepared Grade register URL and show HTTP 403. | The Administrator receives a 403 when opening the grade register. | Unauthorized operation 3 of 3 · Administrator opens the grade register (T17) |
| 4:00–4:30 | C | In the signed-out login profile, type `' OR '1'='1' --` into **Username**, enter a masked demo password, submit, and show the generic error. | The SQL injection test leaves the browser signed out and shows the generic login error. | SQL injection test · literal login input (T18/T54) |
| 4:30–5:15 | C | In the signed-in Student profile, open **Update contact information**, type `<script>alert(1)</script>` into **Address**, save, and refresh the profile to show the text. | The saved address displays the literal script text and no alert appears. | Input-validation test · stored script renders as text (T19/T56) |
| 5:15–6:30 | C | In the Auditor profile, open **Audit history**, filter **Event** to **Grade updated**, then reset **Event** to **All events** and filter **Result** to **Denied**. Match the three denials by role and time, then open one denial's detail and point out its UTC time, actor, role, target and reason. | Audit history records the Lecturer's update and the three denials, and the event detail shows who acted, when, on what target and why the request was denied. | Audit-log inspection · grade update, denials and event detail (T14, T20) |
| 6:30–6:50 | A | Give the contribution statement in your own words. | [member writes] | Individual contribution · A (20 seconds) |
| 6:50–7:10 | B | Give the contribution statement in your own words. | [member writes] | Individual contribution · B (20 seconds) |
| 7:10–7:30 | C | Give the contribution statement in your own words. | [member writes] | Individual contribution · C (20 seconds) |

## Pre-recording checklist

- [ ] Start a fresh synthetic demo with `python scripts/run_demo.py start` and confirm it is healthy. Use a fresh Compose project if the default project contains rehearsal data.
- [ ] Prepare separate browser profiles for Student, Lecturer, Registrar, Administrator and Auditor, plus a signed-out profile for the login failures. Sign in to the four non-Student roles and complete any required factor prompts before capture.
- [ ] Rehearse the T07 and T17 URLs and the T13 submission with the Registrar's valid session and CSRF protection. Show the HTTP statuses without opening request headers or token fields on screen.
- [ ] Keep passwords masked and enter any authenticator codes off camera. Keep all credentials and session material out of the capture.
- [ ] Set the capture resolution to 1920 × 1080 and verify that form labels, response statuses and audit details are legible in playback.
- [ ] Check microphone levels for A, B and C, then review a short test recording.
- [ ] Replace the group introduction's **PENDING** details with verified information. Each member's contribution wording is **PENDING** until they write it.
- [ ] Rehearse against the 7:30 budget and confirm the finished video is at most 8:00.
- [ ] After upload, verify playback with the instructor's access level before pasting the link into [demo-video-link.txt](../demo-video-link.txt). Link status is **PENDING** until verified.
