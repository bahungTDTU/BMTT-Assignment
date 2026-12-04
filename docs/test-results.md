# Security test results

53 collected, 53 PASS, 0 FAIL, 0 NOT RUN.

See [scope and preconditions](test-plan.md) and the [console output](../evidence/test-results/pytest.txt). Rows report the assertions actually executed.

| ID | Preconditions | Actor / role | Request / action | Expected result | Actual result | Status | Evidence |
|---|---|---|---|---|---|---|---|
| T01 | Enabled account | S1 / Student | Submit correct credentials, GET profile | Sign-in succeeds, Student role and success audit | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T02 | Enabled account | S1 / Student | Submit incorrect password | HTTP 400, generic message, no authentication | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T03 | Disabled account | Disabled account | Correct credentials | HTTP 400, generic message, no authentication | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T04 | Authenticated server session | S1 / Student | POST logout, inspect prior session row and GET profile | Session row removed and protected view redirects | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T05 | Two new accounts | Test setup | Verify saved credential representation | Salted Argon2id, verifies through Django, hashes differ | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T06 | S1 owns a grade | S1 / Student | GET own enrollment page | HTTP 200, includes own grade only | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T07 | S2 owns a different record | S1 / Student | GET S2 grade detail | HTTP 404, no disclosure, audit denial | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T08 | S1 signed in | S1 / Student | POST score to grade edit | HTTP 403, stored grade unchanged, audit denial | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T09 | L1 assigned C1 | L1 / Lecturer | GET C1 and C2 rosters | C1 HTTP 200 with its enrollment roster, C2 HTTP 404 | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T10 | Existing C1 grade | L1 / Lecturer | POST valid grade | HTTP 302, score and updater persisted, success event | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T11 | Existing C2 grade | L1 / Lecturer | POST score to C2 grade | HTTP 404, grade unchanged and denial recorded | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T12 | Unused S1/C3 pair | R1 / Registrar | Submit enrollment form | HTTP 302 and active enrollment persisted | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T13 | Existing grade | R1 / Registrar | POST score to grade edit | HTTP 403 and grade unchanged | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T14 | Audit rows exist | A1 / Auditor | GET audit and policy views | HTTP 200, safe event fields and no audit write form | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T15 | Existing student | A1 / Auditor | POST changed student data | HTTP 403 and student unchanged | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T16 | Second account exists | ADM / Administrator | Assign role to another account | HTTP 302, membership and event persisted | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T17 | ADM has one role | ADM / Administrator | GET registrar grade and student lists | HTTP 403 and no academic disclosure | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T18 | Literal username with an apostrophe | Anonymous | Submit quoted text through login | HTTP 400, generic error, no DB change or authentication | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T19 | Own contact field | S1 / Student | Save harmless HTML-shaped text and reload in a browser | Stored value displays literally, no introduced element, CSP header present | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T20 | Authenticated and valid CSRF | S1 / Student | POST role-prohibited grade change | Denial persisted with UTC, actor, target, role and reason | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T21 | Assigned active grade | L1 / Lecturer, test DB | Submit invalid scores and check DB range constraint | Bad inputs return HTTP 400 and DB rejects out-of-range score | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T22 | Live PostgreSQL runtime identity | urs_app | Insert/read audit row and inspect audit grants | Row readable, UPDATE, DELETE and TRUNCATE absent | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T23 | ADM and L1 roles on M1 | M1 / dual role | Select each active role and run role-scoped operations | Only chosen role is permitted and C2 grades stay out of scope | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T24 | L1 session is open | ADM and L1 | Remove membership, then GET lecturer page | Next request returns HTTP 403 | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T25 | Assigned grade | L1 / Lecturer | POST without CSRF, then with valid token | First HTTP 403 and no change, second succeeds | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T26 | S1 session is open | ADM and S1 | Disable S1, then GET profile and retry login | Existing session redirected and sign-in rejected | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T27 | ADM is signed in | ADM / Administrator | Try self-assignment and self-disable | HTTP 403 and account/membership unchanged | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T28 | Unassigned or withdrawn enrollment | L1 / Lecturer | POST new grade | HTTP 404, no new record and existing grade unchanged | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T29 | Own contact form | S1 / Student | Include unauthorized account/program fields | HTTP 400 and protected fields unchanged | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T30 | Enabled, disabled and missing identities | Anonymous | Compare three failure conditions | Same status and generic message without username echoes | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T31 | Signed-in administrator | ADM / Administrator | Create account, assign/remove role, disable, sign out | All lifecycle event types recorded | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T32 | DEBUG=False | L1 / Lecturer | Request missing route, invalid form and simulated internal error | Safe HTTP 404, 400 and 500 body | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T33 | Live PostgreSQL runtime identity | urs_app | Inspect role properties, owner, schema and column grants | Runtime has scoped grants and no owner, schema or role administration | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T34 | Unique synthetic secrets | L1 / Lecturer | Sign in, save grade and sign out; inspect rows | Password/session identifiers absent | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T35 | Grade-free C1 enrollment | L1 and R1 | Create grade and view registrar register | Grade and event persisted, registrar can read | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T36 | Existing audit rows | S1 and A1 | Student GET, Auditor POST on log route | HTTP 403/405 and prior audit rows unchanged | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T37 | Two different students | S1 / Student | Change own contact and submit against S2 | Own update allowed; S2 gets HTTP 404 and is unchanged | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T38 | Anonymous session already exists | S1 / Student | Sign in and GET logout | Prior session row removed and GET sign-out unsupported | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T39 | Simulated audit storage error | L1 / Lecturer | Submit a valid grade change while audit fails | Generic HTTP 500 and original score retained | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T40 | S1 has only Student role | S1 / Student | Evaluate unknown action and select unassigned role | Default deny and current role retained | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T41 | Eligible account without a profile | R1 / Registrar | Create profile and change academic program | Selector excludes ineligible account, validated link and edit persist | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T42 | Active enrollment with grade | R1, L1, S1 | Withdraw enrollment, attempt grade change, read student history | Grade write denied, withdrawn status and previous score visible | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T43 | Existing audit rows | A1 / Auditor | Filter by event/result, submit invalid filter | Valid filtered response and HTTP 400 for invalid filter | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T44 | Low identity quota configured for the fixture | Anonymous | Submit below and above quota for known and unknown usernames | Generic HTTP 429 and Retry-After at the limit; anonymous audit event | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T45 | Low source quota and deterministic clock | Anonymous, trusted operator | Exercise fixed window rollover and prune expired quota rows | Source cap enforced, fresh window allows login, old buckets removed | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T46 | Two authenticated sessions | S1 / Student | Change password with the current password | New hash and audit event; active session rotates and other session loses access | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T47 | Existing valid password | S1 / Student | Submit wrong old password and unchanged new password | HTTP 400 for both, password and audit history unchanged | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T48 | Active session left open | ADM and S1 | Disable and re-enable S1 before its next request | Old session rejected, fresh authentication works | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T49 | Disabled account | R1 / Registrar | Submit account re-enable form | HTTP 403 and account stays disabled | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T50 | Session loaded before account epoch changed | S1 / Student | Validate the authenticated write after taking the current account lock | Stale session cleared before a write can execute | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T51 | Two courses and corresponding grades | R1 and L1 | Filter grade register and roster, send oversized search value | Results remain inside role scope and oversized text yields HTTP 400 | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T52 | Runtime PostgreSQL connection | urs_app | Inspect quota and account epoch privileges | Runtime can write counters and epoch only within granted columns, cleanup remains trusted | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |
| T53 | Seeded accounts with different roles | Trusted operator and L1/L2 | Provision course, assign L1, refuse Student and remove L1's assignment | The course is visible to the assigned lecturer only while the teaching assignment exists | Expected checks passed | PASS | [JUnit](../evidence/test-results/junit.xml) |

T18 and T19 results cover the safe input variants in the test plan. The assignment's literal injection-string and executable script inputs remain unexecuted.
