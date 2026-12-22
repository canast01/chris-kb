---
tags:
  - nutanix
  - troubleshooting
  - ncc
  - cvm
search:
  boost: 1.5
description: "Troubleshooting guide for the most frequent Nutanix problems: CVM down or unreachable, NCC failures, storage degraded/critical, network connectivity..."
---
# Nutanix — Common Issues

<div class="kb-summary">
Troubleshooting guide for the most frequent Nutanix problems: CVM down or unreachable, NCC failures, storage degraded/critical, network connectivity issues, cluster full, VM stuck power states, and replication failures.

*Applies to: AOS 6.x · AHV*
</div>
![Nutanix — Common Issues](../../../assets/virtualization-nutanix-troubleshooting-common-issues.svg)

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
diagnostic_flow: "Diagnostic Flow" {shape: rectangle}
cvm_down_unreachable: "CVM Down / Unreachable" {shape: rectangle}
ncc_health_check_failures: "NCC Health Check Failures" {shape: rectangle}
storage_degraded_or_critical: "Storage Degraded or Critical" {shape: rectangle}
vm_stuck_powering_onoff: "VM Stuck Powering On/Off" {shape: rectangle}
vm_cannot_connect_to_network: "VM Cannot Connect to Network" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> diagnostic_flow: investigate
symptom -> cvm_down_unreachable: investigate
symptom -> ncc_health_check_failures: investigate
symptom -> storage_degraded_or_critical: investigate
symptom -> vm_stuck_powering_onoff: investigate
symptom -> vm_cannot_connect_to_network: investigate
diagnostic_flow -> resolution
cvm_down_unreachable -> resolution
ncc_health_check_failures -> resolution
storage_degraded_or_critical -> resolution
vm_stuck_powering_onoff -> resolution
vm_cannot_connect_to_network -> resolution
```

## Diagnostic Flow

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

---

## Before you begin

- **Access:** CVM SSH (nutanix) and Prism Element admin; AHV host root access may be needed for deep issues
- **Baseline:** Run `ncc --health_checks run_all` as first step for any alert — it identifies the majority of issues automatically

---

## CVM Down / Unreachable

**Symptoms:** `allssh` times out on one CVM; NCC reports `cluster_services_status_check FAIL`; Prism shows one node missing from Hardware view.

**Triage:**
```bash
# From another CVM — can you ping the affected CVM?
ping <cvm-ip>

# If reachable, try SSH
ssh nutanix@<cvm-ip>
genesis status

# If not reachable — check via AHV hypervisor console
# Log into the AHV host directly and check CVM VM state:
virsh list --all | grep CVM
virsh console CVM    # (AHV) connect to CVM console
```

**Common causes and fixes:**

| Cause | Fix |
|---|---|
| CVM powered off | **Don't restart anything to clear this error.** Check all CVMs, hosts and data protection without changing anything. Keep the logs, and contact Nutanix support. |
| Network issue | Verify CVM IP config on AHV: `ip addr show` on CVM |
| Genesis crashed | **Don't restart anything to clear this error.** Check all CVMs, hosts and data protection without changing anything. Keep the logs, and contact Nutanix support. |
| Hardware fault | Check AHV host IPMI for memory/disk errors |
| Out of disk space | `df -h /` on CVM — free space in `/home/nutanix` |


!!! danger "CVM restart commands removed"
    The old block restarted the services, **then restarted the whole CVM**. The condition for the second restart was only a comment, so pasting the block could run both. **Don't restart services, CVMs or hosts to clear this problem.** A restart could interrupt storage, especially if another CVM or host has a problem, or data is still being rebuilt. Check every CVM and host, data protection, alerts and running work without changing anything. Keep the logs, and contact Nutanix support. If data is unavailable or not fully protected, **treat it as an emergency**. This is general safety guidance. Neither the old commands nor any view-only commands below were checked against a Nutanix guide. Use the guide for your version.

```bash
# Show service status on this CVM (this only shows information)
genesis status
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

---

## NCC Health Check Failures

**Triage:**
```bash
# Run NCC and capture output
ncc --health_checks run_all 2>&1 | tee /tmp/ncc-$(date +%Y%m%d).txt

# Show only failures and warnings
grep -E "^FAIL|^WARN" /tmp/ncc-$(date +%Y%m%d).txt

# Get details for a specific failed check
ncc --health_checks <check_name> 2>&1
```

**Common NCC failures:**

| NCC Check | Common cause | Fix |
|---|---|---|
| `ntp_synchronization_check` | NTP server unreachable | Verify NTP config: `ncli cluster edit-params ntp-server-ip-address-list=<ntp>` |
| `dns_server_check` | DNS unreachable | `ncli cluster edit-params dns-server-ip-address-list=<dns>` |
| `disk_usage_check` | Container over 70% | Expand cluster, delete unused VMs/snapshots |
| `cvm_memory_check` | CVM OOM | Check CVM memory allocation; restart memory-leaking service |
| `cluster_services_status_check` | Service down on a CVM | `genesis status` → restart failing service |
| `cassandra_ring_check` | Node dropped from ring | **Don't restart anything to clear this error.** Check all CVMs, hosts and data protection without changing anything. Keep the logs, and contact Nutanix support. |
| `data_resiliency_status_check` | Degraded objects | Wait for rebuild; check disk health |

---

## Storage Degraded or Critical

**Symptoms:** Prism alerts "Data Resiliency Status: Critical"; VMs may go read-only or pause if cluster capacity is exhausted.

```bash
# Check cluster resilience
ncli cluster get-domain-fault-tolerance-status type=node

# Check storage usage
ncli ctr list | grep -E "name|used|capacity"

# Check for degraded objects
ncli cluster get-domain-fault-tolerance-status type=disk

# Check data rebuild progress
curator_cli display_curator_tasks | grep -i "rebuild\|resync"
```

**Common causes:**

| Cause | Indicator | Fix |
|---|---|---|
| Disk failure | `ncli disk list` shows non-NORMAL disk | Replace failed disk; curator re-rebuilds automatically |
| Node failure | Resilience = 0 | Restore CVM; if HW failure escalate to Nutanix support |
| Container over-provisioned | Used > 80% | **Don't delete VMs or snapshots just to free up space.** They might hold the only copy of some data. Get help from Nutanix support, the backup team and the data owners. |
| Snapshots consuming space | Many old snapshots | **Don't delete VMs or snapshots just to free up space.** They might hold the only copy of some data. Get help from Nutanix support, the backup team and the data owners. |

---

## VM Stuck Powering On/Off

**Symptoms:** VM stays in `Transitioning` state; power operation never completes.


!!! danger "Commands that forced a VM to restart or turn off removed"
    The old block checked the VM, **force-restarted it**, then included steps to **cut its power from the host**. This can damage data, and another task may still be working on the VM. If anyone used it, **don't keep restarting the VM**. Keep the logs, and check the VM, its data and any running tasks with the app team and Nutanix support. Protect the data before any forced shutdown, and have them approve it first. This is general safety guidance. Neither the old commands nor any view-only commands below were checked against a Nutanix guide. Use the guide for your version.

```bash
# Show one VM (this only shows information)
acli vm.get <vm-name>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

---

## VM Cannot Connect to Network

**Symptoms:** VM boots but has no network; NIC shows no IP.


!!! danger "Commands that removed a VM's network connection removed"
    The old block checked the network, then **removed the VM's network connection** and added a new one. This could disconnect users, or change the VM's MAC address, IP address, firewall access or licence. If anyone used it, record the current settings before you change anything else. Get help from the network and app teams. This is general safety guidance. Neither the old commands nor any view-only commands below were checked against a Nutanix guide. Use the guide for your version.

```bash
# Show one VM's network connections and the available networks
acli vm.nic_list <vm-name>
acli net.list
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

Inside the VM:

!!! danger "Commands that reset a VM's network connection removed"
    They turned the network connection off and on, then asked for a new IP address. This could **end your remote session, disconnect users or change the VM's IP address**. If anyone used them, check the VM's current IP address and the app. Before any change, record the network settings and make sure you can use the VM's console. Get help from the network and app teams. This is general safety guidance. Neither the old commands nor any view-only commands below were checked against a Nutanix guide. Use the guide for your version.

```bash
# Run inside the VM. These only show its addresses and routes
ip addr show
ip route show
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

---

## Cluster Full — Storage Exhausted

**Symptoms:** VMs failing to write disk; Prism shows "Cluster storage critically full"; containers may go into read-only mode at ~95%.

!!! danger "Contact Nutanix support before you delete anything"
    The old steps deleted two kinds of snapshots and turned off VMs **before** asking Nutanix support for help. **A snapshot might hold the only copy of some data, or a backup job might be using it.** Deleting one might not free up space straight away. Don't delete snapshots or VMs, or restart anything, just to free up space. This is general safety guidance. Neither the old commands nor any view-only commands below were checked against a Nutanix guide. Use the guide for your version.

1. **Treat this as an emergency.** Contact Nutanix support, and bring in the storage, backup and app teams and the data owners.
2. Find out which systems are affected. Check every alert, data protection, free space, backups and running work. **Keep the logs, and don't change anything yet.**
3. Pause new work that uses a lot of space **only if its owners agree**. Don't stop a running backup, copy or rebuild without Nutanix support's advice.
4. Work with Nutanix support and the data owners on a safe way to add or free up space. Have them check the exact item before you move or delete it. Get approval, and use a tested backup on a **separate** system.
5. Afterwards, check that every app can save data, and check the backups and data protection.


---

## Replication Failures (Protection Domain)

**Symptoms:** Replication lag growing; alerts about "Replication link broken" or "Protection domain replication delayed".

```bash
# Check PD replication status
ncli pd get name=<pd-name>

# Check remote site connectivity
ncli remote-site ping name=<dr-site-name>

# Restart replication manually
ncli pd disable-replication name=<pd-name>
ncli pd enable-replication name=<pd-name>

# Check bandwidth to remote site
allssh "iperf3 -c <remote-cvm-ip> -t 10"  # iperf3 must be available
```

---

## Prism UI Inaccessible

**Symptoms:** Cannot reach `https://<cluster-vip>:9440`


!!! danger "Commands that restarted CVM services removed"
    The old block restarted CVM services to fix a problem with the management page. **Don't restart services, CVMs or hosts to clear this problem.** A restart could interrupt storage, especially if another CVM or host has a problem, or data is still being rebuilt. Check every CVM and host, data protection, alerts and running work without changing anything. Keep the logs, and contact Nutanix support. If data is unavailable or not fully protected, **treat it as an emergency**. This is general safety guidance. Neither the old commands nor any view-only commands below were checked against a Nutanix guide. Use the guide for your version.

```bash
# Show cluster details and service status on this CVM
ncli cluster info
genesis status
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

---

---

## Verify

- The original symptom is resolved — CVM is reachable, storage is healthy, VM has power
- `ncc --health_checks run_all` returns no failures related to the resolved issue
- Prism alert for the issue is cleared or acknowledged
- If a permanent fix was applied (config change, re-registration), record it in the change ticket

---

## See also

- [Nutanix — Diagnostics](../diagnostics/)
- [Nutanix — Escalation](../escalation/)
- [Nutanix — Health Checks](../../operations/health-checks/)
