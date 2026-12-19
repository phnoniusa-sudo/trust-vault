# SOC 2 Type I Roadmap

## Covered Controls (5/8)
- **CTRL-01**: Written Information Security Policy — Covered (compliance/policies/security-policy.md (baseline drafted 2026-12-19))
- **CTRL-03**: Change Management via CI/CD — Covered (.github/workflows/ci.yml with attestation_verify.py & flutter-build)
- **CTRL-06**: Third-Party Vendor List with SOC 2 Status — Covered (MoonPay, Brevo, GitHub, Oracle Cloud tracked with SOC 2 status)
- **CTRL-07**: Penetration Test Evidence from Existing Scanner — Covered (scripts/attestation_verify.py + PolicyEngine MITRE ATT&CK test suite)
- **CTRL-08**: Metrics & Monitoring Dashboards — Covered (dashboards/reputation_dashboard.py & /v1/compliance/status live metrics)

## Pending Controls (3/8)
- **CTRL-02**: Mandatory SSO with Failed-Login Logging — Pending (AuditChain schema ready for auth_failed_login events)
- **CTRL-04**: Oracle Cloud Daily Backups & Monthly Restore Tests — Pending (Backup runbook documented locally (no Oracle Cloud resource altered))
- **CTRL-05**: Internal Security Training Documentation — Pending (Annual onboarding security curriculum outline prepared)
