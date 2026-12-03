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


```text title="Expected output"
admin@scg-mgmt-ip's password: 
Last login: Wed Jan 15 14:32:18 2025 from 10.42.8.105
admin@SCG-PROD-01:~$ systemctl status dsagw
● dsagw.service - Dell SCG Telemetry Gateway
     Loaded: loaded (/etc/systemd/system/dsagw.service; enabled; vendor preset: enabled)
     Active: active (running) since Wed 2025-01-15 14:28:03 UTC; 4min 12s ago
       Docs: man:dsagw(8)
   Main PID: 3847 (dsagw)
      Tasks: 12 (limit: 4096)
     Memory: 87.3M
        CPU: 2min 14s
     CGroup: /system.slice/dsagw.service
             └─3847 /opt/dell/scg/bin/dsagw --config=/etc/dsagw/config.yaml
admin@SCG-PROD-01:~$ systemctl restart dsagw
admin@SCG-PROD-01:~$ journalctl -u dsagw -f
Jan 15 14:33:01 SCG-PROD-01 dsagw[3847]: 2025-01-15T14:33:01.247Z INFO telemetry: forwarding metrics to cloudiq.dell.com:443
Jan 15 14:33:02 SCG-PROD-01 dsagw[3847]: 2025-01-15T14:33:02.104Z INFO connection: TLS handshake successful with peer 203.0.113.42
Jan 15 14:33:05 SCG-PROD-01 dsagw[3847]: 2025-01-15T14:33:05.891Z INFO telemetry: batch 4521 delivered (847 metrics, 2.3KB)
Jan 15 14:33:12 SCG-PROD-01 dsagw[3847]: 2025-01-15T14:33:12.556Z INFO telemetry: batch 4522 delivered (923 metrics, 2.5KB)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `connection refused` | Verify the CloudIQ endpoint is reachable with `telnet cloudiq.dell.com 443` and check firewall rules allow outbound HTTPS from the SCG appliance. |
    | `TLS handshake failed` | Ensure the SCG appliance certificate is valid with `openssl s_client -connect cloudiq.dell.com:443` and update CA bundles if expired with `update-ca-certificates`. |
    | `authentication error` | Confirm the SCG registration token in `/etc/dsagw/config.yaml` matches the one in CloudIQ portal and regenerate if necessary. |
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

```text title="Expected output"
*   Trying 203.0.113.45:443...
* Connected to webhook.example.com (203.0.113.45) port 443 (#0)
> POST /api/v2/notifications HTTP/1.1
> Host: webhook.example.com
> Content-Type: application/json
> Content-Length: 45
>
* upload completely sent off: 45 bytes
< HTTP/1.1 200 OK
< Content-Type: application/json
< Content-Length: 28
< Date: Wed, 15 Jan 2025 14:32:18 GMT
<
* Connection #0 to host webhook.example.com left intact
{"status":"received","id":"evt-7f2a9c1d"}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to webhook.example.com port 443: Connection refused` | Verify the webhook endpoint URL is correct and the target service is running and accessible from your network. |
    | `HTTP/1.1 401 Unauthorized` | Check the webhook's **Server Authentication** setting on the Integrations page, and that the receiver checks the signature header with the same Secret. |
    | `HTTP/1.1 400 Bad Request` | Validate that the JSON payload format matches the endpoint's expected schema and that all required fields are present. |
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

```text title="Expected output"
=== dsagw service status ===
● dsagw.service - Dell Storage Gateway Service
     Loaded: loaded (/etc/systemd/system/dsagw.service; enabled; vendor preset: enabled)
     Active: active (running) since Wed 2024-01-17 14:32:18 UTC; 2 days ago
   Main PID: 4821 (java)
      Tasks: 47 (limit: 4915)
     Memory: 512.3M
        CPU: 2h 14m 32s
     CGroup: /system.slice/dsagw.service
             └─4821 /usr/lib/jvm/java-11-openjdk-amd64/bin/java -Xmx2g...

=== DNS resolution ===
Server:		10.20.1.5
Address:	10.20.1.5#53

Non-authoritative answer:
Name:	cloudiq.dell.com
Address: 203.0.113.42

Server:		10.20.1.5
Address:	10.20.1.5#53

Non-authoritative answer:
Name:	esrs3.emc.com
Address: 198.51.100.87

=== Network connectivity ===
cloudiq.dell.com: REACHABLE
esrs3.emc.com: REACHABLE

=== Registered devices ==="
DEVICE_ID                             SERIAL          MODEL           STATUS
a7f2c891-4d6e-11ee-b56e-0242ac110002  SYS-001234-5678 PowerStore 7000 CONNECTED
b8e3d902-5e7f-22ff-c67f-1353bd221113  SYS-009876-5432 PowerVault ME4024 CONNECTED

=== Recent dsagw log errors ===
Jan 17 14:45:22 scg-prod-01 dsagw[4821]: WARN: Connection pool exhausted, waiting for available connection
Jan 17 15:12:08 scg-prod-01 dsagw[4821]: ERROR: Failed to sync metrics for device a7f2c891-4d6e-11ee-b56e-0242ac110002: timeout after 30s
Jan 17 15:13:45 scg-prod-01 dsagw[4821]: WARN: Retrying ESRS upload (attempt 2/5)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to cloudiq.dell.com port 443: Connection timed out` | Verify firewall rules allow outbound HTTPS to cloudiq.dell.com and check network connectivity with `ping -c 4 cloudiq.dell.com`. |
    | `dsagw: command not found` | Ensure the dsagw CLI tools are installed in PATH or run `source /opt/dell/dsagw/bin/dsagw-env.sh` to load the environment. |
    | `ERROR: Failed to sync metrics for device ... : timeout after 30s` | Increase the dsagw connection timeout in `/etc/dsagw/dsagw.conf` (set `connection.timeout.ms=60000`) and restart the service with `systemctl restart dsagw`. |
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
