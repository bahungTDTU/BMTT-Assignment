# Final security review

Likelihood and impact are rated Low, Medium, or High for an institutional deployment. The observations come from local synthetic testing, including an isolated HTTPS staging profile. Ratings reflect both the current controls and the use case.

| Remaining limitation | Likelihood | Impact | Risk | Recommended improvement | Implemented |
|---|---|---|---|---|---|
| Username/password sign-in lacks MFA | Medium | High | High | Add phishing-resistant verification for privileged roles and test account recovery | No |
| Source-based limits can share a quota behind a proxy | Medium | Medium | Medium | Add trusted gateway controls and operational alerts for the intended deployment | Local fixed-window limits implemented; deployment controls pending |
| A privileged database owner can alter audit history | Low | High | Medium | Export to independently controlled append-only storage and verify integrity | Runtime protection verified; independent sink pending |
| Administrator may assign privileged roles to other accounts | Medium | High | High | Require independent approval for high-risk grants and verify alerts and revocation | Self-management restriction and audit implemented; second approval pending |
| Public TLS and operational ownership remain open | Medium | High | High | Provision an approved domain, trust chain, monitoring and incident ownership | Loopback TLS, secure cookie flags and proxy behavior verified in U5 |
| Backup retention and disaster recovery are manual and local | Medium | High | High | Add encryption, protected off-host storage and scheduled restore exercises | Isolated PostgreSQL backup, restore and runtime grant checks verified in U5 |

The U5 scan recorded findings in an inherited layer containing `gosu`. The follow-up staging image ships the patched filesystem in one layer. The running image used an unprivileged account, retained the restored database and passed the scoped critical and high Docker Scout scan. [Release verification](../evidence/enterprise/2026-12-05-release/verification.md)

[U5 operational and scanner evidence](../evidence/enterprise/README.md#u5) · [U7 release checklist](upgrade/release-checklist.md)
