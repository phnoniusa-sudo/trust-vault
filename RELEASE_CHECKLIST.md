# Trust Vault Production Release Checklist

Every box below must be verified and checked before a production release may be published.

- [ ] All CI jobs green (test, secrets, schema, flutter-build, attest)
- [ ] No open critical AuditChain alerts
- [ ] Secrets scan passed (`backend/secrets_check.py` & `backend/attestation_verify.py`)
- [ ] `openapi.json` snapshot current (`backend/schema_check.py`)
- [ ] Alembic database migrations applied and verified hash-identical
- [ ] Uptime monitor green for 24 hours prior
- [ ] Explicit written owner approval recorded before publishing

## Release blocker review

The seven checkbox lines above are unchanged and remain unchecked. This table records the current blocker for each item. No box was checked.

| Item | Current blocker status | Notes |
|---|---|---|
| All CI jobs green (test, secrets, schema, flutter-build, attest) | Blocked. The project is not a Git repository, and no GitHub Actions run exists for a release branch. Local pytest passed 44 tests and local Flutter tests passed 13 tests on 2026-12-19. | Unblocked when the repository is on a release branch and the CI jobs test, secrets, schema, flutter-build, and attest all finish green there. |
| No open critical AuditChain alerts | Blocked for release evidence. No persistent release database is present in this tree, so an open-alert review of a release database has not been recorded. | Unblocked by reviewing the release AuditChain database and recording that it has no open critical alerts. |
| Secrets scan passed (`backend/secrets_check.py` & `backend/attestation_verify.py`) | Locally passed on 2026-12-19: secrets_check reported 0 hardcoded secrets and attestation_verify reported 0 private-key leakage findings. Not recorded on a release branch, because no Git repository or release branch exists. The box stays unchecked. | Unblocked by running both scans on the release branch and recording a clean result there. |
| `openapi.json` snapshot current (`backend/schema_check.py`) | Locally passed on 2026-12-19: schema_check reported that openapi.json matches the live FastAPI schema. The box stays unchecked because release sign-off has not been recorded. | Unblocked by recording the passing schema_check result as release evidence. |
| Alembic database migrations applied and verified hash-identical | Blocked for release. Migration files `0001_initial_auditchain.py` and `0002_add_environment_index.py` exist, and the local rollback-and-reapply test passed. No release database has had those migrations applied. | Unblocked by applying the Alembic migrations to the release database and verifying the AuditChain remains hash-identical. |
| Uptime monitor green for 24 hours prior | Blocked. The local `/health` check exists, but the external uptime monitor and its alerts are held. No 24-hour green window has been observed. | Unblocked only after written owner approval to enable the external monitor, followed by 24 hours of green status. |
| Explicit written owner approval recorded before publishing | Blocked. No written owner approval to publish a release is recorded. | Unblocked only by explicit written approval from the owner, recorded before any release is published. |
