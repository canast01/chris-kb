---
tags:
  - aria-logs
  - troubleshooting
  - vmware
search:
  boost: 1.5
description: "How to escalate VMware Aria Operations for Logs issues to Broadcom support: what data to collect, how to generate the support bundle from VAMI..."
---
# Aria Ops for Logs — Escalation

<div class="kb-summary">
How to escalate VMware Aria Operations for Logs issues to Broadcom support: what data to collect, how to generate the support bundle from VAMI, step-by-step case creation on support.broadcom.com, and the escalation path when progress stalls.

*Applies to: Aria Operations for Logs (vRealize Log Insight) 8.x*
</div>
![Aria Ops for Logs — Escalation](../../../../../assets/virtualization-vmware-aria-operations-for-logs-troubleshooti.svg)




---

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
preescalation_selfcheck: "Pre-Escalation Self-Check" {shape: rectangle}
stepbystep_data_collection: "Step-by-Step Data Collection" {shape: rectangle}
how_to_open_the_sr_on_supportbroadco: "How to Open the SR on support.broadcom.com" {shape: rectangle}
escalation_path: "Escalation Path" {shape: rectangle}
what_not_to_do: "What NOT to Do" {shape: rectangle}
useful_commands_for_case_updates: "Useful Commands for Case Updates" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> preescalation_selfcheck: investigate
symptom -> stepbystep_data_collection: investigate
symptom -> how_to_open_the_sr_on_supportbroadco: investigate
symptom -> escalation_path: investigate
symptom -> what_not_to_do: investigate
symptom -> useful_commands_for_case_updates: investigate
preescalation_selfcheck -> resolution
stepbystep_data_collection -> resolution
how_to_open_the_sr_on_supportbroadco -> resolution
escalation_path -> resolution
what_not_to_do -> resolution
useful_commands_for_case_updates -> resolution
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- **Access required:** SSH root access to the Aria Logs master node; VAMI admin access (`https://<vrli-fqdn>:9543`); Broadcom support account at support.broadcom.com with active Aria Logs entitlement
- **If log data loss is suspected and the data is compliance-critical** (PCI, HIPAA, SOX, etc.): notify your security or compliance team before opening the SR — they may need to initiate their own data loss notification procedure
- **Do NOT purge or roll over log data** during the incident — GSS needs to analyse the existing data state to determine the cause of loss
- **Redirect log sources to SIEM/syslog fallback** if ingestion has stopped and operational logging must continue — this preserves the evidence state in Aria Logs without losing new log data

---

## Pre-Escalation Self-Check

Run these before opening the case.

| Check | Command / Location | Expected result |
|---|---|---|
| Aria Logs version | `curl -s --cacert "$CA" https://localhost/api/v2/version` or VAMI → About | Note full version (e.g. 8.14.0) |
| Cluster node status | `curl -s --cacert "$CA" https://localhost/api/v2/cluster/nodes` | All nodes show `active` |
| VAMI accessibility | Browse to `https://<vrli-fqdn>:9543` | VAMI login page loads |
| Ingestion rate | VAMI → Cluster → Ingestion Rate graph | Non-zero events/sec |
| Disk usage | VAMI → Cluster → Storage | Storage partition below 85% used |
| Cassandra health | SSH: `nodetool status` | All nodes show `UN` (Up / Normal) |
| Recent system alerts | VAMI → System Monitor → Alerts | No `CRITICAL` alerts on master node |
| Port listeners | SSH: `ss -tulnp | grep -E '514|9543|443'` | Syslog (514) and HTTPS (443) listening |

---

## Step-by-Step Data Collection

### 1. Get the Aria Logs version and cluster state

```bash
CA=/path/to/localhost-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# SSH to the Aria Logs master node as root
ssh root@<vrli-fqdn>

# Version via REST API (no auth required from localhost)
curl -s --cacert "$CA" https://localhost/api/v2/version

# Cluster node status
curl -s --cacert "$CA" https://localhost/api/v2/cluster/nodes | python3 -m json.tool
```


```text title="Expected output"
root@vrli-master:~# curl -s --cacert "$CA" https://localhost/api/v2/version
{
  "releaseName": "VMware Aria Operations for Logs",
  "version": "8.14.0",
  "buildNumber": "22837513",
  "buildDate": "2024-01-15T18:42:30Z"
}
root@vrli-master:~# curl -s --cacert "$CA" https://localhost/api/v2/cluster/nodes | python3 -m json.tool
{
  "nodes": [
    {
      "nodeId": "node-1",
      "hostname": "vrli-master.corp.local",
      "ipAddress": "192.168.1.45",
      "role": "master",
      "status": "ONLINE",
      "diskUsage": 67,
      "memoryUsage": 54
    },
    {
      "nodeId": "node-2",
      "hostname": "vrli-worker-01.corp.local",
      "ipAddress": "192.168.1.46",
      "role": "worker",
      "status": "ONLINE",
      "diskUsage": 72,
      "memoryUsage": 61
    },
    {
      "nodeId": "node-3",
      "hostname": "vrli-worker-02.corp.local",
      "ipAddress": "192.168.1.47",
      "role": "worker",
      "status": "ONLINE",
      "diskUsage": 68,
      "memoryUsage": 58
    }
  ]
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to localhost port 443: Connection refused` | Verify the Aria Logs services are running with `systemctl status` and check that port 443 is listening with `netstat -tlnp | grep 443`. |
    | `command not found: python3` | Install Python 3 with `apt-get install python3` or use `jq` instead: `curl -s --cacert "$CA" https://localhost/api/v2/cluster/nodes | jq .`. |
Note the version string and the state of each cluster node.

### 2. Generate the VAMI support bundle

1. Browse to the VAMI at `https://<vrli-fqdn>:9543` and log in with the admin credentials.
2. Click **Administration** → **Cluster** → **Support Bundle**.
3. Click **Generate and Download** — wait 5–15 minutes for the bundle to be created.
4. Download the resulting `.zip` or `.tar.gz` archive.

If VAMI is inaccessible, generate the bundle via SSH:

```bash
# SSH to master node as root
ssh root@<vrli-fqdn>

# Trigger support bundle generation from the CLI
/usr/lib/loginsight/application/bin/loginsight-ls.sh --support-bundle

# Bundle is written to /var/tmp/ — check the filename
ls -lh /var/tmp/loginsight-support-bundle*.zip

# Copy off the node
# scp root@<vrli-fqdn>:/var/tmp/loginsight-support-bundle*.zip /tmp/
```


```text title="Expected output"
root@vrli-master-01:~# /usr/lib/loginsight/application/bin/loginsight-ls.sh --support-bundle
Generating support bundle...
Collecting system logs...
Collecting application logs...
Collecting configuration files...
Compressing bundle...
Support bundle generated successfully: loginsight-support-bundle-2024-01-15-143022.zip
root@vrli-master-01:~# ls -lh /var/tmp/loginsight-support-bundle*.zip
-rw-r--r-- 1 root root 487M Jan 15 14:30 /var/tmp/loginsight-support-bundle-2024-01-15-143022.zip
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `/usr/lib/loginsight/application/bin/loginsight-ls.sh: Permission denied` | Ensure you are logged in as root or use `sudo` to execute the script. |
    | `No such file or directory` | Verify the vRLI application is installed and the path `/usr/lib/loginsight/application/bin/` exists; reinstall or check installation status if missing. |
    | `/var/tmp/: No space left on device` | Free up disk space on the node (bundles are typically 400MB–1GB) before regenerating the bundle. |
### 3. Collect issue-specific logs

| Issue Type | Additional Collection |
|---|---|
| Ingestion failure | `tail -200 /var/log/loginsight/ingestion.log` |
| Query failure | `tail -100 /var/log/loginsight/query.log`; `nodetool status` |
| Cluster split-brain | `curl -s --cacert "$CA" https://localhost/api/v2/cluster/nodes` from each node; `/var/log/loginsight/runtime.log` |
| Post-upgrade failure | `/var/log/loginsight/upgrade.log`; note version before and after |
| Certificate failure | `openssl s_client -connect <vrli-fqdn>:443 -showcerts 2>&1 | head -30` |
| Agent connectivity | Agent log from the failing host; `nc -zv <vrli-fqdn> 514` connectivity test |

### 4. Write the timeline

```text
Aria Logs version: 8.14.0 build XXXXXXX
Cluster: 1 master + 2 worker nodes (vrli-01, vrli-02, vrli-03)
Ingestion sources: 1,200 syslog agents + 4 vCenter sources
Issue first observed: 2026-06-14 06:00 UTC
Last confirmed log ingestion: 2026-06-14 05:30 UTC
Changes in 24h before the issue:
  - 05:00: vrli-03 (worker node) rebooted for OS patch
  - 06:00: Ingestion rate graph drops to zero on all nodes
  - 06:05: VAMI shows "Cluster degraded — vrli-03 not rejoining"
Steps already taken:
  - curl cluster/nodes: vrli-03 shows state "joining" stuck for 45 min
  - ingestion.log: "waiting for cluster quorum" repeated every 30s
  - Did NOT delete log data or restart all services
  - Did NOT modify retention policies
Blast radius: All log ingestion stopped; compliance log gap building since 05:30 UTC
Compliance impact: Logs are PCI-in-scope — security team notified
```

---

## How to Open the SR on support.broadcom.com

1. Go to **support.broadcom.com** and sign in with your Broadcom account.

2. Click **Open a Support Request**.

3. Under **Product Group**, select **VMware Cloud Foundation and Virtualization** → **VMware Aria Operations for Logs** (or search "Log Insight").

4. Under **Version**, select your Aria Logs version from Step 1.

5. Under **Severity**, select:
   - **Severity 1 — Critical**: All log ingestion has stopped; compliance-critical log data is being permanently lost; cluster has lost quorum; VAMI and UI inaccessible; no workaround
   - **Severity 2 — High**: One cluster node offline causing partial ingestion loss; Cassandra degraded; significant backlog growing; workaround (SIEM fallback) in place
   - **Severity 3 — Medium**: Single data source failing to ingest; query failures for specific time ranges; certificate warning; agent connectivity issue affecting a subset of hosts
   - **Severity 4 — Low**: How-to question, pre-upgrade planning, dashboard or alert configuration help

6. In the **Summary** field: product + symptom + scope. Example: `Aria Logs 8.14 — vrli-03 worker node not rejoining cluster after reboot, all log ingestion stopped since 05:30 UTC, PCI compliance gap building`.

7. In the **Description** field, paste:
   - Aria Logs version and cluster node status from Step 1
   - The ingestion log output from Step 3
   - The timeline from Step 4
   - Note any compliance impact explicitly

8. Under **Attachments**, upload the VAMI support bundle from Step 2.

9. Click **Submit**. You will receive a case number by email immediately.

10. **Severity 1 only:** call Broadcom/VMware support after submission:
    - North America: +1 877-486-9273 (24×7 for Severity 1)
    - EMEA: +44 (0)3453 700 100
    - State "Severity 1 — Aria Ops for Logs cluster degraded, all ingestion stopped, compliance impact" at the start of the call.

---

## Escalation Path

![Aria Ops for Logs — Escalation — Diagram](../../../../../assets/virtualization-vmware-aria-operations-for-logs-troubleshooting-escalation-diagram.svg)

---

## What NOT to Do

| Do NOT do this | Why | What to do instead |
|---|---|---|
| Delete or purge log data during investigation | Destroys the evidence GSS needs to determine what caused the ingestion failure or data loss | Leave data as-is; GSS will advise on safe cleanup after resolution |
| Change retention policy or index settings mid-incident | Any change to retention may trigger immediate log deletion; index changes may hide the failure state | Freeze all retention/index configuration changes until GSS advises |
| Run a PAK upgrade during an active incident | Changes the appliance codebase GSS is analysing; upgrade may fail in the already-degraded cluster state | Hold all upgrades until the incident is fully resolved |
| Power off cluster nodes without GSS direction | Nodes have a specific startup order; powering off a node out of sequence may prevent quorum recovery | Let GSS confirm the safe node operation sequence |
| Restart Cassandra or change Cassandra settings | Can trigger compaction or rebalancing that changes the state GSS is diagnosing | Only restart Cassandra if GSS explicitly instructs |
| Redirect ALL ingestion sources away from Aria Logs permanently | Breaks the data flow pattern GSS is using to diagnose the ingestion failure | Redirect to SIEM fallback temporarily for operational continuity; keep Aria Logs running for GSS analysis |

---

## Useful Commands for Case Updates

```bash
CA=/path/to/localhost-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# SSH to master node as root — check for secrets first, then use the secure upload

# Version
curl -s --cacert "$CA" https://localhost/api/v2/version

# Cluster node states
curl -s --cacert "$CA" https://localhost/api/v2/cluster/nodes | python3 -m json.tool

# Ingestion log — recent errors
tail -100 /var/log/loginsight/ingestion.log

# Cassandra cluster health
nodetool status

# Disk space (low /storage disk causes ingestion failures)
df -h

# Active syslog listener check
ss -tulnp | grep 514

# Runtime log — cluster coordination errors
tail -100 /var/log/loginsight/runtime.log
```


```text title="Expected output"
{
  "version": "8.14.1",
  "build": "22053496",
  "releaseDate": "2024-01-15"
}
{
  "nodes": [
    {
      "nodeId": "node-1",
      "hostname": "aria-master-01.corp.local",
      "state": "ACTIVE",
      "role": "MASTER",
      "ipAddress": "192.168.1.45"
    },
    {
      "nodeId": "node-2",
      "hostname": "aria-worker-01.corp.local",
      "state": "ACTIVE",
      "role": "WORKER",
      "ipAddress": "192.168.1.46"
    },
    {
      "nodeId": "node-3",
      "hostname": "aria-worker-02.corp.local",
      "state": "ACTIVE",
      "role": "WORKER",
      "ipAddress": "192.168.1.47"
    }
  ]
}
2024-01-22 14:32:18 ERROR [Parser] Failed to parse syslog from 10.50.12.8: malformed timestamp
2024-01-22 14:31:45 WARN [Kafka] Consumer lag detected: 2847 messages behind
2024-01-22 14:30:12 ERROR [Elasticsearch] Bulk indexing failed: circuit breaker exceeded
2024-01-22 14:29:33 INFO [Ingestion] Processed 1,245,632 events in last 5 minutes

Datacenter: dc1
===============
Status=Up/Down
|/ State=Normal/Leaving/Joining/Moving
--  Address          Load       Tokens  Owns (effective)  Host ID
UN  192.168.1.45     156.82 GB  256     33.3%             a7c2f1e9-4d8b-11ee-b56e-0242ac110002
UN  192.168.1.46     148.91 GB  256     33.3%             b8d3e2f0-5e9c-12ff-c67f-1353bd221113
UN  192.168.1.47     151.24 GB  256     33.4%             c9e4f3g1-6f0d-13gg-d78g-2464ce332224

Filesystem     Size  Used Avail Use% Mounted on
/dev/sda1       50G   12G   38G  24% /
/dev/sdb1      500G  487G   13G  97% /storage
/dev/sdc1      100G   45G   55G  45% /var

LISTEN     0      128                    0.0.0.0:514            0.0.0.0:*    users:(("java",pid=4521,fd=89))

2024-01-22 14:33:02 INFO [ClusterCoordinator] Heartbeat received from node-2
2024-01-22 14:32:58 INFO [ClusterCoordinator] Heartbeat received from node-3
2024-01-22 14:31:15 WARN [ClusterCoordinator] Node node-2 missed 3 consecutive heartbe
```
---

## Support SLA Reference

| Severity | Definition | Initial Response SLA |
|---|---|---|
| Sev 1 — Critical | All ingestion stopped; compliance data at risk; cluster lost quorum | < 30 min (24×7) |
| Sev 2 — High | Node offline; partial ingestion loss; significant data backlog | < 2 hours (24×7) |
| Sev 3 — Medium | Single source failing; query issues; cert warning; workaround exists | < 8 hours |
| Sev 4 — Low | How-to, pre-upgrade planning, dashboard/alert config help | Next business day |

---

## See also

- [Aria Operations for Logs — Diagnostics](../diagnostics/)
- [Aria Operations for Logs — Common Issues](../common-issues/)

---

## Verify resolution

- Run `curl -s --cacert "$CA" https://localhost/api/v2/cluster/nodes` and confirm all nodes show `active`
- Browse to the Aria Logs UI and confirm log ingestion is resumed: check the Events/sec graph in the main dashboard
- Navigate to VAMI → Cluster → Support Bundle and confirm no alerts are present
- Run `nodetool status` and confirm all Cassandra nodes are `UN` (Up / Normal)
- Send a test syslog message from a source: `logger -n <vrli-fqdn> -p local0.info "escalation-test $(date)"` and confirm it appears in the Aria Logs search within 60 seconds
- If compliance log data was lost: initiate the post-incident RCA process and notify the compliance team of the gap window
