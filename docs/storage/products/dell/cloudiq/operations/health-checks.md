---
tags:
  - dell
  - operations
description: "Health Checks reference covering Daily Checks, Health Check Commands, Change Readiness, Incident Triage, Post-Change Validation."
---
# CloudIQ — Health Checks

<div class="kb-summary">
Health Checks reference covering Daily Checks, Health Check Commands, Change Readiness, Incident Triage, Post-Change Validation.

*Applies to: CloudIQ*
</div>

## Before you begin

- **Access:** a Dell AIOps (CloudIQ) account with the Admin or Standard role, which every user needs to sign in. Webhooks and REST API keys on the **Integrations** page also need the DevOps role (Dell white paper H15691)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

!!! danger "Missing or old data isn't a pass"
    Compare the systems with **your own list**. Dell says that systems with expired contracts are removed from the other standard views. A gray score with a number means there's a connection problem. If anything is missing, out of date, gray or unclear, **check the storage system itself**. See [why the scripts were removed](scripts.md).

1. **Overall health score:** CloudIQ dashboard → Health Score — note current score and trend
2. **Active alerts:** read **every** open alert and health issue, not just the critical ones
3. **Storage system connectivity:** **Monitor > Infrastructure** (Health view): all systems listed and reporting
4. **Capacity forecast:** the **Capacity Approaching Full** tile on the Home page: flag anything Imminent, Full, or within a week, month or quarter
5. **Performance anomalies:** **Monitor > Infrastructure** (Performance view): check for flagged anomalies
6. **Proactive recommendations:** **Monitor > Health Issues**: review each issue's recommended remediation (Details icon) and plan the fixes
7. **Data freshness:** check each system's **Last Contact Time**. Some data updates more often than other data. For example, Dell says that Unity XT alerts update every 5 minutes, and capacity updates every hour

## Change Readiness

- [ ] **Every** open alert and health issue has been read, and the storage system itself has been checked. Dell AIOps can't approve a change
- [ ] SCG connectivity status for the affected system shows CONNECTED
- [ ] Record the current health score as a pre-change baseline
- [ ] Confirm CloudIQ alert notifications are routing to the correct email or webhook destination
- [ ] If using the REST API for automation during the window, confirm token is valid

| Item | Status | Notes |
|---|---|---|
| All alerts and the storage system itself checked | | |
| SCG connectivity: CONNECTED | | |
| Pre-change health score recorded | | |
| Alert notification routing confirmed | | |
| API token valid (if applicable) | | |

## Incident Triage

![Incident Triage](../../../../../assets/storage-dell-cloudiq-hc-incident-triage.svg)

**On alert or issue:**
1. Log in to CloudIQ and identify the affected system and alert severity
2. Check the anomaly timeline on the system's detail page (Timeline tab) to identify when the issue began
3. Pull performance metrics from the Analytics tab to correlate with the alert timestamp
4. Check SCG connectivity — if the system shows "Not Reporting", the issue may be SCG rather than the storage array itself
5. Cross-reference with any change activity at the time the anomaly was detected
6. Open a Dell support case directly from the CloudIQ alert if the issue cannot be resolved internally

| Symptom | Likely Cause | Action |
|---|---|---|
| Health score dropped suddenly | Performance anomaly or hardware fault | Check Timeline tab, pull performance metrics, review active alerts |
| System shows "Not Reporting" | A problem at the gateway, on the network or on the system | **Check the storage system directly first.** Then follow [Diagnostics](../troubleshooting/diagnostics.md) |
| CRITICAL alert: drive fault | Disk hardware failure | Confirm in array management UI, open Dell support case from CloudIQ alert |
| CRITICAL alert: capacity threshold | Array nearing full | Review capacity forecast, initiate capacity expansion or data reduction review |
| Alert notifications not received | That person's settings, or the webhook | Check **Admin > Settings > Notifications**, and the webhook's delivery list on the **Integrations** page |
| API returning 401 Unauthorized | The token or the key has expired | Get a new token. If that fails, make a new key on the **Integrations** page |

## Post-Change Validation

![Post-Change Validation](../../../../../assets/storage-dell-cloudiq-hc-post-change-validation.svg)

- [ ] The storage system itself has been checked, and any problems from before the change have been looked at again. **The same score as before isn't a pass**
- [ ] **Every** alert and health issue has been read, and the Last Contact Time is after the change
- [ ] SCG connectivity for the system shows CONNECTED in CloudIQ
- [ ] Capacity forecast is unchanged or improved (no unexpected capacity consumption)
- [ ] Alert notification routing is confirmed active — no suppression window left open

## Common Health Issues

![Common Health Issues](../../../../../assets/storage-dell-cloudiq-hc-common-health-issues.svg)

| Issue | Likely Cause | Fix |
|---|---|---|
| System shows gray in CloudIQ | It has lost its connection, so the score is old | Check the storage system directly, then follow [Diagnostics](../troubleshooting/diagnostics.md) |
| Health score drops unexpectedly | New hardware alert generated | Check Alerts tab, drill into component detail |
| Component status stale | Delayed telemetry | Check the Last Contact Time and Dell's update times, then check the storage system itself |
| Drive predictive failure alert | Vendor analysis from telemetry | Open support case — proactive replacement |
| Replication link health degraded | WAN latency or packet loss | Check network path between replication endpoints |

---

## API Health Check

!!! danger "API health check removed"
    It didn't check whether the request had failed, or whether any systems were missing. Its command wasn't checked against a Dell API guide. **Blank results don't mean the systems are healthy.** Use the routine above, and check the storage systems too.

## Find Missing Systems

Save your own list of systems as `expected.txt`, and the names you can see in Dell AIOps today as `found.txt`. Put one name on each line, spelled the same way in both files, including capital letters. Run this in Bash from the folder with both files. It doesn't connect to anything, and **it only looks for missing names. It doesn't check health.**

```bash
#!/bin/bash
# Compare your own list of systems with the names shown in Dell AIOps.
# Both files need one name per line. This doesn't connect to anything.
# It only looks for missing names. It doesn't check health.
expected="expected.txt"   # your own up-to-date list
found="found.txt"         # the names you can see in Dell AIOps today

unknown() { echo "UNKNOWN: $1. This isn't a pass."; exit 3; }
clean() { tr -d '\r' < "$1" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//' | grep -v '^$' | sort -u; }

for file in "$expected" "$found"; do
  [[ -f "$file" && -r "$file" ]] || unknown "can't read $file"
done
want=$(clean "$expected")
have=$(clean "$found")
[[ -n "$want" ]] || unknown "$expected has no names"
[[ -n "$have" ]] || unknown "$found has no names"

missing=0
while IFS= read -r name; do
  if ! grep -Fxq -- "$name" <<< "$have"; then
    echo "MISSING: $name"
    missing=1
  fi
done <<< "$want"

if [[ "$missing" -eq 1 ]]; then
  echo "Check every missing system directly."
  exit 2
fi
echo "Every name on your list was found. This doesn't mean the systems are healthy."
```

```text title="Expected output"
MISSING: b
Check every missing system directly.
```

This output came from an offline test with made-up names. If you see `UNKNOWN` or any other error, **it isn't a pass**. Make both lists again and rerun it. If you still can't get a clear result, check every system by hand.

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Cloudiq — Procedures](procedures.md)
- [Cloudiq — CLI Reference](cli-reference.md)
- [Cloudiq — Common Issues](../troubleshooting/common-issues.md)
