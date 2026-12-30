---
tags:
  - troubleshooting
  - vmware
  - vsan
  - vsphere-8
search:
  boost: 1.5
description: "vSAN diagnostic commands: check all vSAN health checks from the Skyline Health UI and esxcli, inspect object and component health with esxcli vsan debug..."
---
# vSAN — Diagnostics

<div class="kb-summary">
vSAN diagnostic commands: check all vSAN health checks from the Skyline Health UI and esxcli, inspect object and component health with esxcli vsan debug, run MTU tests and vmkping to isolate network partition issues, collect SMART data and LSOM errors for disk failures, and generate the vCenter and ESXi support bundle for VMware SRs.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>
![vSAN — Diagnostics](../../../../../assets/virtualization-vmware-vsan-troubleshooting-diagnostics.svg)

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
step_1_check_vsan_skyline_health: "Step 1 — Check vSAN Skyline Health" {shape: rectangle}
step_2_performance_diagnostics: "Step 2 — Performance diagnostics" {shape: rectangle}
step_3_object_and_component_diagnost: "Step 3 — Object and component diagnostics" {shape: rectangle}
step_4_network_diagnostics: "Step 4 — Network diagnostics" {shape: rectangle}
step_5_disk_and_disk_group_diagnosti: "Step 5 — Disk and disk group diagnostics" {shape: rectangle}
step_6_advanced_diagnostics_vsish_an: "Step 6 — Advanced diagnostics (vsish and RVC)" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> step_1_check_vsan_skyline_health: investigate
symptom -> step_2_performance_diagnostics: investigate
symptom -> step_3_object_and_component_diagnost: investigate
symptom -> step_4_network_diagnostics: investigate
symptom -> step_5_disk_and_disk_group_diagnosti: investigate
symptom -> step_6_advanced_diagnostics_vsish_an: investigate
step_1_check_vsan_skyline_health -> resolution
step_2_performance_diagnostics -> resolution
step_3_object_and_component_diagnost -> resolution
step_4_network_diagnostics -> resolution
step_5_disk_and_disk_group_diagnosti -> resolution
step_6_advanced_diagnostics_vsish_an -> resolution
```

## Before you begin

- **Access:** vSphere Client with cluster admin privileges; SSH to ESXi hosts as root; SSH to VCSA as root
- **Gather first:** the specific symptom (object UUID from vSAN alarm, affected VM name, latency metric, health check name), the affected host or disk, and when the issue started
- **Scope:** confirm whether the issue affects one object, one disk group, one host, or the whole cluster — check vSAN health UI first before running CLI commands
- **Performance Service:** vSAN performance graphs require the vSAN Performance Service to be enabled on the cluster; without it, no historical data is available

---

## Step 1 — Check vSAN Skyline Health

```bash
# From ESXi shell — run the built-in health check
esxcli vsan health cluster list

# Or run it from vSphere Client:
# vSphere Client → Cluster → Monitor → vSAN → Skyline Health → Retest
```

| Health category | What it checks |
|---|---|
| Data | Object policy compliance, rebuild capacity, resync status |
| Network | MTU, multicast, vSAN VMkernel reachability |
| Physical disk | SMART, capacity tier health, deduplication metadata |
| Cluster | Advanced configuration consistency, vCenter connectivity |
| Performance | Performance service status, stats DB disk usage |

**Key CLI checks from ESXi shell:**

```bash
# Cluster partition status
esxcli vsan cluster get
# Expected: Sub-Cluster Master UUID matches across all hosts

# All hosts in the vSAN cluster
esxcli vsan cluster unicastagent list

# vSAN network interfaces and tagged VMkernel adapters
esxcli vsan network list
# Expected: a VMkernel adapter with vSAN traffic type
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Agent State: AGENT_UNREACHABLE` | Check the vSAN daemons on the affected host (cmmdsd, clomd, epd, vsanmgmtd) and restart any that are stopped, per [Broadcom KB 318410](https://knowledge.broadcom.com/external/article/318410). |
    | `No VMkernel adapter with vSAN traffic type found` | Configure a vSAN-enabled VMkernel adapter on the host using `esxcli vsan network ip add -i vmk1 -T vsan`. |

---

## Step 2 — Performance diagnostics

### Baseline CLI checks

```bash
# SSH to ESXi host as root

# Real-time vSAN performance statistics
esxcli vsan perf get

# VMDK-level performance (per running virtual disk)
esxcli vsan debug vmdk list

# Physical disk I/O breakdown
esxcli vsan debug disk list
```

### vSAN Performance from vCenter UI

vSphere Client → Cluster → Monitor → vSAN → Performance

| View | Key Metrics |
|---|---|
| Cluster | Read IOPS, Write IOPS, Read Throughput, Write Throughput, Read Latency, Write Latency |
| Host | Per-host breakdown of the above |
| Disk Group | Cache write buffer utilisation, capacity disk IOPS |
| VM | Per-VM front-end IOPS and latency (requires Performance Service) |
| Virtual Disk | Per-VMDK IOPS and latency |

**Alert thresholds for investigation:**

| Metric | Investigate at |
|---|---|
| Read latency (front-end) | > 10 ms sustained |
| Write latency (front-end) | > 20 ms sustained |
| Back-end read latency | > 30 ms (indicates disk issue, not just resync) |
| Congestion | > 0 for > 5 minutes |
| Cache write buffer (OSA) | > 95% sustained |

### Collect performance statistics via CLI

```bash
# Per-disk vSAN detail (health, capacity, congestion). Per-disk IOPS and
# latency come from the vSAN performance service (vSphere Client / Get-VsanStat)
esxcli vsan debug disk list

# Network latency between hosts (MTU-sized packets)
vmkping -I vmk2 -d -s 8972 <peer_vmk_ip> -c 100

# Check for NIC errors (drops, errors, retransmits)
esxcli network nic stats get -n vmnic2
```


```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

### Identify noisy VMs

```powershell
# PowerCLI — top 10 VMs by write IOPS over last 1 hour
$cluster = Get-Cluster "VSAN-LON-01"
$end   = Get-Date
$start = $end.AddHours(-1)

Get-VM -Location $cluster | ForEach-Object {
    $stats = Get-Stat -Entity $_ -Stat "disk.write.average" `
        -Start $start -Finish $end -IntervalMins 5 -ErrorAction SilentlyContinue
    if ($stats) {
        [PSCustomObject]@{
            VM   = $_.Name
            AvgWriteKBps = [Math]::Round(($stats | Measure-Object -Property Value -Average).Average, 0)
        }
    }
} | Sort-Object AvgWriteKBps -Descending | Select -First 10
```

---

## Step 3 — Object and component diagnostics

### List all objects and health

```bash
# List all vSAN objects
esxcli vsan debug object list

# Objects that are not healthy
esxcli vsan debug object list | awk '/Object UUID:/{u=$NF} /Health:/ && !/Health: healthy/{print u, $0}'

# Filter by specific health states
esxcli vsan debug object list | grep -i "absent"
esxcli vsan debug object list | grep -i "degraded"
esxcli vsan debug object list | grep -i "inaccessible"
```

### Object detail

```bash
# Detailed view of a specific object (get UUID from object list)
esxcli vsan debug object list -u <object-uuid>
```


```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

This shows:
- Object type (vmnamespace, vmswap, vdisk)
- Component locations (which host/disk each component is on)
- Component health state
- Active policy and current compliance

### Component detail

```bash
# esxcli has no separate component list: components are shown per object
# by `vsan debug object list`. Objects filtered by component owner:
esxcli vsan debug object list --comp-owner <component-owner-uuid>

# Objects with absent components
esxcli vsan debug object list | grep -i "absent"
```


```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Could not connect to the local dcui or hostd process after 30 seconds.` | Restart the management agent with `/etc/init.d/hostd restart` ([Broadcom KB 320280](https://knowledge.broadcom.com/external/article/320280)). |

### Map object to VM

```powershell
# Find which VM owns a specific vSAN object UUID
Connect-VIServer <vcenter>

$targetUUID = "<object-uuid>"
Get-VM | ForEach-Object {
    $vm = $_
    $vm.ExtensionData.Config.Hardware.Device |
        Where-Object { $_ -is [VMware.Vim.VirtualDisk] } |
        ForEach-Object {
            if ($_.Backing.BackingObjectId -eq $targetUUID) {
                Write-Host "VM: $($vm.Name), Disk: $($_.DeviceInfo.Label)"
            }
        }
}
```

---

## Step 4 — Network diagnostics

### End-to-end connectivity test

```bash
# Unicast agents (peer vSAN IPs) known to this host
esxcli vsan cluster unicastagent list

# Manual ping to specific peer (replace with peer vSAN vmkernel IP)
vmkping -I vmk2 192.168.100.11

# Large packet test (MTU 9000)
vmkping -I vmk2 -d -s 8972 192.168.100.11

# Test to all cluster hosts (scripted)
PEERS="192.168.100.11 192.168.100.12 192.168.100.13"
for p in $PEERS; do
    echo -n "Ping $p: "
    vmkping -I vmk2 -d -s 8972 $p -c 10 | grep -E "loss|received"
done
```


```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

### Verify vSAN VMkernel configuration

```bash
# Confirm vmkernel adapter and vSAN tag
esxcli vsan network list
esxcli network ip interface tag get -i vmk2
# Expected output: VSAN tag present

# Verify IP and MTU
esxcli network ip interface list | grep -A10 vmk2

# Check routing — all vSAN peers must be on same subnet or route must exist
esxcli network ip route ipv4 list
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `VSAN tag not present on vmk2` | Assign the VSAN tag to vmk2 with `esxcli vsan network ip add -i vmk2`. |

### NIC and switch diagnostics

```bash
# Check NIC link speed and duplex
esxcli network nic get -n vmnic2

# Check for NIC errors
esxcli network nic stats get -n vmnic2

# Check CDP/LLDP — what switch port is connected
esxcli network nic get -n vmnic2 | grep -i "CDP\|LLDP\|switch"
```

Expected NIC state: 25 GbE or 10 GbE, full duplex, zero errors. Any errors/discards on the NIC indicate physical layer issues (cable, SFP, switch port).

---

## Step 5 — Disk and disk group diagnostics

### Disk health

```bash
# All vSAN storage devices and their health
esxcli vsan storage list

# SMART data for a specific disk
esxcli storage core device smart get -d <naa>
# Check: Reallocated sectors, Pending sectors, Uncorrectable errors — any non-zero = failing drive

# Disk I/O errors in vmkernel log
grep "naa.<device-id>" /var/log/vmkernel.log | grep -i "err\|fail\|abort" | tail -20
```

### Disk group status

```bash
# Disk group composition — cache and capacity disks
esxcli vsan storage list | grep -E "Is SSD|Disk Group UUID|naa\.|Display Name|Tier"

# Check for LSOM errors
grep -i "lsom\|diskgroup" /var/log/vmkernel.log | grep -i "err\|fail" | tail -30
```

> There is no `esxcli vsan` disk consistency-check command. Use the vSAN health service physical disk checks (`esxcli vsan health cluster list`), or `esxcli vsan debug disk summary get` for a per-disk summary ([ESXCLI vsan reference](https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html)).

---

## Step 6 — Advanced diagnostics (vsish and RVC)

### vsish diagnostics

`vsish` (vSphere Internal Shell) provides low-level kernel statistics. Use only when directed by VMware Support.

```bash
# Access vsish
vsish

# List vSAN disk information at kernel level
get /vmkModules/lsom/disks/

# Get specific disk stats
get /vmkModules/lsom/disks/<disk-uuid>/stats

# CMMDS internal state
get /reliability/cmmds/

# Exit vsish
exit
```

### RVC diagnostic commands (legacy)

!!! warning "RVC is deprecated starting with VCF 9.0"
    Starting with VCF 9.0, RVC and its Ruby components (Rbvmomi) in vCenter are deprecated; Broadcom recommends PowerCLI, DCLI or the vCenter UI ([VCF 9.0 vSAN product support notes](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/release-notes/vmware-cloud-foundation-90-release-notes/platform-product-support-notes/product-support-notes-vsan.html)). The commands below are legacy (vSAN 8.x and earlier) and limited to names listed in [Broadcom KB 326527](https://knowledge.broadcom.com/external/article/326527).

```bash
# SSH to VCSA, then launch RVC (legacy 8.x)
rvc administrator@vsphere.local@localhost

# Navigate to cluster
ls
cd localhost/Production/computers/VSAN-LON-01/

# Cluster summary per host
vsan.cluster_info .

# Disk stats per host
vsan.disks_stats .

# Resync dashboard
vsan.resync_dashboard .

# Full state check
vsan.check_state -re .
```


```text
Output varies; see Broadcom KB 326527: https://knowledge.broadcom.com/external/article/326527
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to connect to vCenter. Connection refused` | Verify vCenter hostname/IP is reachable; on VCF 9.0 and later RVC is deprecated, so use PowerCLI or the vSphere Client instead. |
    | `command not found` for a `vsan.*` name | Use only the names in Broadcom KB 326527 (`vsan.cluster_info`, `vsan.resync_dashboard`, `vsan.disks_stats`, `vsan.disks_info`, `vsan.object_info`, `vsan.vm_object_info`, `vsan.vm_perf_stats`, `vsan.check_state`) and run them from the cluster path (use `ls` to navigate). |

RVC is deprecated starting with VCF 9.0. vSAN 9.x clusters should use `esxcli vsan`, PowerCLI, DCLI and the Skyline Health UI.

---

## Step 7 — Collect support bundle

Collect a support bundle before opening a VMware support case. The bundle includes logs from all cluster hosts and vCenter.

### From vCenter UI

vSphere Client → Menu → Administration → Export System Logs

Select:
- vCenter Server logs
- All ESXi hosts in the vSAN cluster
- Include vSAN logs (checkbox in the export dialog)

This generates a `.zip` file with all logs consolidated.

### From VCSA shell

```bash
# Sign in to vCenter over SSH, type "shell", then run:
vc-support -l
```

```text title="What to look for"
The name of the finished bundle. It's saved in /storage/log.
Copy it to your computer, then delete it so the log disk doesn't fill up.
```

Source: [Broadcom KB 330178](https://knowledge.broadcom.com/external/article/330178/collecting-diagnostic-information-for-vm.html).

### From ESXi shell (individual host)

```bash
# On the ESXi host: save the bundle to a datastore with enough free space
vm-support -w /vmfs/volumes/<datastore>
```

```text title="What to look for"
The last lines give the full path of the .tgz file. Copy it off the host, then delete it from the datastore.
```

**A normal host bundle already includes the vSAN traces.** Collect one from **every host in the cluster**, then collect the vCenter bundle. Collect the hosts first, because their logs are overwritten sooner.

From vSAN 8.0 Update 1, `vm-support -a Storage:VSANTracesExtended -w <local datastore path>` can also collect longer traces. **They can be over 500 GB**, so check the size first and only do this if support asks.

Source: [Broadcom KB 327035](https://knowledge.broadcom.com/external/article/327035/how-to-collect-vsan-support-logs-and-upl.html).

### vSAN-specific log collection

```bash
# Show the vSAN trace configuration (trace file path, rotation, sizes)
esxcli vsan trace get
```


```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | A vSAN daemon is not running | Restart it on the host, e.g. `/etc/init.d/cmmdsd restart` or `/etc/init.d/vsanmgmtd restart` ([Broadcom KB 318410](https://knowledge.broadcom.com/external/article/318410)). |

---

## Log locations

| Log / Source | Path / Command | What to look for |
|---|---|---|
| vSAN health | vSphere Client → Cluster → Monitor → vSAN → Skyline Health | Failed health checks with recommended actions |
| vmkernel.log | `/var/log/vmkernel.log` on ESXi | LSOM errors, disk faults, network partition events |
| vsan_health.log | `/var/log/vmware/vsan-health/vsan-health.log` on VCSA | Health service internal errors |
| vSAN performance | vSphere Client → Monitor → vSAN → Performance | Latency, IOPS, throughput graphs |
| cmmds dump | `cmmds-tool.py enumerate -d /tmp/dump.json` on ESXi | Object/component UUID mapping and state |
| vSAN trace | `esxcli vsan trace get` on ESXi | Detailed I/O path events for VMware Support |
| Support bundle | `vc-support -l` on VCSA + `vm-support` on every ESXi host | All-in-one — required for VMware SR |

---

## See also

- [vSAN — Common Issues](../common-issues/)
- [vSAN — Escalation](../escalation/)

## Verify resolution

- vSAN Skyline Health shows all checks green: vSphere Client → Cluster → Monitor → vSAN → Skyline Health
- `esxcli vsan debug object health summary get` shows 0 in every row except `healthy`
- `vmkping -I vmk2 -d -s 8972 <peer-vmk-ip>` shows 0% packet loss to all cluster peers
- vSAN Performance graphs show latency below thresholds (read < 10 ms, write < 20 ms)
- No new LSOM or disk errors: `grep -i "lsom\|fail" /var/log/vmkernel.log | tail -10`
- `esxcli vsan cluster get` shows consistent Sub-Cluster Master UUID across all hosts
