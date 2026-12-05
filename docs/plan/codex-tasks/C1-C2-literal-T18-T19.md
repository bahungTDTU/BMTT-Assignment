# Task C1+C2: Literal T18 (SQL injection) and T19 (stored script) tests

Read `AGENTS.md` first and follow it.

## Context

The assignment's mandatory tests say:
- **T18**: "SQL injection string is entered in login or search". Expected: no unauthorized access and no database error.
- **T19**: "Script input is stored and displayed". Expected: the script does not execute.

At the 2026-12-05 planning baseline, the existing tests used benign inputs. `tests/test_security.py::test_T18_*` uses the username `o'connor`, `tests/test_browser.py::test_T19_*` uses `<strong>`, and `tests/test_v3_assignment.py` uses E3-ASG-18/19. At that point, `docs/traceability.md` marked T18 and T19 as **Partial**. Your job is to add tests that use real attack strings, so both scenarios can be marked fully verified.

Relevant code: `source/urs/views.py` (`sign_in`, `search`, `students`, `roster`, `accounts`), `source/urs/forms.py` (`LoginForm`, `SearchForm` max_length 80, `ContactForm`, `StudentForm`), `source/urs/login_throttle.py`, templates in `source/templates/`, and the fixtures `sample`, `sign` and `post` in `tests/conftest.py`.

## Work

Create `tests/test_assignment_literal.py`. Do not modify existing tests. Use new IDs **T54–T57** so `scripts/summarize_tests.py` (which matches `test_(T\d+)_`) keeps working.

1. **T54: SQL injection at login.** Use the payloads `' OR '1'='1' --`, `admin01'--`, `' OR 1=1;--` and `x'; DROP TABLE urs_user; --`. Submit each one as the username with any password. Also submit `' OR '1'='1` as the password for a real username (`student01`). For every attempt, assert:
   - HTTP 400 with the generic `Invalid username or password.` message.
   - No `_auth_user_id` in the session.
   - The body contains none of `Traceback`, `SQL`, `syntax`, `psycopg`, `ProgrammingError`.
   - `User.objects.count()` is unchanged and the `urs_user` table still exists (query it afterwards).
   - A `LOGIN_FAILURE` audit row exists with reason `INVALID_CREDENTIALS`.
   - A valid login still works afterwards.

   The login throttle allows 8 attempts per source and username and 48 per source in each window. Use the pytest-django `settings` fixture to raise `URS_LOGIN_IDENTITY_LIMIT` and `URS_LOGIN_SOURCE_LIMIT` for this test only, or keep the attempt count below both limits. Do not change the production settings.
2. **T55: SQL injection in search.** Send `q=' OR '1'='1`, `q=%' --` and `q=') OR 1=1 --`. Do this as the Registrar on `/registrar/students/` and `/registrar/enrollments/`, as the Lecturer on the assigned roster, and as the Administrator on `/accounts/users/`. Assert:
   - HTTP 200, with no 500 and no DB error text.
   - No student or account rows appear that the literal search term does not match. For example, `S001` and `S002` must not be listed for `' OR '1'='1`.
   - The Lecturer never sees students outside the assigned course.
3. **T56 (browser, `@pytest.mark.browser` and `@pytest.mark.django_db(transaction=True)`): stored script does not execute.** Follow the pattern in `tests/test_browser.py`. Use the payloads `<script>alert('T19')</script>`, `<img src=x onerror=alert('T19')>` and `"><svg onload=alert('T19')>`. Store them in two ways: the Student saves one in the contact Address, and the Registrar saves one in a student's `full_name` through the edit form (respect `max_length` 100). Then open the Student profile, the Registrar student list and record page, and the Lecturer roster, where `full_name` is shown. Register `page.on("dialog", ...)` before navigating and assert that no dialog ever fired. Assert that no element created from the input exists (`img[src="x"]`, `svg[onload]`, or a `script` element containing the payload), that the visible text equals the payload literally, and that the CSP header is present. If `URS_BROWSER_EVIDENCE_DIR` is set, save screenshots named `T56-*.png`.
4. **T57 (no browser): server-side encoding.** Use the Django test client and the same payloads. Assert that the raw HTML contains `&lt;script&gt;` (or the equivalent escaped form) and never the raw `<script>alert(` or `onerror=alert`. This proves encoding even where Chromium is unavailable.

If any test exposes a real vulnerability, fix the application code properly, add a note to your report, and never relax the assertion.

## Acceptance criteria

- `tests/test_assignment_literal.py` contains T54–T57, and each test has a docstring stating the assignment ID it covers (T18 or T19), preconditions, role, action and expected result.
- All existing tests are untouched.
- The full suite passes with 0 failures and 0 skips (`docker compose -p urs-tests --profile test run --build --rm tests`), and the new cases appear in the output.

## Verification (reviewer reruns this)

```sh
docker compose -p urs-tests --profile test run --build --rm tests python -m pytest -v tests/test_assignment_literal.py -o cache_dir=/tmp/c
docker compose -p urs-tests --profile test run --build --rm tests
docker compose -p urs-tests --profile test down
git diff --stat
```

## Final assignment closure · 2026-12-05

T54–T55 passed for T18 and T56–T57 passed for T19. Both assignment scenarios are Verified. [Final verification](../../../evidence/final/2026-12-05/verification.md)
