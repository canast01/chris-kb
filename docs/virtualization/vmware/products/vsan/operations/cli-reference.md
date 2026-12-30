---
tags:
  - operations
  - vmware
  - vsan
  - vsphere-8
description: "Commonly used ESXi shell and PowerCLI commands for managing and troubleshooting vSAN clusters. vSAN is VMware's hyper-converged storage solution — it..."
---
# vSAN Operations — CLI Reference

<div class="kb-summary">
Commonly used ESXi shell and PowerCLI commands for managing and troubleshooting vSAN clusters. vSAN is VMware's hyper-converged storage solution — it pools the local disks of multiple ESXi hosts into a shared datastore.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>
![vSAN Operations — CLI Reference](../../../../../assets/virtualization-vmware-vsan-operations-cli-reference.svg)

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Quick Reference

| Task | Command |
|---|---|
| Cluster membership and health | `esxcli vsan cluster get` |
| List all health checks and status | `esxcli vsan health cluster list` |
| Details for one health check | `esxcli vsan health cluster get -t "<test name>"` |
| List disk groups | `esxcli vsan storage list` |
| Object health summary | `esxcli vsan debug object health summary get` |
| Resync queue | `esxcli vsan debug resync summary get` |
| Resync detail | `esxcli vsan debug resync list` |
| Check resync throttle | `esxcli vsan resync throttle get` |
| Set resync throttle (Mbps, 0-512; 0 = no throttling) | `esxcli vsan resync throttle set --level 500` |
| Network performance test (PowerCLI) | `Test-VsanNetworkPerformance -Cluster <cluster>` |
| MTU jumbo frame test | `vmkping -I vmk2 -d -s 8972 <peer_vmk_ip>` |
| Add disk group | `esxcli vsan storage add -s <ssd_naa> -d <cap_naa>` |
| Remove disk group | No command shown. Read [this warning](#evacuate-before-removal) first |
| Performance service status | `esxcli vsan perf get` |
| Per-VMDK performance stats | `esxcli vsan debug vmdk list` |
| Per-disk vSAN detail (health, capacity) | `esxcli vsan debug disk list` |

---

## Skyline Health

**From vCenter UI:**
Cluster → Monitor → vSAN → Skyline Health

Equivalent CLI commands (run from any host in the cluster):

```bash
esxcli vsan health cluster list
esxcli vsan health cluster get -t "<test name>"
```


```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

Check performance service status:

```bash
esxcli vsan perf get
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: vSAN service is not running` | Check the vSAN daemons on the host and restart the stopped one (for example `/etc/init.d/vsanmgmtd restart`), per [Broadcom KB 318410](https://knowledge.broadcom.com/external/article/318410). |

---

## Health & Diagnostics

vSAN health checks validate everything from disk capacity to network connectivity to object compliance. Run these after any hardware change or when investigating performance issues.

```bash
# Summary health (pass/fail for all health checks)
esxcli vsan health cluster list

# Detailed trace output
esxcli vsan trace get

# List all VM object components and their health
esxcli vsan debug object list

# Show only objects that are not healthy, with their UUID. No output = all healthy
esxcli vsan debug object list | awk '/Object UUID:/{u=$NF} /Health:/ && !/Health: healthy/{print u, $0}'

# Objects with absent components (data on a failed or removed host)
esxcli vsan debug object list | grep -i absent

# Active resync operations (rebuilds, rebalances, migrations)
esxcli vsan debug resync list
esxcli vsan debug resync summary get

# Object health summary (counts of objects per health state)
esxcli vsan debug object health summary get
```


```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```
---

## Disk Groups

A disk group is the fundamental storage unit in vSAN. Each disk group has one cache SSD (handles writes and accelerates reads) and one or more capacity disks (where data actually lives). Each ESXi host can have up to five disk groups.

### List Disk Groups and Devices

```bash
# All vSAN storage devices — shows SSD (cache tier) and capacity disks
esxcli vsan storage list

# Summary: which SSD is the group leader for each group
esxcli vsan storage list | grep -E "Is SSD|Disk Group UUID|VSAN UUID"
```

### Disk and Group Statistics

```bash
# Per-disk vSAN detail (health, capacity, congestion); I/O metrics come from the
# vSAN performance service (vSphere Client or PowerCLI Get-VsanStat)
esxcli vsan debug disk list

# Per-disk detail (include health state)
esxcli vsan storage list | grep -E "naa\.|Health|State"
```


```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

### Add Disks / Create Disk Group

```bash
# Add a cache SSD and one or more capacity disks (creates new disk group)
esxcli vsan storage add -s <ssd_naa> -d <capacity_naa1> -d <capacity_naa2>

# Add capacity disk to existing disk group
esxcli vsan storage add -s <existing_ssd_naa> -d <new_capacity_naa>
```

### Evacuate Before Removal

!!! danger "Removing a disk doesn't move its data first by default"
    In Broadcom's esxcli 9.0 reference, `esxcli vsan storage remove` uses **`noAction`** unless you set `-m`. That means vSAN data **isn't moved off** before the disk is removed. With `-s`, it removes the cache SSD and **every capacity disk** behind it. We haven't checked other versions. Source: [Broadcom esxcli reference](https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html).

    This page used to say that vSAN moved the data first. **That was wrong, so don't use saved copies of the removal commands.** Don't remove a disk if any object is degraded, absent or inaccessible, or if you aren't sure. Protect the current data first, then contact Broadcom support. Use the guide for your exact version, and check whether the cluster uses vSAN OSA or ESA. Have a second person check the host and disk ID, and get approval from the data owner. This is a general safety rule, not a vendor procedure.

This command only shows what moving the data would involve. It doesn't move any data, and its result doesn't prove that it's safe to remove a disk:

```bash
esxcli vsan debug evacuation precheck -e <device_naa>
```

```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

### Disk Group Health

```bash
# Check for degraded or absent components
esxcli vsan debug object list | grep -iE "absent|degraded"

# vSAN health check — disk layer
esxcli vsan health cluster list | grep -i disk

# Object health summary
esxcli vsan debug object health summary get
```


```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

### Disk Group Best Practices

| Guideline | Reason |
|---|---|
| 1 SSD : 7 capacity disks max | Beyond 7, cache hit rate drops significantly |
| Evacuate before any disk removal | Prevents component loss |
| Match capacity disk sizes within a group | Avoids uneven wear and wasted space |
| Check `esxcli vsan debug resync list` before maintenance | Ensure no active rebuild before removing another disk |
| Replace failed disk within 24h | vSAN has single-failure tolerance — second failure = data loss |

---

## Networking (vSAN VMkernel)

vSAN requires a dedicated VMkernel adapter tagged for vSAN traffic. All hosts in the cluster communicate via this interface using unicast (since vSAN 6.6). MTU should be 9000 (jumbo frames) end-to-end for best performance.

### vSAN VMkernel Adapters

```bash
# List VMkernel adapters tagged for vSAN traffic
esxcli vsan network list

# Unicast agent list — shows the peer IPs this host sends vSAN traffic to
esxcli vsan cluster unicastagent list
```


```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Could not retrieve vSAN network information` | Verify the host is vSAN-enabled with `esxcli vsan cluster get`; if a vSAN daemon is stopped, restart it per [Broadcom KB 318410](https://knowledge.broadcom.com/external/article/318410). |

### Connectivity Test

`esxcli vsan` has no network test command. Use the vSAN network performance test from PowerCLI (or the vSAN health network checks), and `vmkping` for per-peer checks:

```powershell
# vSAN network performance test across the cluster (PowerCLI, VMware.VimAutomation.Storage)
Test-VsanNetworkPerformance -Cluster <cluster>
```


```text
Output varies; see the cmdlet help in VMware.VimAutomation.Storage: https://www.powershellgallery.com/packages/VMware.VimAutomation.Storage/13.5.2.25952617
```

### Verifying VMkernel Tagging

```bash
# Confirm vmk is tagged for vSAN
esxcli network ip interface tag get -i vmk2

# Expected output includes: VSAN

# Add vSAN tag to a VMkernel (if missing)
esxcli network ip interface tag add -i vmk2 -t VSAN
```

### MTU Verification

vSAN performs best with jumbo frames (MTU 9000) end-to-end:

```bash
# Check VMkernel MTU
esxcli network ip interface list | grep -A5 vmk2

# Test large packet through physical switches (ping with don't-fragment)
vmkping -I vmk2 -d -s 8972 <peer_vmk_ip>
# Expected: no packet loss. If loss occurs — switch or NIC MTU mismatch
```

### Network Configuration Commands

```bash
# Add a vSAN VMkernel
esxcli vsan network ip add -i vmk2

# Remove a VMkernel from vSAN network config
esxcli vsan network ip remove -i vmk2
```

### Network Troubleshooting

| Symptom | Check |
|---|---|
| Cluster health: Network issues | `Test-VsanNetworkPerformance -Cluster <cluster>` (PowerCLI) and Skyline Health network checks |
| High vSAN latency | `vmkping -d -s 8972` — check MTU along path |
| Host isolated from cluster | `esxcli vsan cluster unicastagent list` — unicast agents populated? |
| vSAN VMkernel missing | `esxcli network ip interface tag get` — VSAN tag present? |

---

## PowerCLI — vSAN

PowerCLI provides a scripting interface to vSAN via vCenter. Use this for automation, scheduled health checks, and capacity reporting across multiple clusters.

```powershell
# Connect to vCenter
Connect-VIServer <vcenter>

# Cluster configuration
Get-VsanClusterConfiguration -Cluster <cluster>

# Health check (equivalent of Skyline Health UI)
Test-VsanClusterHealth -Cluster <cluster>

# Disk groups for a specific host
Get-VsanDiskGroup -VMHost <host>

# Disk inventory for a host
Get-VsanDisk -VMHost <host>

# Resync status — active rebuilds and rebalances
Get-VsanResyncingOverview -Cluster <cluster>
Get-VsanResyncingComponent -Cluster <cluster>

# Capacity usage
Get-VsanSpaceUsage -Cluster <cluster>

# Fault domains
Get-VsanFaultDomain -Cluster <cluster>

# Full vSAN health check via API (detailed)
$vhs = Get-VsanView -Id VsanVcClusterHealthSystem-vsan-cluster-health-system
$vhs.VsanQueryVcClusterHealthSummary(
    (Get-Cluster <cluster>).ExtensionData.MoRef,
    $null, $null, $true, $null, $null, 'defaultView'
)
```

---

## RVC Commands (Legacy)

!!! warning "RVC is deprecated starting with VCF 9.0"
    Starting with VCF 9.0, the Ruby vSphere Console (RVC) and its Ruby components (Rbvmomi) in vCenter are deprecated; Broadcom recommends PowerCLI, DCLI or the vCenter UI instead ([VCF 9.0 vSAN product support notes](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/release-notes/vmware-cloud-foundation-90-release-notes/platform-product-support-notes/product-support-notes-vsan.html)). The commands below are legacy, for vSAN 8.x and earlier, and use only command names listed in [Broadcom KB 326527](https://knowledge.broadcom.com/external/article/326527).

RVC (Ruby vSphere Console) was the primary vSAN diagnostic tool before vSAN 6.7. Most workflows have moved to `esxcli vsan`, PowerCLI and the Skyline Health UI.

### Connecting to RVC

```bash
# SSH to vCenter appliance, then launch RVC
rvc <user>@<vcenter_fqdn>

# Navigate the object tree
ls
cd localhost/
cd localhost/<datacenter>/computers/<cluster>/
```

### Cluster Information

```bash
# Cluster summary per host (legacy 8.x)
vsan.cluster_info <cluster_path>
```


```text
Output varies; see Broadcom KB 326527: https://knowledge.broadcom.com/external/article/326527
```

### Disk and Object Status

```bash
# Disk stats per host in the cluster
vsan.disks_stats <cluster_path>

# Detail for a specific object UUID
vsan.object_info <cluster_path> <object_uuid>
```


```text
Output varies; see Broadcom KB 326527: https://knowledge.broadcom.com/external/article/326527
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Object UUID does not exist in cluster` | Confirm the UUID is correct and the object has not been deleted; use `vsan.vm_object_info` on the VM to list its object UUIDs. |

### Resync Dashboard

```bash
# Active resync operations (rebuilds, migrations)
vsan.resync_dashboard <cluster_path>
```


```text
Output varies; see Broadcom KB 326527: https://knowledge.broadcom.com/external/article/326527
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid cluster path '<cluster_path>'` | Verify the cluster path exists and is accessible; use `ls` from `/localhost` to confirm the correct path format. |

### RVC vs Modern Alternatives

| RVC Command | Modern Equivalent |
|---|---|
| `vsan.cluster_info` | `esxcli vsan cluster get` / `Get-VsanClusterConfiguration` |
| `vsan.disks_stats` | `esxcli vsan debug disk list` |
| `vsan.resync_dashboard` | `esxcli vsan debug resync summary get` / `Get-VsanResyncingOverview` |
| `vsan.object_info` | `esxcli vsan debug object list -u <object_uuid>` |

RVC is deprecated starting with VCF 9.0; use it only against legacy vSAN 8.x and earlier clusters.

---

## Performance Commands

Use these when investigating latency, IOPS, or throughput issues. Run from the ESXi host shell.

### Performance Service Status

```bash
# Confirm performance service is collecting data
esxcli vsan perf get
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: vSAN Performance Service is not running` | Enable it with `esxcli vsan perf set --enabled true` or in the vSphere Client. |

### Per-VMDK Stats

```bash
# IOPS, latency, and throughput per virtual disk
esxcli vsan debug vmdk list
```

Look for high `ReadLatency` or `WriteLatency` values (milliseconds). Sustained values above 10 ms read / 20 ms write indicate a problem.

### Disk-Level Stats

`esxcli vsan` has no per-disk I/O statistics command. Per-disk IOPS and latency come from the vSAN performance service (vSAN performance views in the vSphere Client, or PowerCLI `Get-VsanStat`). For per-disk vSAN state from the host shell:

```bash
# Per-disk vSAN detail (health, capacity, congestion)
esxcli vsan debug disk list
```


```text
Output varies by release and cluster state; see https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Could not connect to VSAN cluster` | Verify the host is part of an active vSAN cluster with `esxcli vsan cluster get`; if a vSAN daemon is stopped, restart it per [Broadcom KB 318410](https://knowledge.broadcom.com/external/article/318410). |

### Cache Buffer Utilisation (OSA only)

```bash
# Write buffer usage per disk group — high value = cache SSD bottleneck
esxcli vsan debug disk list | grep -i "cache\|write buffer\|congestion"
```

Cache write buffer > 95% sustained = cache SSD is a bottleneck. Options: reduce write IOPS, add capacity disks to the group, or upgrade the cache SSD.

### Congestion

```bash
# Congestion count per disk group — must be 0 in healthy operation
esxcli vsan debug disk list | grep -i congestion
```

### Historical Performance (PowerCLI)

```powershell
# Query cluster-level performance data (requires Performance Service enabled)
$cluster = Get-Cluster "VSAN-LON-01"
$end = Get-Date
$start = $end.AddHours(-1)

Get-VM -Location $cluster | ForEach-Object {
    $stats = Get-Stat -Entity $_ -Stat "disk.read.latency.average","disk.write.latency.average" `
        -Start $start -Finish $end -IntervalMins 5 -ErrorAction SilentlyContinue
    if ($stats) {
        [PSCustomObject]@{
            VM         = $_.Name
            AvgReadMs  = [Math]::Round(($stats | Where-Object Stat -eq "disk.read.latency.average"  | Measure-Object Value -Average).Average, 2)
            AvgWriteMs = [Math]::Round(($stats | Where-Object Stat -eq "disk.write.latency.average" | Measure-Object Value -Average).Average, 2)
        }
    }
} | Sort-Object AvgWriteMs -Descending | Select -First 20
```

### Latency Alert Thresholds

| Metric | Normal | Investigate | Escalate |
|---|---|---|---|
| Read latency (all-flash OSA) | < 1 ms | > 5 ms sustained | > 10 ms |
| Write latency (all-flash OSA) | < 2 ms | > 10 ms sustained | > 20 ms |
| Read latency (ESA) | < 0.5 ms | > 2 ms sustained | > 5 ms |
| Write latency (ESA) | < 1 ms | > 5 ms sustained | > 10 ms |
| Congestion | 0 | Any non-zero | Sustained > 0 |

---

## See also

- [vSAN — Procedures](../procedures/)
- [vSAN — Scripts](../scripts/)
- [vSAN — Health Checks](../health-checks/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
