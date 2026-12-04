# Final security review

Likelihood and impact are rated Low, Medium, or High. Two High scores yield Critical. High paired with Medium or Medium paired with Medium yields High. High paired with Low or Medium paired with Low yields Medium. Two Low scores yield Low. Likelihood assumes a typical institutional deployment. The verified application was tested only on localhost.

| Remaining limitation | Likelihood | Impact | Risk | Recommended improvement | Implemented |
|---|---|---|---|---|---|
| Username/password sign-in lacks MFA | Medium | High | High | Add phishing-resistant verification for privileged roles and test account recovery | No |
| Sign-in lacks request throttling | High | Medium | High | Add bounded throttling and operational alerts at the gateway, with availability testing | No |
| Database owner can alter audit history; the runtime can append events | Low | High | Medium | Export to independently controlled append-only storage and verify integrity | No |
| Administrator may assign privileged roles to other accounts | Medium | High | High | Require independent approval for high-risk grants and verify alerts and revocation | No. Self-management restriction and audit are implemented. |
| The tested demo uses loopback HTTP | Low | High | Medium | Use an HTTPS deployment with secure cookies, host validation and a controlled proxy | Secure cookie defaults exist. TLS deployment verification is pending. |
| Backup and restore process has not been exercised | Medium | High | High | Apply encryption and access restrictions, then rehearse a verified restore | No |
