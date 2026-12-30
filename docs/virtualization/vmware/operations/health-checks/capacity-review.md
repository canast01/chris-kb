---
tags:
  - operations
  - vmware
  - vsphere-8
description: "Review vSphere capacity: CPU and memory after a host failure, datastores, thin disks, vSAN thresholds and snapshots."
---
# Capacity Review

<div class="kb-summary">
Check how full the platform is, and when you need more. Do it each month, and before you add many VMs.

*Applies to: vSphere 8.0*
</div>

```d2
direction: right

m: "Measure"
f: "Can one host\nfail?"
t: "How long until\nit's full?"
o: "Order in time"
m -> f -> t -> o
```

## Before you begin

- **Access:** read access to vCenter
- **Have last month's numbers.** One measurement shows how full it is, but not how fast it fills

## 1. CPU and Memory

```powershell
Get-Cluster | ForEach-Object {
    $h = @($_ | Get-VMHost | Where-Object { $_.ConnectionState -eq "Connected" })
    if ($h.Count -gt 1) {
        $total = ($h | Measure-Object MemoryTotalGB -Sum).Sum
        $used  = ($h | Measure-Object MemoryUsageGB -Sum).Sum
        $big   = ($h | Measure-Object MemoryTotalGB -Maximum).Maximum
        [PSCustomObject]@{
            Cluster            = $_.Name
            Hosts              = $h.Count
            MemUsedPct         = [math]::Round($used / $total * 100)
            MemUsedPctOneFewer = [math]::Round($used / ($total - $big) * 100)
        }
    }
}
```

`MemUsedPctOneFewer` is how full the cluster would be **without its largest host**. If it's near 100, a host failure means slow VMs, or VMs that don't start. This is a snapshot of now, so run it at a busy time.

## 2. Datastores

```powershell
Get-Datastore | Where-Object { $_.CapacityGB -gt 0 -and $_.FreeSpaceGB / $_.CapacityGB -lt 0.20 } |
    Select-Object Name, Type,
        @{N="FreeGB";  E={[math]::Round($_.FreeSpaceGB, 1)}},
        @{N="FreePct"; E={[math]::Round($_.FreeSpaceGB / $_.CapacityGB * 100, 1)}}
```

## 3. Thin Disks

Thin disks promise more space than they use. If they all grow, the datastore fills up, and VMs stop.

```powershell
Get-Datastore | Where-Object { $_.Type -eq "VMFS" } | ForEach-Object {
    $s = $_.ExtensionData.Summary
    $promised = $s.Capacity - $s.FreeSpace + $s.Uncommitted
    [PSCustomObject]@{
        Datastore   = $_.Name
        CapacityGB  = [math]::Round($s.Capacity / 1GB)
        PromisedGB  = [math]::Round($promised / 1GB)
        PromisedPct = [math]::Round($promised / $s.Capacity * 100)
    }
} | Sort-Object PromisedPct -Descending
```

Above 100% isn't wrong, but then **watch the free space closely**.

## 4. vSAN

Open **Cluster → Monitor → vSAN → Capacity**. Don't use one fixed percentage. vSAN works out its limits from your cluster ([KB 326889](https://knowledge.broadcom.com/external/article/326889)):

| Colour | Host rebuild reserve off | Host rebuild reserve on |
|---|---|---|
| Yellow | 70% full, or the host rebuild threshold | 70% full, or 80% of the host rebuild threshold |
| Red | 90% full, or the operations threshold | 90% full, or the host rebuild threshold |

The **lower** of the two values counts. Small clusters need more free space: rebuilding one host takes about 25% of a 4-host cluster, but 8% of a 12-host cluster.

Step by step: [vSAN Capacity Review Runbook](../runbooks/vsan-capacity-check.md).

## 5. Snapshots

```powershell
Get-VM | Get-Snapshot | Where-Object { $_.Created -lt (Get-Date).AddDays(-3) } |
    Select-Object VM, Name, Created, @{N="SizeGB"; E={[math]::Round($_.SizeGB, 1)}}
```

## 6. Backup Storage

Check free space in your backup product too. When it's full, backups stop.

- [Veeam](../../../../backup/products/veeam/index.md)
- [NetBackup](../../../../backup/products/netbackup/index.md)
- [Commvault](../../../../backup/products/commvault/index.md)

## 7. When Is It Full?

```text
Example, with invented numbers
Free now              6.0 TB
Growth per month      1.5 TB
Time left             6.0 / 1.5 = 4 months
Delivery takes        3 months   -> order within 1 month
```

## Verify

- [ ] The numbers and the date are saved for next month
- [ ] Every cluster can lose one host
- [ ] The time left is longer than the delivery time, or an order is raised

## See also

- [Daily Health Check](daily-health-check.md)
- [Snapshot Cleanup](../runbooks/snapshot-cleanup.md)
- [VM Lifecycle](../runbooks/vm-lifecycle.md)
