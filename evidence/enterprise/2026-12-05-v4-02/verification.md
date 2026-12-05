# V4-02 shared workspace verification

Date 2026-12-05. Working tree on `upgrade/urs-enterprise`, base `43ac059`. No schema, grants or permission policy changes. Same-origin scripts are explicitly allowed in CSP to run one local enhancement asset. Inline script and remote origins remain disallowed.

- Windows/Edge passed 139/139 in 75.68 s and Compose/Chromium passed 139/139 in 57.81 s. The first native run passed all 134 historical cases and failed five new cases because the exact locator did not include the colon in the real Django password label. Corrected the locator and retained the new keyboard and password-manager assertions. Three existing browser journeys now open the new mobile menu before making their original navigation assertions.
- Edge rendered 167 actual screen/viewport pairs at 320, 390, 768 and 1440, with zero whole-page overflow, page errors or external requests. New cases cover Tab and Enter on the menu, focus in the drawer, Escape with focus return, active role scope, show/hide password and no-JavaScript sign-in/navigation.
- Browser review fixed a split Student ID table header and moved the password visibility control alongside the field. The final captures show the corrected screens and focused validation.

[Desktop sign-in](ui/signin-1440.png) · [Mobile sign-in](ui/signin-390.png) · [320 px drawer](ui/workspace-drawer-320.png) · [Tablet drawer](ui/workspace-drawer-768.png) · [Grade validation](ui/grade-error-390.png) · [404](ui/not-found-390.png) · [Mobile worklist](ui/student-records-390.png)
