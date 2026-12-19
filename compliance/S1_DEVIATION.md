# S1 Deviation Report

Documentation only. Nothing listed here was deleted or moved.

Prompt S1 asked for this scaffold, and for the tree to match it exactly:

- `trust_vault_core/lib/src/` with `solana/`, `evm/`, `bitcoin/`, `post_quantum/`
- `trust_vault_core/test/` with matching test subdirectories
- `backend/` containing `main.py`, `policy_engine.py`, `audit_chain.py`, `detection_gap.py`, `cron_orchestrator.py`, `spam_monitor.py`, `trial_purge.py`, `attestation_verify.py`, `onramp_vendor_check.py`, `secrets_check.py`, `x_transparency_analytics.py`, `linkedin_analytics.py`, `weekly_outreach_report.py`, `onramp_monthly.py`, `geoip.py`, `domain_reputation.py`
- `compliance/` containing `README.md`, `incident_response.md`, `vendors.md`, `access-control-evidence.md`, `strategy_review_template.md`
- `ci.yml` at the repository root
- `VICTORIA_LOG.md`
- `openapi.json`
- `RELEASE_CHECKLIST.md`

The owner instructed on 2026-12-19 at 5:55 AM ET to move the existing code into the S1 layout and keep `VICTORIA_LOG.md`. The S1 paths above are present. The paths below exist outside that original list because completed prompts 1 through 50 added them, or because they are intentional infrastructure. Generated local environments and caches are omitted: `venv/`, `.dart_tool/`, `build/`, `__pycache__/`, and `.pytest_cache/`.

Each justification is either "required by completed prompt N" or "intentional infrastructure."

## Repository root

| Path | Justification |
|---|---|
| `.github/` | intentional infrastructure |
| `.github/workflows/` | intentional infrastructure |
| `.github/workflows/ci.yml` | required by completed prompt 7 |
| `.github/workflows/x-transparency-post.yml` | required by completed prompt 25 |
| `.github/workflows/quarterly-access-review.yml` | required by completed prompt 47 |
| `.github/workflows/release.yml` | required by completed prompt 50 |
| `PROGRESS.md` | intentional infrastructure |
| `PROMPT-0.txt` | intentional infrastructure |
| `PROMPT-S1.txt` | intentional infrastructure |
| `PROMPTS-35-44.txt` | intentional infrastructure |
| `PROMPTS-43-50-later.txt` | intentional infrastructure |
| `assets/` | intentional infrastructure |
| `assets/trust-vault-logo.png` | intentional infrastructure |
| `alembic.ini` | required by completed prompt 43 |
| `migrations/` | required by completed prompt 43 |
| `migrations/env.py` | required by completed prompt 43 |
| `migrations/versions/` | required by completed prompt 43 |
| `migrations/versions/0001_initial_auditchain.py` | required by completed prompt 43 |
| `migrations/versions/0002_add_environment_index.py` | required by completed prompt 43 |
| `pyproject.toml` | intentional infrastructure |
| `tests/` | required by completed prompts 4 through 50 |

## backend/

| Path | Justification |
|---|---|
| `backend/__init__.py` | intentional infrastructure |
| `backend/access_review.py` | required by completed prompt 47 |
| `backend/backup_verify.py` | required by completed prompt 48 |
| `backend/brevo_client.py` | required by completed prompt 10 |
| `backend/budget_optimizer.py` | required by completed prompt 28 |
| `backend/calendar_automation.py` | required by completed prompt 19 |
| `backend/dmarc_verify.py` | required by completed prompt 20 |
| `backend/dns_status_record.py` | required by completed prompt 16 |
| `backend/health.py` | required by completed prompt 39 |
| `backend/mldsa_ffi.py` | required by completed prompt 3 |
| `backend/onramp_conversion_alert.py` | required by completed prompt 32 |
| `backend/outreach_wave1.py` | required by completed prompt 21 |
| `backend/release_gate.py` | required by completed prompt 50 |
| `backend/schema_check.py` | required by completed prompt 37 |
| `backend/status_page.py` | required by completed prompt 15 |
| `backend/strategy_review.py` | required by completed prompt 29 |
| `backend/transparency.py` | required by completed prompt 23 |
| `backend/vanta_submission.py` | required by completed prompt 34 |
| `backend/x_transparency_post.py` | required by completed prompt 25 |

## compliance/

| Path | Justification |
|---|---|
| `compliance/SOC2-TYPE-I-ROADMAP.md` | required by completed prompt 17 |
| `compliance/evidence/` | required by completed prompt 17 |
| `compliance/evidence/CTRL-01.json` | required by completed prompt 17 |
| `compliance/evidence/CTRL-02.json` | required by completed prompt 17 |
| `compliance/evidence/CTRL-03.json` | required by completed prompt 17 |
| `compliance/evidence/CTRL-04.json` | required by completed prompt 17 |
| `compliance/evidence/CTRL-05.json` | required by completed prompt 17 |
| `compliance/evidence/CTRL-06.json` | required by completed prompt 17 |
| `compliance/evidence/CTRL-07.json` | required by completed prompt 17 |
| `compliance/evidence/CTRL-08.json` | required by completed prompt 17 |
| `compliance/vanta_checklist.json` | required by completed prompt 18 |
| `compliance/vanta_type1_submission.json` | required by completed prompt 34 |
| `compliance/S1_DEVIATION.md` | intentional infrastructure |

## tests/

| Path | Justification |
|---|---|
| `tests/test_prompt04_policy_engine.py` | required by completed prompt 4 |
| `tests/test_prompt05_audit_chain.py` | required by completed prompt 5 |
| `tests/test_prompt06_detection_gap.py` | required by completed prompt 6 |
| `tests/test_prompt07_ci_attestation.py` | required by completed prompt 7 |
| `tests/test_prompt10_brevo.py` | required by completed prompt 10 |
| `tests/test_prompt11_spam_monitor.py` | required by completed prompt 11 |
| `tests/test_prompt12_cron_orchestrator.py` | required by completed prompt 12 |
| `tests/test_prompt13_reputation_dashboard.py` | required by completed prompt 13 |
| `tests/test_prompt14_send_pause.py` | required by completed prompt 14 |
| `tests/test_prompt15_status_page.py` | required by completed prompt 15 |
| `tests/test_prompt16_dns_status.py` | required by completed prompt 16 |
| `tests/test_prompt17_compliance.py` | required by completed prompt 17 |
| `tests/test_prompt18_vanta_checklist.py` | required by completed prompt 18 |
| `tests/test_prompt19_calendar.py` | required by completed prompt 19 |
| `tests/test_prompt20_dmarc.py` | required by completed prompt 20 |
| `tests/test_prompt21_outreach_wave1.py` | required by completed prompt 21 |
| `tests/test_prompt22_weekly_outreach_report.py` | required by completed prompt 22 |
| `tests/test_prompt23_transparency.py` | required by completed prompt 23 |
| `tests/test_prompt24_rss_feed.py` | required by completed prompt 24 |
| `tests/test_prompt25_x_autopost.py` | required by completed prompt 25 |
| `tests/test_prompt26_x_analytics.py` | required by completed prompt 26 |
| `tests/test_prompt27_linkedin_analytics.py` | required by completed prompt 27 |
| `tests/test_prompt28_budget_optimizer.py` | required by completed prompt 28 |
| `tests/test_prompt29_strategy_review.py` | required by completed prompt 29 |
| `tests/test_prompt31_onramp_monthly.py` | required by completed prompt 31 |
| `tests/test_prompt32_onramp_alert.py` | required by completed prompt 32 |
| `tests/test_prompt33_geoip.py` | required by completed prompt 33 |
| `tests/test_prompt34_vanta_submission.py` | required by completed prompt 34 |
| `tests/test_prompt35_integration_e2e.py` | required by completed prompt 35 |
| `tests/test_prompt36_secrets_check.py` | required by completed prompt 36 |
| `tests/test_prompt37_openapi_docs.py` | required by completed prompt 37 |
| `tests/test_prompt39_uptime_health.py` | required by completed prompt 39 |
| `tests/test_prompt41_localization.py` | required by completed prompt 41 |
| `tests/test_prompt43_migrations.py` | required by completed prompt 43 |
| `tests/test_prompt44_trial_purge.py` | required by completed prompt 44 |
| `tests/test_prompt46_incident_response.py` | required by completed prompt 46 |
| `tests/test_prompt47_access_review.py` | required by completed prompt 47 |
| `tests/test_prompt48_backup_verify.py` | required by completed prompt 48 |
| `tests/test_prompt49_vendor_review.py` | required by completed prompt 49 |
| `tests/test_prompt50_release_gate.py` | required by completed prompt 50 |

## trust_vault_core/

| Path | Justification |
|---|---|
| `trust_vault_core/pubspec.yaml` | required by completed prompt 1 |
| `trust_vault_core/pubspec.lock` | required by completed prompt 1 |
| `trust_vault_core/lib/trust_vault_core.dart` | required by completed prompt 1 |
| `trust_vault_core/lib/src/wallet_core.dart` | required by completed prompt 1 |
| `trust_vault_core/lib/l10n/` | required by completed prompt 41 |
| `trust_vault_core/lib/l10n/app_en.arb` | required by completed prompt 41 |
| `trust_vault_core/lib/src/solana/solana_module.dart` | required by completed prompt 1 |
| `trust_vault_core/lib/src/evm/evm_module.dart` | required by completed prompt 1 |
| `trust_vault_core/lib/src/bitcoin/bitcoin_module.dart` | required by completed prompt 1 |
| `trust_vault_core/lib/src/post_quantum/post_quantum_module.dart` | required by completed prompt 3 |
| `trust_vault_core/lib/src/models/` | required by completed prompt 1 |
| `trust_vault_core/lib/src/models/wallet_account.dart` | required by completed prompt 1 |
| `trust_vault_core/lib/src/signing/` | required by completed prompt 2 |
| `trust_vault_core/lib/src/signing/hardware_signer.dart` | required by completed prompt 2 |
| `trust_vault_core/lib/src/rpc/` | required by completed prompt 40 |
| `trust_vault_core/lib/src/rpc/rpc_fallback_manager.dart` | required by completed prompt 40 |
| `trust_vault_core/lib/src/rpc/client_rate_limiter.dart` | required by completed prompt 42 |
| `trust_vault_core/lib/src/ui/` | required by completed prompt 8 |
| `trust_vault_core/lib/src/ui/chain_settings_page.dart` | required by completed prompt 8 |
| `trust_vault_core/lib/src/ui/governance_policy_card.dart` | required by completed prompt 9 |
| `trust_vault_core/lib/src/ui/purchase_menu_onramp.dart` | required by completed prompt 30 |
| `trust_vault_core/lib/src/ui/seed_recovery_flow.dart` | required by completed prompt 38 |
| `trust_vault_core/lib/src/ui/error_boundary.dart` | required by completed prompt 45 |
| `trust_vault_core/native/` | required by completed prompt 3 |
| `trust_vault_core/native/trustvault_mldsa.c` | required by completed prompt 3 |
| `trust_vault_core/native/libtrustvault_mldsa.so` | required by completed prompt 3 |
| `trust_vault_core/test/wallet_core_test.dart` | required by completed prompt 1 |
| `trust_vault_core/test/non_custodial_signing_test.dart` | required by completed prompt 2 |
| `trust_vault_core/test/post_quantum/post_quantum_test.dart` | required by completed prompt 3 |
| `trust_vault_core/test/chain_settings_ui_test.dart` | required by completed prompt 8 |
| `trust_vault_core/test/governance_policy_card_test.dart` | required by completed prompt 9 |
| `trust_vault_core/test/moonpay_onramp_test.dart` | required by completed prompt 30 |
| `trust_vault_core/test/solana/solana_rpc_mock_test.dart` | required by completed prompt 35 |
| `trust_vault_core/test/seed_recovery_flow_test.dart` | required by completed prompt 38 |
| `trust_vault_core/test/rpc_fallback_test.dart` | required by completed prompt 40 |
| `trust_vault_core/test/client_rate_limiter_test.dart` | required by completed prompt 42 |
| `trust_vault_core/test/error_boundary_test.dart` | required by completed prompt 45 |

The `.gitkeep` files in `trust_vault_core/test/solana/`, `trust_vault_core/test/evm/`, and `trust_vault_core/test/bitcoin/` are the empty-directory markers requested by S1, so they are not deviations.
