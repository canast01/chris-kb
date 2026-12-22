---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
---
# Dell CloudIQ Common Issues

*Applies to: Dell CloudIQ*
![Dell CloudIQ Common Issues](../../../../../assets/storage-dell-cloudiq-troubleshooting-common-issues.svg)

```bash
# SSH to the SCG appliance
ssh admin@<scg-mgmt-ip>

# Check the core telemetry forwarding service
systemctl status dsagw

# If stopped or failed — restart it
systemctl restart dsagw

# Watch logs live for telemetry errors
journalctl -u dsagw -f
# Look for: "connection refused", "TLS handshake failed", "authentication error"
```

The REST API is **read-only**: it reads inventory, configuration, performance and capacity data. It uses OAuth2. A user with the DevOps role creates an API key on the **Integrations** page (Admin menu) and selects **View Key** to get the Client ID and Client Secret. These are exchanged for an access token that lasts one hour; the client credentials last one year (Dell white paper H15691). Store the secret in a vault, not in scripts.

The endpoint paths and fields that were here aren't in Dell's documents used for this page. Take them from Dell's API reference: https://developer.dell.com/apis/products/analytics/cloudiq.

```bash
# Step 1: Test the webhook endpoint externally (from a machine that has internet access)
curl -X POST "<your-webhook-url>" \
  -H "Content-Type: application/json" \
  -d '{"test": true, "source": "cloudiq-test"}' \
  -v

# Expected: HTTP 200 (or 201) response from the endpoint
# If HTTP 000 or connection refused: the endpoint is not reachable from the internet
# If HTTP 4xx: the endpoint is reachable but the payload format or auth is wrong

# Step 2: Review webhook configuration in CloudIQ
# In CloudIQ: Integrations page (Admin menu) -> check the webhook's Payload URL and Secret

# Step 3: Send a test notification from CloudIQ
# Integrations page -> Test Webhook (sends a NULL payload); the delivery status is listed there
# Then check the endpoint for the incoming request

# Step 4: For ServiceNow webhook failures — check the ServiceNow scripted REST API logs:
# ServiceNow → System Log → Application Logs → filter by "cloudiq" or the REST API script name
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `HTTP/1.1 401 Unauthorized` | Check the webhook's **Server Authentication** setting on the Integrations page, and that the receiver checks the signature header with the same Secret. |

```bash
CA=/path/to/cloudiq-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Full SCG connectivity diagnostic sequence
# Run on the SCG appliance (SSH as admin)

echo "=== dsagw service status ==="
systemctl status dsagw

echo "=== DNS resolution ==="
nslookup cloudiq.dell.com
nslookup esrs3.emc.com

echo "=== Network connectivity ==="
curl --max-time 10 https://cloudiq.dell.com && echo "cloudiq.dell.com: REACHABLE" || echo "cloudiq.dell.com: UNREACHABLE"
curl --cacert "$CA" --max-time 10 https://esrs3.emc.com   && echo "esrs3.emc.com: REACHABLE"   || echo "esrs3.emc.com: UNREACHABLE"

echo "=== Registered devices ==="
dsagw list-devices 2>/dev/null || echo "dsagw CLI not available — check SCG web UI"

echo "=== Recent dsagw log errors ==="
journalctl -u dsagw --since "1 hour ago" | grep -iE "error|fail|refused|timeout" | tail -20
```

Alerts in CloudIQ come from the system and can only be acknowledged, unacknowledged and cleared **on the system itself** (Dell white paper H15691), not in CloudIQ or through its API.


```d2
direction: down

symptom: Identify Symptom {shape: diamond}
diagnostic_flow: "Diagnostic Flow" {shape: rectangle}
verify_resolution: "Verify resolution" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> diagnostic_flow: investigate
symptom -> verify_resolution: investigate
diagnostic_flow -> resolution
verify_resolution -> resolution
```

## Diagnostic Flow

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

---

## Before you begin

- **Access:** a Dell AIOps (CloudIQ) account with the Admin or Standard role, which every user needs to sign in. Webhooks and REST API keys on the **Integrations** page also need the DevOps role (Dell white paper H15691)
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

---

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable

---

## See also

- [Cloudiq — Diagnostics](../diagnostics/)
- [Cloudiq — Escalation](../escalation/)
- [Cloudiq — Health Checks](../../operations/health-checks/)
