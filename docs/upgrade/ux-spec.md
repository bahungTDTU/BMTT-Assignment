# Role workspaces

U2 keeps Django templates and local CSS. The persistent Workspace landmark renders the links allowed by the active role. Overview links and destination links have a visible current-page state and carry `aria-current` when the route matches.

| Active role | Navigation | Overview data and scope |
|---|---|---|
| Student | My profile, My enrollments and grades | Active enrollments and recorded grades through the student's linked record |
| Lecturer | Assigned courses and its roster workflows | Assigned course count, active enrolled records and grades still to record within those assignments |
| Registrar | Student records, Enrollments, Grade register | Counts from student and grade selectors. The existing grade register stays read-only. |
| Security Auditor | Audit history, Access-control configuration | Failed sign-ins, denials and role changes in the previous 24 hours, from audit metadata |
| System Administrator | Accounts and roles | Enabled and disabled accounts and membership counts from account metadata |

The shell puts navigation beside the page on desktop and wraps the links above the content on smaller screens. It supports tab navigation without JavaScript. The skip link moves focus to the main landmark. Tables maintain their own labeled scroll region and filtered counts come from the already scoped paginator. Filter reset loads the current route without query parameters.

The palette reuses the application's ink, slate and navy colors. Spacing tokens define compact worklist layout. The selected navigation background uses a light blue tint, with bold text and a semantic current-page marker. A three-pixel focus outline is visible against the canvas.

The U2 gate checks five-role smoke, role switching, scoped data and filtered totals. Playwright verified the skip link, keyboard focus, current-page navigation and reflow at 390 pixels. The sampled Registrar records list fit all columns at this width. Wider tables keep their labeled scroll region. These checks apply to selected aspects of [WCAG 2.2 reflow](https://www.w3.org/TR/WCAG22/#reflow), [bypass blocks](https://www.w3.org/TR/WCAG22/#bypass-blocks) and [visible focus](https://www.w3.org/TR/WCAG22/#focus-visible). [Viewport captures and palette calculations](../../evidence/enterprise/README.md#u2)
