# Uptime monitor configuration

Status: prepared, not enabled.
Activation requires explicit written owner approval. No UptimeRobot account was created, and no monitor was turned on.

## Monitor definition

- Provider: UptimeRobot
- Monitor type: HTTP(s)
- Friendly name: LastSignal Trust Vault /health
- URL: not assigned. The /health endpoint exists locally in backend/health.py. No public release URL has been approved.
- Method: GET
- Expected healthy result: HTTP 200 with status "healthy"
- Degraded result: HTTP 503
- Check interval: 5 minutes
- Alert condition: two consecutive failures, matching the local rule in backend/health.py
- Enabled: no

## Alert contacts

- Email: blank. No alert contact has been designated.
- Slack: blank. No alert contact has been designated.
- Delivery: held. No email or Slack alert will be sent until written approval.

## Release checklist effect

The checklist item "Uptime monitor green for 24 hours prior" remains unchecked. A 24-hour green window cannot start until the monitor is enabled after written approval.
