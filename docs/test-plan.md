# Security test plan

Run against a disposable PostgreSQL test database. S1/S2 are two students, L1 teaches C1, L2 teaches C2, R1 is Registrar, A1 is Auditor and ADM is Administrator. M1 has Administrator and Lecturer roles with an assignment to C1. The fixture includes an active grade in each course, a grade-free enrollment and a third course. Write-denial tests use a valid CSRF token unless testing the token control itself.

| ID | Preconditions | Actor / role | Request or action | Expected result |
|---|---|---|---|---|
| T01 | Enabled account | S1 / Student | Submit correct credentials, GET profile | Sign-in succeeds, Student role and success audit |
| T02 | Enabled account | S1 / Student | Submit incorrect password | HTTP 400, generic message, no authentication |
| T03 | Disabled account | Disabled account | Correct credentials | HTTP 400, generic message, no authentication |
| T04 | Authenticated server session | S1 / Student | POST logout, inspect prior session row and GET profile | Session row removed and protected view redirects |
| T05 | Two new accounts | Test setup | Verify saved credential representation | Salted Argon2id, verifies through Django, hashes differ |
| T06 | S1 owns a grade | S1 / Student | GET own enrollment page | HTTP 200, includes own grade only |
| T07 | S2 owns a different record | S1 / Student | GET S2 grade detail | HTTP 404, no disclosure, audit denial |
| T08 | S1 signed in | S1 / Student | POST score to grade edit | HTTP 403, stored grade unchanged, audit denial |
| T09 | L1 assigned C1 | L1 / Lecturer | GET C1 and C2 rosters | C1 HTTP 200 with its enrollment roster, C2 HTTP 404 |
| T10 | Existing C1 grade | L1 / Lecturer | POST valid grade | HTTP 302, score and updater persisted, success event |
| T11 | Existing C2 grade | L1 / Lecturer | POST score to C2 grade | HTTP 404, grade unchanged and denial recorded |
| T12 | Unused S1/C3 pair | R1 / Registrar | Submit enrollment form | HTTP 302 and active enrollment persisted |
| T13 | Existing grade | R1 / Registrar | POST score to grade edit | HTTP 403 and grade unchanged |
| T14 | Audit rows exist | A1 / Auditor | GET audit and policy views | HTTP 200, safe event fields and no audit write form |
| T15 | Existing student | A1 / Auditor | POST changed student data | HTTP 403 and student unchanged |
| T16 | Second account exists | ADM / Administrator | Assign role to another account | HTTP 302, membership and event persisted |
| T17 | ADM has one role | ADM / Administrator | GET registrar grade and student lists | HTTP 403 and no academic disclosure |
| T18 | Literal username with an apostrophe | Anonymous | Submit quoted text through login | HTTP 400, generic error, no DB change or authentication |
| T19 | Own contact field | S1 / Student | Save harmless HTML-shaped text and reload in a browser | Stored value displays literally, no introduced element, CSP header present |
| T20 | Authenticated and valid CSRF | S1 / Student | POST role-prohibited grade change | Denial persisted with UTC, actor, target, role and reason |
| T21 | Assigned active grade | L1 / Lecturer, test DB | Submit invalid scores and check DB range constraint | Bad inputs return HTTP 400 and DB rejects out-of-range score |
| T22 | Live PostgreSQL runtime identity | urs_app | Insert/read audit row and inspect audit grants | Row readable, UPDATE, DELETE and TRUNCATE absent |
| T23 | ADM and L1 roles on M1 | M1 / dual role | Select each active role and run role-scoped operations | Only chosen role is permitted and C2 grades stay out of scope |
| T24 | L1 session is open | ADM and L1 | Remove membership, then GET lecturer page | Next request returns HTTP 403 |
| T25 | Assigned grade | L1 / Lecturer | POST without CSRF, then with valid token | First HTTP 403 and no change, second succeeds |
| T26 | S1 session is open | ADM and S1 | Disable S1, then GET profile and retry login | Existing session redirected and sign-in rejected |
| T27 | ADM is signed in | ADM / Administrator | Try self-assignment and self-disable | HTTP 403 and account/membership unchanged |
| T28 | Unassigned or withdrawn enrollment | L1 / Lecturer | POST new grade | HTTP 404, no new record and existing grade unchanged |
| T29 | Own contact form | S1 / Student | Include unauthorized account/program fields | HTTP 400 and protected fields unchanged |
| T30 | Enabled, disabled and missing identities | Anonymous | Compare three failure conditions | Same status and generic message without username echoes |
| T31 | Signed-in administrator | ADM / Administrator | Create account, assign/remove role, disable, sign out | All lifecycle event types recorded |
| T32 | DEBUG=False | L1 / Lecturer | Request missing route, invalid form and simulated internal error | Safe HTTP 404, 400 and 500 body |
| T33 | Live PostgreSQL runtime identity | urs_app | Inspect role properties, owner, schema and column grants | Runtime has scoped grants and no owner, schema or role administration |
| T34 | Unique synthetic secrets | L1 / Lecturer | Sign in, save grade and sign out; inspect rows | Password/session identifiers absent |
| T35 | Grade-free C1 enrollment | L1 and R1 | Create grade and view registrar register | Grade and event persisted, registrar can read |
| T36 | Existing audit rows | S1 and A1 | Student GET, Auditor POST on log route | HTTP 403/405 and prior audit rows unchanged |
| T37 | Two different students | S1 / Student | Change own contact and submit against S2 | Own update allowed; S2 gets HTTP 404 and is unchanged |
| T38 | Anonymous session already exists | S1 / Student | Sign in and GET logout | Prior session row removed and GET sign-out unsupported |
| T39 | Simulated audit storage error | L1 / Lecturer | Submit a valid grade change while audit fails | Generic HTTP 500 and original score retained |
| T40 | S1 has only Student role | S1 / Student | Evaluate unknown action and select unassigned role | Default deny and current role retained |
| T41 | Eligible account without a profile | R1 / Registrar | Create profile and change academic program | Selector excludes ineligible account, validated link and edit persist |
| T42 | Active enrollment with grade | R1, L1, S1 | Withdraw enrollment, attempt grade change, read student history | Grade write denied, withdrawn status and previous score visible |
| T43 | Existing audit rows | A1 / Auditor | Filter by event/result, submit invalid filter | Valid filtered response and HTTP 400 for invalid filter |
| T44 | Low identity quota configured for the fixture | Anonymous | Submit below and above quota for known and unknown usernames | Generic HTTP 429 and Retry-After at the limit; anonymous audit event |
| T45 | Low source quota and deterministic clock | Anonymous, trusted operator | Exercise fixed window rollover and prune expired quota rows | Source cap enforced, fresh window allows login, old buckets removed |
| T46 | Two authenticated sessions | S1 / Student | Change password with the current password | New hash and audit event; active session rotates and other session loses access |
| T47 | Existing valid password | S1 / Student | Submit wrong old password and unchanged new password | HTTP 400 for both, password and audit history unchanged |
| T48 | Active session left open | ADM and S1 | Disable and re-enable S1 before its next request | Old session rejected, fresh authentication works |
| T49 | Disabled account | R1 / Registrar | Submit account re-enable form | HTTP 403 and account stays disabled |
| T50 | Session loaded before account epoch changed | S1 / Student | Validate the authenticated write after taking the current account lock | Stale session cleared before a write can execute |
| T51 | Two courses and corresponding grades | R1 and L1 | Filter grade register and roster, send oversized search value | Results remain inside role scope and oversized text yields HTTP 400 |
| T52 | Runtime PostgreSQL connection | urs_app | Inspect quota and account epoch privileges | Runtime can write counters and epoch only within granted columns, cleanup remains trusted |
| T53 | Seeded accounts with different roles | Trusted operator and L1/L2 | Provision course, assign L1, refuse Student and remove L1's assignment | The course is visible to the assigned lecturer only while the teaching assignment exists |
| T54 | Synthetic accounts in PostgreSQL | Anonymous | Submit literal SQL injection strings in login fields | Generic HTTP 400, no session or database error, accounts and table intact, failures audited |
| T55 | Distinct synthetic student and account records with assigned role scope | Registrar, Lecturer, Administrator | Search the student list, assigned roster and account list with literal SQL injection strings | HTTP 200 with no matching rows or out-of-scope disclosure |
| T56 | Synthetic student and assigned course in Chromium | Student, Registrar, Lecturer | Store literal script and event-handler inputs in Student address and Registrar full name, then open the profile, student list, record and roster | Text renders literally, no script dialog or element created from the input, CSP header present |
| T57 | Stored synthetic address and full name contain literal script or event-handler input | Student, Registrar, Lecturer | Inspect server HTML for the profile, student list, record and roster | HTML encodes the stored input |

T01–T53 record the original tests. T54 and T55 verify literal T18 coverage. T56 and T57 verify literal T19 coverage. All four passed in the final run. [Final verification](../evidence/final/2026-12-05/verification.md)

R1 added the following checks in [test_v3_assignment.py](../tests/test_v3_assignment.py), with actual outcomes and scenario-match status in [R1 evidence](../evidence/enterprise/README.md#v3-r1). T22 and T33 use PostgreSQL privilege metadata to verify disallowed operations.

| ID | Preconditions and actor | Action | Expected result |
|---|---|---|---|
| E3-ASG-04 | Signed-in synthetic Student, then a separate in-process test client | Log out using the real form contract. Present the former session identifier with a protected GET and CSRF-valid contact POST. Sign in again with fresh credentials. | Both requests redirect to login, neither authenticates, the prior session row is absent, the profile and write audit remain unchanged and fresh login succeeds. |
| E3-ASG-18 | Anonymous client and real PostgreSQL ORM | Submit benign quoted text as a username, observe the query bindings transiently and then sign in as a valid Student. | Query receives bound data, response is a generic HTTP 400, no unauthorized session or account change occurs, and valid login works. |
| E3-ASG-19 | Synthetic Student and Registrar in isolated browser contexts | Save a normal address and then inert markup-shaped address text through the contact form. Reopen the profile and inspect both edit forms. | Original text persists. Profile HTML and edit-form HTML contain encoded text, which creates no elements from the input. |

E3-ASG-04 verifies the mandatory T04 scenario.

The separate Compose browser acceptance run uses a fresh synthetic account and all five role workspaces from account creation through withdrawal, credential rotation, disable/re-enable, active-role switching and audit inspection. It also checks the login screen at 375 pixels.

The [U6 regression evidence](../evidence/enterprise/README.md#u6) covers the original suite, enterprise tests, selected accessibility and staging workload. The [assignment test comparison](traceability.md#mandatory-test-comparison) maps the mandatory scenarios to the executed cases.
