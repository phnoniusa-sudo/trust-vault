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
| All CI jobs green (test, secrets, schema, flutter-build, attest) | GitHub Actions evidence is green on commit 0f45407. Jobs test, secrets, schema, flutter-build, and attest all succeeded on the release branch and on main. The box stays unchecked pending owner review. | Passing release run: https://github.com/phnoniusa-sudo/trust-vault/actions/runs/50483034016 . Passing main run: https://github.com/phnoniusa-sudo/trust-vault/actions/runs/50483031846 . Flutter build blocker: the release appbundle job ran `flutter build appbundle --release` in trust_vault_app and uploaded artifact trust-vault-appbundle (44605026 bytes). The macOS IPA job concluded success but produced an xcarchive, not an .ipa, because the build uses --no-codesign, so no IPA artifact was uploaded. Earlier release run https://github.com/phnoniusa-sudo/trust-vault/actions/runs/50481201271 also succeeded for the app shell, before the five named jobs were added. |
| No open critical AuditChain alerts | Blocked for release evidence. No persistent release database is present in this tree, so an open-alert review of a release database has not been recorded. | Unblocked by reviewing the release AuditChain database and recording that it has no open critical alerts. |
| Secrets scan passed (`backend/secrets_check.py` & `backend/attestation_verify.py`) | Clean on the local release branch on 2026-12-19 at 06:17 ET. secrets_check reported 0 hardcoded secrets. attestation_verify reported 0 private-key leakage findings. Evidence: compliance/release_evidence/secrets_scan.txt and compliance/release_evidence/key_leakage_scan.txt. The box stays unchecked. | Local release-branch evidence is recorded. The branch has not been pushed to GitHub. Checking the box still needs owner review. |
| `openapi.json` snapshot current (`backend/schema_check.py`) | Current on the local release branch. schema_check passed on 2026-12-19 at 06:17 ET. Evidence and timestamp: compliance/release_evidence/openapi_snapshot.txt. The box stays unchecked. | Verification timestamp is stored. Checking the box still needs owner review. |
| Alembic database migrations applied and verified hash-identical | Still blocked for Oracle Cloud. No Oracle Cloud release database was provisioned. Migrations 0001 and 0002 were applied to local staging database staging/release/auditchain_release.db, and the hash-identical rollback-and-reapply check passed. Evidence: compliance/release_evidence/alembic_hash_identical_staging.json. The box stays unchecked. | Unblocked by written approval to provision the separate Oracle Cloud release database, then applying the migrations there and repeating the hash-identical check. |
| Uptime monitor green for 24 hours prior | Still blocked. The monitor definition is prepared in compliance/uptime_monitor_config.md and is not enabled. No 24-hour green window exists. The box stays unchecked. | Unblocked only after written owner approval to enable the monitor, followed by 24 hours of green status. |
| Explicit written owner approval recorded before publishing | Still blocked. compliance/release_approval.md is a blank template and is not an approval. The box stays unchecked. | Unblocked only by explicit written approval from the owner, recorded in that template before any release is published. |
