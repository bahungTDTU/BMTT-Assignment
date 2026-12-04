# Final security review

Likelihood and impact are rated Low, Medium, or High. Two High scores yield Critical. High paired with Medium or Medium paired with Medium yields High. High paired with Low or Medium paired with Low yields Medium. Two Low scores yield Low. Likelihood assumes a typical institutional deployment. The verified application was tested only on localhost.

| Remaining limitation | Likelihood | Impact | Risk | Recommended improvement | Implemented |
|---|---|---|---|---|---|
| Username/password sign-in lacks MFA | Medium | High | High | Add phishing-resistant verification for privileged roles and test account recovery | No |
| Source-based limits share quota behind the same network address and are less effective against distributed attempts | Medium | Medium | High | Add trusted gateway controls and operational alerts for the intended deployment | Local fixed-window limits implemented; deployment controls pending |
| Database owner can alter audit history; the runtime can append events | Low | High | Medium | Export to independently controlled append-only storage and verify integrity | No |
| Administrator may assign privileged roles to other accounts | Medium | High | High | Require independent approval for high-risk grants and verify alerts and revocation | No. Self-management restriction and audit are implemented. |
| The tested demo uses loopback HTTP | Low | High | Medium | Use an HTTPS deployment with secure cookies, host validation and a controlled proxy | Secure cookie defaults exist. TLS deployment verification is pending. |
| Backup and restore process has not been exercised | Medium | High | High | Apply encryption and access restrictions, then rehearse a verified restore | No |
