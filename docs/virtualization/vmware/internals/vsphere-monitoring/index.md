---
tags:
  - internals
  - vmware
search:
  boost: 1.5
description: "vSphere performance limits, log locations, support bundles, vCLS retreat mode, esxtop and PowerCLI statistics, with sources."
---
# vSphere Monitoring

<div class="kb-summary">
What to look at when a machine is slow, which numbers are bad, and where the logs are.

*Applies to: vSphere 7.x / 8.x*
</div>

**A machine is slow?** Sign in to the host, start `esxtop`, and check in this order:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
cpu: "1. CPU (key c)\n%RDY 10 or more\nper virtual CPU"
mem: "2. Memory (key m)\nSWR/s or MCTLSZ\n1 or more"
disk: "3. Storage (key u)\nDAVG 25 ms or\nKAVG 3 ms or more"
net: "4. Network (key n)\n%DRPTX or %DRPRX\nabove 0"
guest: "5. Look inside\nthe guest"
cpu -> mem: "fine"
mem -> disk: "fine"
disk -> net: "fine"
net -> guest: "fine"
```

## Which Numbers Are Bad?

| Problem | In esxtop | Look closer at | First steps |
|---|---|---|---|
| Waits for a CPU | `%RDY` | 10% per virtual CPU | Remove CPU limits. Fewer virtual CPUs. Quieter host |
| Several CPUs wait for each other | `%CSTP` | 3% | Fewer virtual CPUs. Remove old snapshots |
| Held back by a limit | `%MLMTD` | 1% | Remove the limit |
| Waits for swapped memory | `%SWPWT` | 5% | More free memory on the host |
| Host takes memory back | `MCTLSZ` | 1 MB | Free memory on the host. Remove memory limits |
| Swapping now | `SWR/s`, `SWW/s` | 1 | **Act quickly.** This is the worst sign |
| Array or SAN is slow | `DAVG` | 25 ms | Array and storage network |
| Host is the brake | `KAVG` | 3 ms | Queue depth, path policy |
| Lost packets | `%DRPTX`, `%DRPRX` | Above 0 | Network card load. Driver in the guest |
| Memory is far from the CPU | `N%L` | Below 80% | Size of the machine (NUMA) |

They are starting points, not hard limits. Source: [KB 308290](https://knowledge.broadcom.com/external/article/308290).

- **DAVG** is the time outside the host, **KAVG** the time inside ESXi. **GAVG** is both together: what the machine feels
- `SWCUR` can stay above 0 after the problem is over. Look at `SWR/s`
- **Don't cut memory because *Active* is low.** That's only a guess for the last minutes. Databases need more

## CPU Ready in vCenter

The charts show **milliseconds**, and not percent. Convert them:

**Percent = milliseconds ÷ (seconds of the interval × 1,000) × 100**

| Chart | Interval | 5% is | 10% is |
|---|---|---|---|
| Real-time | 20 seconds | 1,000 ms | 2,000 ms |
| Day | 5 minutes | 15,000 ms | 30,000 ms |
| Week | 30 minutes | 90,000 ms | 180,000 ms |
| Month | 2 hours | 360,000 ms | 720,000 ms |

**Divide by the number of virtual CPUs,** if the value is for the whole machine. 2,000 ms is 10% with one CPU, but only 2.5% for each of four. Source: [KB 306576](https://knowledge.broadcom.com/external/article/306576).

??? info "PowerCLI: CPU Ready for each virtual CPU"

    ```powershell
    Get-Stat -Entity (Get-VM "web-server-01") -Stat cpu.ready.summation -Realtime |
      Where-Object { $_.Instance -ne '' } |
      Select-Object Timestamp, Instance,
        @{N='ReadyPct';E={[math]::Round($_.Value / ($_.IntervalSecs * 1000) * 100, 2)}}
    ```

## How Long Are Charts Kept?

| Chart | One value every | Kept for |
|---|---|---|
| Real-time | 20 seconds | 1 hour |
| Day | 5 minutes | 1 day |
| Week | 30 minutes | 1 week |
| Month | 2 hours | 1 month |
| Year | 1 day | 1 year |

Everything after the first hour is an **average**, so short peaks disappear. These are the default settings.

## How ESXi Takes Memory Back

From harmless to bad:

1. **Page sharing:** the same page is stored once. By default, only inside one machine ([KB 323624](https://knowledge.broadcom.com/external/article/323624))
2. **Balloon:** VMware Tools asks the guest to give memory back. The guest knows best what it can spare
3. **Compression:** pages are squeezed
4. **Swapping:** pages go to a file on the datastore. Very slow

??? info "PowerCLI: balloon and swap for each host"

    ```powershell
    # Highest values of the last hour, in KB
    Get-Cluster "Production-Cluster" | Get-VMHost |
      Get-Stat -Stat mem.vmmemctl.average, mem.swapused.average -Realtime |
      Group-Object { $_.Entity.Name }, MetricId |
      Select-Object Name, @{N='MaxKB';E={($_.Group | Measure-Object Value -Maximum).Maximum}}
    ```

## Which Log?

| You look for | On the host, in `/var/log/` |
|---|---|
| Storage, network, hardware | `vmkernel.log`, and warnings only in `vmkwarning.log` |
| Lost paths and links | `vobd.log` |
| Management of the host | `hostd.log` |
| Connection to vCenter | `vpxa.log` |
| vSphere HA | `fdm.log` |
| Who signed in, and what they typed | `auth.log`, `shell.log` |
| Updates | `esxupdate.log` |
| Starts and stops | `vmksummary.log` |
| Services and scheduled tasks | `syslog.log` |
| One machine | `vmware.log` in its own folder |

| You look for | On vCenter, in `/var/log/vmware/` |
|---|---|
| vCenter itself | `vpxd/vpxd.log` |
| Sign-in | `sso/` |
| Rights and tags | `vpxd-svcs/` |
| Agents on hosts | `eam/` |
| Content Library | `content-library/` |

```bash
tail -50 /var/log/vmkwarning.log
grep "web-server-01" /var/log/hostd.log | tail -30
```

**The times are in UTC.** And hosts overwrite old logs, so send them to a log server. Sources: [KB 306962](https://knowledge.broadcom.com/external/article/306962), [KB 312194](https://knowledge.broadcom.com/external/article/312194).

## Logs for Support

| From | How |
|---|---|
| vSphere Client | Right-click the host or vCenter → **Export System Logs** |
| Host | `vm-support -w /vmfs/volumes/datastore1` |
| vCenter, browser | `https://<vcenter>:5480` → **Actions → Create Support Bundle** |
| vCenter, shell | `vc-support -l`. The file is in `/storage/log` |

Bundles contain names, addresses and settings. Upload them only in the case, and delete your copies afterwards. More: [Getting help for ESXi](../../products/esxi/troubleshooting/escalation.md).

## Tools

**esxtop.** Keys: `c` CPU, `m` memory, `n` network, `d` adapters, `u` devices, `v` disks of machines, `p` power. `V` shows only machines, `q` quits.

```bash
# 30 values, 10 seconds apart. It prints nothing until it is done, after 5 minutes
esxtop -b -a -d 10 -n 30 > /vmfs/volumes/datastore1/esxtop-host01.csv
```

Open the file in Windows Performance Monitor.

??? info "resxtop: the same from a Linux computer, without SSH on the host"

    [Download it from Broadcom](https://developer.broadcom.com/tools/vmware-vsphere-resxtop/latest). It asks for the password.

    ```bash
    resxtop --server esxi01.example.com --username root
    resxtop --server vcenter.example.com --vihost esxi01.example.com --username administrator@vsphere.local
    ```

    Check that a new certificate really belongs to your host before you accept it.

??? info "PowerCLI: statistics for the last hour or week"

    ```powershell
    # Which values exist?
    Get-StatType -Entity (Get-VM "db-server-01") -Realtime | Sort-Object
    # The last hour
    Get-Stat -Entity (Get-VM "db-server-01") -Stat cpu.usage.average -Realtime |
      Where-Object { $_.Instance -eq '' } | Measure-Object Value -Average -Maximum
    # The last 7 days
    Get-Stat -Entity (Get-VM "db-server-01") -Stat cpu.usage.average `
      -Start (Get-Date).AddDays(-7) -IntervalMins 30
    ```

## The Small vCLS Machines

vCenter adds one to three small machines to each cluster. **DRS needs them.** Leave them alone.

**Retreat mode** removes them for a short time, for example to repair them: cluster → **Configure → vSphere Cluster Services → General → Edit vCLS Mode → Retreat Mode**.

!!! warning "DRS stops while it's on"
    Machines **don't move away** when a host enters maintenance mode. HA still restarts machines, but not always on the best host. Go back to **System Managed** as soon as you can.

vCenter 9.0 deprecates vCLS. For other versions, see [KB 316514](https://knowledge.broadcom.com/external/article/316514).

## Skyline Has Ended

Broadcom turned off **Skyline Advisor** on 4 October 2024 ([KB 319011](https://knowledge.broadcom.com/external/article/319011)). Use **Diagnostics** in VCF Operations 9 instead. Aria Operations 8.18 has only a part of the checks ([KB 371661](https://knowledge.broadcom.com/external/article/371661)).

**vSAN Skyline Health** is something else. It still works.

## For the Exam

| Question | Answer |
|---|---|
| 1,000 ms CPU Ready, real-time chart | 5% |
| Which machines can have Co-Stop? | All with more than one virtual CPU |
| Worst memory sign | Swapping |
| Log for HA, vCenter agent, host, vCenter | `fdm`, `vpxa`, `hostd`, `vpxd` |
| Retreat mode | DRS stops. HA works, without the best placement |

## See also

- [Cluster Services](../cluster-services/index.md)
- [vSphere Resource Management](../vsphere-resource-management/index.md)
- [ESXi — Diagnostics](../../products/esxi/troubleshooting/diagnostics.md)
