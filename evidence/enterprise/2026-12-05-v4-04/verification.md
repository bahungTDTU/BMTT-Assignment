# V4-04 Lecturer verification

Date 2026-12-05. Working tree based on `43ac059`. Assigned offerings show each offering's active roster count. Grade entry displays the current grade/revision and an explicit return. An authorized stale submission returns HTTP 409 with a safe GET link to review the current grade. The existing scoped lock, revision and audit behavior remains in force.

- 71 focused native cases passed in 22.53 s, including concurrent revision, withdrawal, scope, export and unchanged grade on denial. Seven directly affected tests passed on the final status-label correction.
- 85 Edge screen/viewport observations at 1440 and 390 had zero whole-page overflow, page errors or external requests. An actual two-browser grading walkthrough saved 8.50 and rejected the stale 9.00 with HTTP 409. The recovery action reopened 8.50. The focused PostgreSQL test confirmed the stale denial event.
- The initial phone capture wrapped the Withdrawn label mid-word. Text chips keep the status together. The final narrow rerun covered 42 screen/viewport pairs. Dense column priorities and scroll cues remain a V4-07 cross-role pass.

[Lecturer workspace](ui/lecturer-overview-1440.png) · [Assigned list](ui/assigned-courses-1440.png) · [Grade editor](ui/grade-edit-1440.png) · [Mobile conflict](ui/grade-conflict-390.png) · [Grade history](ui/grade-history-390.png) · [Mobile roster](ui/roster-390.png)
