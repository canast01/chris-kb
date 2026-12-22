---
tags:
  - dell
  - operations
description: "RecoverPoint CLI reference: connect to the CLI, check groups and RPAs, image access commands, and the REST API."
---
# RecoverPoint CLI Reference

<div class="kb-summary">
RecoverPoint CLI reference: connect to the CLI, check groups and RPAs, image access commands, and the REST API.

*Applies to: RecoverPoint 5.x*
</div>
![RecoverPoint CLI Reference](../../../../../assets/storage-dell-recoverpoint-operations-cli-reference.svg)

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Overview

RecoverPoint management interfaces:

| Interface | Access | Purpose | When to use |
|---|---|---|---|
| RecoverPoint CLI | `ssh <cluster-mgmt-ip> -l admin` | Status, group and image commands | On-call triage; scripted checks |
| Installation Manager | Log in to an RPA as `boxmgmt` | Menu for RPA install, network and cluster settings | Install, RPA replacement, cluster changes |
| RPAPI REST | HTTPS to cluster IP | Automation, CG control, status | Scripted DR tests; monitoring integrations |
| Unisphere for RecoverPoint | Web UI | GUI management | Configuration, visual health checks |

## Image Access Flow

!!! warning "Diagram removed: don't use old copies"
    The diagram that was here had lost some of its labels or arrows, so it could be misleading. **Don't use saved or printed copies of it to plan or make changes.** Check the vendor's guide for your exact version instead.

### Image Access (CG Operations)

Image access gives a host read/write access to a point in time of a copy at the DR site. **Start it from Unisphere for
RecoverPoint (classic) or the vSphere plugin's Test a Copy wizard (RP4VMs).** The commands below are from Dell's RP4VMs
6.0.3 CLI Reference Guide. Check the CLI guide for your product and version before you use them. The menu commands that
were here (`enable image access`, `test failover`, `groups suspend`) aren't in Dell's guides.

```bash
ssh <cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"

# State of a group, its copies and its links
get_group_state group=<cg_name>

# Points in time (snapshots) at a copy
get_images group=<cg_name> copy=<copy_name>

# Change the mode of the image that is already being accessed
set_image_access_mode group=<cg_name> copy=<copy_name> mode=virtual_with_roll

# Stop image access and resume distribution to the copy
disable_image_access group=<cg_name> copy=<copy_name>

# Pause and restart transfer to a copy (maintenance)
pause_transfer group=<cg_name> copy=<copy_name>
start_transfer group=<cg_name> copy=<copy_name>
```

```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Permission denied` | Log in to the CLI as `admin` or your own CLI user. The `boxmgmt` user opens the Installation Manager menu, not the CLI. |
    | No images listed for the copy | Check the copy's protection window and that the group has finished its first initialization. |

---

## RPAPI REST

!!! warning "Check every REST call against Dell's REST API reference"
    The paths below follow the `/fapi/rest/<version>` pattern, but they haven't been checked against Dell's RecoverPoint
    REST API reference. Check each call in the reference for your version, and test it on a non-production system first.

Base URL: `https://<cluster-mgmt-ip>/fapi/rest/5_1`  
Authentication: HTTP Basic (admin credentials).

```bash
RP="https://recoverpoint.example.com/fapi/rest/5_1"
CA=/path/to/recoverpoint-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
read -rsp 'RecoverPoint admin password: ' PW; echo   # typed, not saved in shell history
# Private curl config file: user, password and CA. Only you can read it. Delete it when done: rm -f "$CFG"
CFG=$(mktemp); chmod 600 "$CFG"
printf 'user = "admin:%s"\ncacert = "%s"\n' "$PW" "$CA" > "$CFG"; unset PW
AUTH="-K $CFG"   # the commands below use curl -s $AUTH
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

### Cluster Information

```bash
# All cluster details
curl -s $AUTH "$RP/cluster/all_clusters_details" | python3 -m json.tool

# Cluster connectivity (inter-site links)
curl -s $AUTH "$RP/cluster/all_clusters_details" | python3 -c "
import sys, json
data = json.load(sys.stdin)
for cluster in data.get('clustersDetails', []):
    print(f\"Cluster: {cluster.get('clusterUID',{}).get('id','?')}  \
name={cluster.get('name','?')}\")
"
```

### Consistency Groups

```bash
# All CG details (state, links, copies)
curl -s $AUTH "$RP/group/all_groups_details" | python3 -m json.tool

# Summary: CG name + enabled/disabled + replication state
curl -s $AUTH "$RP/group/all_groups_details" | python3 -c "
import sys, json
data = json.load(sys.stdin)
for grp in data.get('innerSet', []):
    gname = grp.get('name','?')
    enabled = grp.get('enabled', '?')
    copies  = [c.get('name','?') for c in grp.get('groupCopies', {}).get('innerSet', [])]
    print(f\"CG={gname:30s}  enabled={str(enabled):5s}  copies={copies}\")
"

# Get specific CG details by UID
CG_UID="1"
curl -s $AUTH "$RP/group/${CG_UID}/all_details" | python3 -m json.tool
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | Ensure `$AUTH` points to the curl config file from the setup block (`echo $AUTH`, then check the file exists) and the API endpoint is correct; test with `curl -v` to inspect the response. |

### CG Operations via REST

```bash
# Suspend a CG
curl -s -X PUT $AUTH "$RP/group/${CG_UID}/suspend" | python3 -m json.tool

# Resume a CG
curl -s -X PUT $AUTH "$RP/group/${CG_UID}/resume" | python3 -m json.tool

# Enable image access (virtual) for a CG copy
curl -s -X PUT $AUTH "$RP/group/${CG_UID}/copy/${COPY_UID}/enable_image_access" \
  -H "Content-Type: application/json" \
  -d '{
    "imageAccessMode": "VIRTUAL_ACCESS",
    "scenario": "DR"
  }' | python3 -m json.tool

# Disable image access (resume replication)
curl -s -X PUT $AUTH "$RP/group/${CG_UID}/copy/${COPY_UID}/disable_image_access" | \
  python3 -m json.tool

# Test consistency of a CG (verify RPO bookmarks)
curl -s -X PUT $AUTH "$RP/group/${CG_UID}/test_consistency" | python3 -m json.tool
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

### RPA Health

```bash
# All RPA hardware details
curl -s $AUTH "$RP/rp/all_rps_details" | python3 -c "
import sys, json
data = json.load(sys.stdin)
for rp in data.get('innerSet', []):
    rpid  = rp.get('rpUID', {}).get('id','?')
    state = rp.get('rpState','?')
    print(f\"RPA ID={rpid}  state={state}\")
"

# Cluster quorum status
curl -s $AUTH "$RP/cluster/all_clusters_details" | python3 -c "
import sys, json
data = json.load(sys.stdin)
for c in data.get('clustersDetails', []):
    quorum = c.get('quorum','?')
    print(f\"Cluster: {c.get('name','?'):20s}  Quorum: {quorum}\")
"
```

### Journal Usage

```bash
# Journal usage per CG copy
curl -s $AUTH "$RP/group/all_groups_details" | python3 -c "
import sys, json
data = json.load(sys.stdin)
for grp in data.get('innerSet', []):
    for copy in grp.get('groupCopies', {}).get('innerSet', []):
        journal = copy.get('journalVolumeList', {})
        print(f\"CG={grp['name']:25s}  copy={copy.get('name','?'):15s}  \
journal_vols={len(journal.get('innerSet',[]))}\")
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1` | Confirm `$AUTH` contains valid credentials (e.g., `-u admin`) and the endpoint `/group/all_groups_details` exists on this RP version. |

---

## Key Operational Scenarios

### DR Failover with Image Access

```bash
# 1. Check CG state — confirm replication is healthy
curl -s $AUTH "$RP/group/all_groups_details" | python3 -m json.tool

# 2. Enable image access on the DR copy (virtual, read-write)
curl -s -X PUT $AUTH "$RP/group/${CG_UID}/copy/${COPY_UID}/enable_image_access" \
  -H "Content-Type: application/json" \
  -d '{"imageAccessMode":"VIRTUAL_ACCESS","scenario":"DR"}' | python3 -m json.tool

# 3. Mount volumes at DR site (ESX or host level — outside RecoverPoint)
# 4. Start applications, validate data
# 5. When done — disable image access to resume replication
curl -s -X PUT $AUTH "$RP/group/${CG_UID}/copy/${COPY_UID}/disable_image_access" | \
  python3 -m json.tool
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Recoverpoint — Procedures](../procedures/)
- [Recoverpoint — Scripts](../scripts/)
- [Recoverpoint — Health Checks](../health-checks/)
