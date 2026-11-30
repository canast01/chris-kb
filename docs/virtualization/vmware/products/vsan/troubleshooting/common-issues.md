---
tags:
  - troubleshooting
  - vmware
  - vsan
  - vsphere-8
search:
  boost: 2
---
# vSAN — Common Issues

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
![vSAN — Common Issues](../../../../../assets/virtualization-vmware-vsan-troubleshooting-common-issues.svg)

```bash
# 1. Cluster membership and overall status
esxcli vsan cluster get

# 2. Health check summary (all built-in checks)
esxcli vsan health cluster list

# 3. Object health — filter for non-healthy
esxcli vsan debug object list | grep -v "Healthy"

# 4. Active resync operations
esxcli vsan debug resync summary get

# 5. Disk group status
esxcli vsan storage list

# 6. Network: unicast peers this host knows about (run the vSAN network
#    health checks / Test-VsanNetworkPerformance in PowerCLI for a full test)
esxcli vsan cluster unicastagent list
```

```text
Normal vSAN:
Host 1 ──── data copy 1
Host 2 ──── data copy 2  ← redundancy
Host 3 ──── data copy 3

If Host 2 goes down or a disk fails:
Host 1 ──── data copy 1
Host 2 ──── REBUILDING ← resync happening
Host 3 ──── data copy 3
              │
              └── heavy I/O on remaining hosts
                  → VM performance suffers
```
```bash
esxcli vsan debug resync summary get
# Wait until bytesToSync = 0
```

```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

```bash
# Find degraded/absent objects
esxcli vsan debug object list | grep -v "Healthy"

# Get detail (components, hosts, disks) on a specific object UUID
esxcli vsan debug object list -u <object-uuid>

# Objects with absent components
esxcli vsan debug object list | grep -i absent
```

```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown command or namespace vsan debug object` | Verify vSAN is licensed and enabled on the cluster; run `esxcli vsan cluster get` to confirm vSAN status. |
    | `Error: Invalid object UUID format` | Ensure the UUID is exactly 36 characters in the format `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx` with no extra spaces. |
```powershell
# vSAN network performance test (PowerCLI) — loss or low bandwidth indicates
# network issues; check switch, NIC, or vDS configuration
Test-VsanNetworkPerformance -Cluster <cluster>
```

```text
Output varies; see the cmdlet help in VMware.VimAutomation.Storage: https://www.powershellgallery.com/packages/VMware.VimAutomation.Storage/13.5.2.25952617
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: VSAN is not enabled on this host` | Enable VSAN on the host via vSphere Client or run `esxcli vsan cluster join`. |
    | `Error: Could not resolve hostname esx-node-02.lab.local` | Verify DNS resolution is working and all cluster nodes are reachable on the management network. |
    | `Error: Permission denied` | Run the command with root privileges or as a user with vSAN administration rights. |
```bash
# Check object state
esxcli vsan debug object list | grep -i "inaccessible"

# Check host count in cluster
esxcli vsan cluster get | grep -i "member"

# Network partition check — unicast peers known to this host
esxcli vsan cluster unicastagent list
```

```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `VSAN is not enabled on this host` | Run `esxcli vsan cluster join --cluster-uuid=<uuid>` to enable vSAN on the host. |
    | `Network partition detected: Host isolation` | Check physical network connectivity and verify vSAN VMkernel port configuration with `esxcli vsan network list`. |
    | `Command timed out waiting for cluster response` | Verify all cluster hosts are powered on and accessible, then retry the command. |
```bash
# Check and remove throttle (if set too low)
esxcli vsan resync throttle get
esxcli vsan resync throttle set --level 0  # 0 = no throttling

# Check capacity
esxcli vsan storage list

# Identify blocked components
esxcli vsan debug object list | grep -i "stale\|absent"
```

```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: The VSAN service is not running on this host` | Run `esxcli vsan cluster get` to verify VSAN is enabled, then restart the vSAN management daemon with `/etc/init.d/vsanmgmtd restart` ([Broadcom KB 318410](https://knowledge.broadcom.com/external/article/318410)). |
    | `Error: Permission denied` | Ensure your account has VSAN administrator privileges; use `esxcli system permission list` to verify role assignments. |
```bash
# Check disk group and disk status
esxcli vsan storage list

# Check for hardware errors on the disk
esxcli storage core device list | grep <naa>

# Check disk controller driver version
esxcli software vib list | grep -i <controller-vendor>

# VMkernel log — disk errors
grep -i "scsi\|disk\|naa" /var/log/vmkernel.log | grep -i "error\|fail" | tail -30
```

```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

```bash
# Per-disk vSAN detail (health, congestion); per-disk IOPS/latency come from
# the vSAN performance service (vSphere Client or PowerCLI Get-VsanStat)
esxcli vsan debug disk list

# VMDKs on the local vSAN datastore
esxcli vsan debug vmdk list

# Check vSAN network latency
vmkping -I vmk2 -d -s 8972 <peer_vmk_ip>
```

```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `vSAN is not enabled on this host` | Run `esxcli vsan cluster get` to verify vSAN is configured, then enable it via vCenter or `esxcli vsan cluster new`. |
    | `Unable to resolve host address <peer_vmk_ip>` | Verify the peer ESXi hostname or IP is correct and that vmk2 is bound to the vSAN network (check with `esxcli network ip interface list`). |
    | `No route to host` | Confirm vSAN VMkernel adapters are on the same subnet and vSAN network connectivity is not blocked by firewall rules or VLAN misconfiguration. |
```bash
# List vSAN VMkernel adapters
esxcli vsan network list

# Verify MTU
vmkping -I vmk2 -d -s 8972 <peer_vmk_ip>
# Failure = MTU mismatch along the path

# Check unicast agent list
esxcli vsan cluster unicastagent list
# All cluster host vSAN vmk IPs should appear as unicast agents
```
```powershell
# 1. Find VMs with large snapshots
Get-VM | Get-Snapshot | Select VM, Name, SizeGB, Created |
    Sort-Object SizeGB -Descending | Format-Table -AutoSize

# 2. Find VMs with large swap files (memory overhead)
# vSAN swap files equal the VM's configured RAM size
Get-VM | Select Name, MemoryGB | Sort-Object MemoryGB -Descending | Select -First 20

# 3. Find VMs with thick-provisioned disks in thin-by-default policies
Get-HardDisk -VM * | Where-Object { $_.StorageFormat -eq "Thick" } |
    Select Parent, Name, CapacityGB, StorageFormat
```
```powershell
# vSAN network performance test (PowerCLI) — packet loss to one or more hosts
Test-VsanNetworkPerformance -Cluster <cluster>
```

```text
Output varies; see the cmdlet help in VMware.VimAutomation.Storage: https://www.powershellgallery.com/packages/VMware.VimAutomation.Storage/13.5.2.25952617
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: VSAN cluster not initialized` | Run `esxcli vsan cluster get` to verify VSAN is enabled on all hosts; reinitialize the cluster if needed. |
    | `Error: Unable to reach one or more hosts` | Verify network connectivity and firewall rules allow VSAN multicast traffic (224.0.0.1:12345) between all hosts. |
    | `Error: Command not found` | Ensure you are running this command on an ESXi host with VSAN enabled; this command is not available on non-VSAN clusters. |
```bash
esxcli vsan storage list | grep "Format Version"
```

```text title="Expected output"
Format Version: 12
Format Version: 12
Format Version: 12
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Unknown command or namespace vsan` | Ensure vSAN is licensed and enabled on the ESXi host; run `esxcli vsan cluster get` to verify vSAN is active. |
    | `grep: command not found` | This error is unlikely on ESXi; if it occurs, use `esxcli vsan storage list | grep "Format"` or verify the ESXi shell is properly initialized. |
```bash
# Check clock on each host
esxcli system time get

# NTP status
esxcli system ntp get
ntpq -p
```
```powershell
# List non-compliant VMs
Get-SpbmEntityConfiguration | Where-Object { $_.ComplianceStatus -ne "compliant" } |
    Select Entity, StoragePolicy, ComplianceStatus
```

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

- **Access:** SSH to vCenter Shell and ESXi hosts; vSphere Client read access
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

---

## See also

- [vSAN Cluster Health — Internals](../../../../internals/vsan-cluster-health/)
- [vSAN — Operations](../../operations/)
- [Scenarios — vSAN Disk Failure](../../../../topics/scenarios/vsan-disk-component-failure/)

---

## Verify resolution

- **Alarms cleared:** Home → Alarms — the triggering alarm is no longer active
- **Event log:** confirm no new related error events in the last 5 minutes
- **Safe check:** check the status without changing anything. Don't repeat a recovery, failover, deletion or other live change just to prove the fix worked
- **Monitor:** leave the vSphere Client open for 10 minutes and confirm the issue does not recur
