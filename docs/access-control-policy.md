# Access-control policy explanation

**Default deny and least privilege.** Every protected route invokes a named policy action. The policy grants only listed actions and refuses unknown roles or actions. The web process has table and column privileges appropriate to application features, with no owner membership. Course and teaching data are maintained by the trusted setup identity.

**Separation of duties.** The registrar manages records and enrollments and can read the grade register. Grade writes belong to lecturers with the course assignment. The auditor receives read-only audit and policy views. The system administrator provisions accounts and roles and cannot self-manage role membership or disable their own account through the application.

**Role conflicts and multiple roles.** A multi-role account selects one active role through a CSRF-protected POST. The server validates membership, rotates the session key and uses only that role per request. An Administrator/Lecturer account must switch to Lecturer to grade and is still bound to assigned courses. Account disable invalidates earlier sessions even if the administrator later re-enables the account. Write authorization rechecks current session validity after taking the account lock.

**Record-level checks.** Student queries follow the profile's immutable user foreign key. Lecturer queries follow teaching assignment and enrollment. Grade writes resolve the existing or target enrollment on the server, lock it and require active status. Registrar enrollment operations use a unique student/course pair. Scoped misses return a generic 404. A role prohibition returns 403. Protected records remain unchanged on rejection and security events record relevant denials.
