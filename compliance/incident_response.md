# Trust Vault Incident Response Plan

## 1. Severity Levels & AuditChain Event Mapping

| Severity | Description | Response Window | User Notification Timeline | AuditChain Event Type |
|---|---|---|---|---|
| **SEV-1 (Critical)** | Active key exposure, AuditChain tamper alert, or confirmed data breach | **15 minutes** | Within **24 hours** (regulatory & affected users) | `incident_sev1_critical` |
| **SEV-2 (High)** | Production service outage, database disconnect, or automated send pause | **1 hour** | Within **4 hours** via compliance status page | `incident_sev2_high` |
| **SEV-3 (Medium)** | Single-node RPC failover, elevated spam rate (5–10%), or ASN abuse warning | **4 hours** | Next scheduled status digest | `incident_sev3_medium` |
| **SEV-4 (Low)** | Minor UI defect, non-security documentation drift, or sandbox alert | **2 business days** | Internal changelog only | `incident_sev4_low` |

## 2. Escalation Contacts
- **Primary Incident Commander:** Trust Vault Owner (Golamreza Phnoni) — Security & Governance Lead
- **Secondary On-Call:** Platform & Infrastructure Lead (Database / CI)
- **Compliance & Legal Escalation:** SOC 2 Compliance Officer (Vanta & vendor liaison)

## 3. Scenario Playbooks & Containment Steps

### 3.1 Key Exposure (SEV-1 — Response Window: 15 minutes)
1. Trigger immediate chain-level policy block via `PUT /v1/wallet/policy/chains` for affected chain(s).
2. Rotate governance ML-DSA-65 attestation key and revoke compromised API tokens via GitHub Secrets.
3. Run `backend/attestation_verify.py` and `backend/secrets_check.py` across all branches.
4. Append signed containment record (`incident_sev1_critical`) to AuditChain.

### 3.2 Data Breach (SEV-1 — Response Window: 15 minutes)
1. Isolate affected database and revoke active sessions / SSO tokens.
2. Preserve immutable AuditChain snapshot and verify SHA3-256 chain integrity.
3. Notify affected users and applicable regulators within **24 hours** with scope and remediation steps.

### 3.3 Service Outage (SEV-2 — Response Window: 1 hour)
1. Inspect `/health` dependency telemetry and verify automatic RPC failover (`RpcFallbackManager`).
2. Update `compliance.getlastsignal.com` status state if outage exceeds 15 minutes (upon owner approval).
3. Record recovery verification (`incident_sev2_high`) in AuditChain.

## 4. Post-Incident Review Requirements
- Mandatory blameless post-mortem completed within **5 business days** for SEV-1 and SEV-2 incidents.
- Must include root cause, timeline, AuditChain hash references, and tracked preventive action items.
