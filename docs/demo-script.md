# Demonstration outline

Plan for seven minutes and thirty seconds using a fresh synthetic demo. Verify each speaker's name and actual individual work. Enter the local demo password off camera and keep session identifiers and environment files outside the recording.

Before recording, start the demo with `python scripts/run_demo.py start` using a prepared environment. Confirm `db` and `web` are healthy with `python scripts/run_demo.py status`. See the [demo instructions](../README.md#run-the-demo) for a separate project and environment file.

| Time | Segment |
|---|---|
| 0:00–0:40 | Introduce the University Records System and name its five roles. |
| 0:40–1:20 | Sign in as Student, show the personal workspace and private transcript, then sign out. |
| 1:20–2:15 | As Lecturer, open the assigned IS101 roster and save a grade using the normal edit form. Show the result and grade history. |
| 2:15–3:45 | Use synthetic fixtures to show three scope failures. Show the Student foreign-record 404 from T07, the Registrar denial from T13 and the Administrator grade-register 403 from T17. Point to the corresponding test and explain how denied writes preserve data. |
| 3:45–4:35 | Show the score validation message for 11 and the T21 server-side range check. |
| 4:35–5:40 | As Security Auditor, filter for the grade change and a denial. Open event detail and show that the view contains metadata. |
| 5:40–6:25 | Show the test summary and runtime privilege evidence. |
| 6:25–7:30 | A, B and C describe their genuine work and one remaining risk. |

After recording, verify the video measures no more than eight minutes and confirm the link opens for the intended viewer. Replace the pending entry in `demo-video-link.txt` only with the verified recording.
