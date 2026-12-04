# U7 local verification record

Run date 2026-12-05. The assignment source was the eight-page PDF supplied by the user. Its SHA-256 was `2dc92d519875e9dd6a96245f3cb37994facdb459ce7fa8e88a0e33ce7afd7acd`. The original PDF is outside the review archive.

The first extracted source snapshot started successfully. Its fresh PostgreSQL test cluster exposed an assumed prerequisite in E-ID-10. At that point 88 tests passed and one failed because `urs_app` did not exist. The fix shares the original test-role fixture with the recovery test. The authorization assertion remains the same. [Initial result](clean-first-failure.txt) · [Focused fresh-role retest](clean-fixture-retest.txt)

After the fix, extracted review source in a new directory was used to generate a new configuration and start an independent Compose stack. PostgreSQL confirmed the runtime test role did not pre-exist before pytest. The documented Compose test service passed 89/89, including all 53 original IDs. The five-role Chromium smoke passed through the normal web service and its runtime connection. A second fresh profile built from the extracted source reached local HTTPS readiness, passed the certificate check and showed no pending migrations. [Clean tests](clean-docker-pytest.txt) · [Browser flow](clean-browser-smoke.txt) · [HTTPS check](clean-staging-https.txt)

An independent native Windows/Edge run also passed 89/89. [Console](native-pytest.txt) · [JUnit](native-junit.xml)

The report was regenerated from the editable source and inspected page-by-page as rendered A4 images. Text bounds and sequential page numbers were checked on all eight pages. PDFium independently rendered the same eight pages. [Page overview](report-pages.png)

The final local review ZIP uses a neutral top-level directory. Runtime, test and configuration files are compared by SHA-256 against the clean tested source. The archive check also covers ZIP integrity, evidence links, the required technical paths, and the absence of private local files and known fixture credentials. The exact final archive digest is recorded beside the ZIP in the workspace output directory.
