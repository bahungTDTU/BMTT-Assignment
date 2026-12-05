# Demonstration outline

The assignment permits a recording up to eight minutes. The outline ends at 7:55. Use isolated synthetic demo accounts and a disposable database. Record in separate browser sessions for each role. Exact test names and results are linked in the [test plan](test-plan.md) and [R2 evidence](../evidence/enterprise/2026-12-05-v3-r2/verification.md).

| Time | Action and expected result |
|---|---|
| 0:00–0:40 | Introduce the group, the University Records System and its five roles. Open the system diagram and point to the two demo services and separate HTTPS staging proxy. |
| 0:40–1:40 | Sign in as an already enrolled synthetic Student. Show that the workspace appears after a factor challenge. Use a private authenticator display. Open the private transcript, then sign out. |
| 1:40–2:40 | In the Lecturer session, open the assigned IS101 roster. Save a valid grade and open its revision history. |
| 2:40–4:20 | Demonstrate three scope denials with prepared synthetic cases. Student access to another record returns HTTP 404 (T07), Registrar grade submission returns HTTP 403 (T13) and Administrator grade-register access returns HTTP 403 (T17). Show unchanged grades after the denied write. |
| 4:20–5:10 | Submit grade 11 and show the allowed range message and T21 result. Show the T18 defensive test result for parameter binding and its recorded literal scenario limit. |
| 5:10–6:15 | In the Auditor session, filter for the permitted grade update and a denial, then open event detail and Security activity. Show the independent checkpoint verification result for its covered rows. |
| 6:15–7:05 | Show Student session revocation or the Registrar's bounded enrollment preview and the Student's own transcript CSV. Show the 134-case result summary if time permits. |
| 7:05–7:55 | A, B and C each describe their genuine contribution and the team concludes with a remaining risk. |

Keep passwords, active session material, authenticator setup keys, one-time codes, private dumps and real records out of the capture. Confirm the final runtime and link permissions with a permitted viewer before recording the link in [demo-video-link.txt](../demo-video-link.txt).
