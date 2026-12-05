# URS design system

This light workspace uses local system typography, a warm navy navigation column, indigo primary actions and neutral work surfaces. The hierarchy puts the role, page title and current task before metrics and metadata. Account and domain navigation come from the existing session and policy.

| Layer in `source/static/urs.css` | Contract |
|---|---|
| Tokens | Semantic canvas, surface, ink, muted text, border, control, focus and status counterparts. 4 px base rhythm, 10/14 px corners and a small surface shadow. |
| Reset | One heading hierarchy, visible keyboard focus, local Segoe UI or system fallback, no remote fonts. |
| Layout | 248 px desktop sidebar and 64 px minimum header. Widths below 992 px adapt to page-width navigation. Main content has fluid insets. |
| Components | Forms use Django label, help, error and required semantics. Links are navigation and POST controls submit real changes. Tables use semantic headers and bounded scroll regions. |
| Pages | Domain-only variations for sign-in, profile, grouped transcript and policy. Print hides shell navigation and retains academic content. |

Use one primary action per context. Show the active role without merging permissions. Use real count and expiry values, safe persistent feedback, clear focused controls and true empty/no-match states. Keep critical table actions accessible below 390 px. Default controls aim for 44 px height and compact row actions remain at least 28 px tall.

The initial V4-01 slice covers the shared shell, Registrar worklist and editor, empty search and access error. The only style dependency is local CSS. Later screen migrations extend those same classes and templates.
