# Implementation decisions

| Decision | Basis and status |
|---|---|
| Python 3.12, Django 5.2, PostgreSQL 16 | The working directory and remote had no starter. This implementation uses the proposed stack provisionally. Instructor approval is pending under Task 3. |
| Server-rendered application | One web process, first-party templates and local CSS. Role names, labels and application data are synthetic. |
| Active role per session | The account can hold multiple roles. Each protected request uses one current role validated against database membership. |
| Score and enrollment | One decimal grade from 0.00 to 10.00 per enrollment. Withdrawal retains enrollment and grade history and prevents further lecturer grade writes. |
| Trusted setup | Setup provisions role definitions, courses and teaching assignments. The administrator manages account membership and activation. Registrar profiles link to eligible Student accounts. |
| Submission information | Class, group and student IDs, real contribution records and the demo link are pending team input. |
