---
title: vSphere Monitoring
tags:
  - internals
  - vmware
description: "vSphere performance limits, log locations, support bundles, vCLS retreat mode, ESXTOP and PowerCLI statistics, with sources."
---

# vSphere Monitoring — Performance, Logs, and Support Bundles

<div class="kb-summary">
Reference for vSphere observability. Covers performance chart metrics (CPU Ready, memory balloon, disk latency), log file locations on ESXi and vCenter, support bundles, vSphere Cluster Services retreat mode, what replaced VMware Skyline, and tools including ESXTOP, RESXTOP, and PowerCLI Get-Stat.

*Applies to: vSphere 7.x / 8.x*
</div>

---

**When a VM is slow, check these in order.** The limits are explained further down.

```d2
direction: down

slow: "A VM is slow" {shape: oval}
cpu: "1. CPU (esxtop, press c)\n%RDY 10 or more for each vCPU" {shape: rectangle}
mem: "2. Memory (press m)\nSWR/s or MCTLSZ 1 or more" {shape: rectangle}
disk: "3. Storage (press u)\nDAVG 25 ms or KAVG 3 ms or more" {shape: rectangle}
net: "4. Network (press n)\n%DRPTX or %DRPRX above 0" {shape: rectangle}
guest: "5. Look inside the guest" {shape: rectangle}

slow -> cpu: start here
cpu -> mem: CPU is fine
mem -> disk: memory is fine
disk -> net: storage is fine
net -> guest: network is fine
```

## Performance Charts

vCenter performance charts provide metric data for hosts, VMs, clusters, datastores, and networks. Data is available at different time resolutions:

| Chart Type | Interval | Retention | Use Case |
|---|---|---|---|
| **Real-time** | 20 seconds | 1 hour | Active troubleshooting — spot current spikes |
| **Past day** | 5 minutes | 1 day | Review today's trend |
| **Past week** | 30 minutes | 1 week | Identify patterns over days |
| **Past month** | 2 hours | 1 month | Capacity trend analysis |
| **Past year** | 1 day | 1 year | Long-term capacity planning |

These are the default settings. The day, week, month and year charts keep averages, so short spikes disappear from them.

**Metric groups available:** CPU, Memory, Disk, Network, Storage I/O (SIOC), Cluster services.

Each ESXi host collects its own real-time data. vCenter saves the averages in its database.

---

## CPU Metrics

| Metric | What it measures | When to look closer |
|---|---|---|
| **CPU Usage (%)** | How much CPU is being used | High for long periods, compared with what's normal for that VM or host |
| **CPU Ready** | Time a virtual CPU was ready to run but had to wait for a physical CPU | 5–10% per virtual CPU: take care. **10% or more: act** |
| **CPU Co-Stop** | Time a VM with **several virtual CPUs** was held back so its CPUs stay in step | 3% or more |
| **CPU Swap-Wait** | Time spent waiting for swapped memory to be read from disk | 5% or more. The host is short of memory |
| **Max Limited (%MLMTD)** | Time a virtual CPU was held back by a **CPU limit** | 1% or more. Remove the limit if you can |

The ESXTOP figures are from [Broadcom KB 308290](https://knowledge.broadcom.com/external/article/308290/esxtop-overview-for-performance-troubles.html). They're starting points, not hard limits.

### Understanding CPU Ready

vCenter charts show CPU Ready in **milliseconds**, added up over the chart's interval. ESXTOP shows a **percentage**. Always convert before you compare them:

**CPU Ready % = milliseconds ÷ (interval in seconds × 1,000) × 100**

| Chart | Interval | 5% ready is | 10% ready is |
|---|---|---|---|
| Real-time | 20 seconds | 1,000 ms | 2,000 ms |
| Past day | 5 minutes | 15,000 ms | 30,000 ms |
| Past week | 30 minutes | 90,000 ms | 180,000 ms |
| Past month | 2 hours | 360,000 ms | 720,000 ms |

Source: [Broadcom KB 306576](https://knowledge.broadcom.com/external/article/306576/converting-between-cpu-summation-and-cpu.html).

!!! warning "Check whether you're reading one CPU or all of them"
    The figure for a whole VM adds up all its virtual CPUs. 2,000 ms on the real-time chart is 10% for a VM with 1 virtual CPU, but only 2.5% per CPU for a VM with 4. Divide by the number of virtual CPUs before you compare it with the limits above.

```powershell
# CPU Ready % for each virtual CPU over the last hour
Get-Stat -Entity (Get-VM "web-server-01") -Stat cpu.ready.summation -Realtime |
  Where-Object { $_.Instance -ne '' } |
  Select-Object Timestamp, Instance,
    @{N='ReadyPct';E={[math]::Round($_.Value / ($_.IntervalSecs * 1000) * 100, 2)}}
```

To see it live, run `esxtop` on the host, press **c**, and read **%RDY**. Press **e** and enter the VM's group ID (GID) to see each virtual CPU.

**What causes it:** too many virtual CPUs on the host, VMs with more virtual CPUs than they need, or a CPU limit. Check **%MLMTD** first. If it's above zero, a limit is part of the cause.

**What to do:** remove limits that aren't needed, give oversized VMs fewer virtual CPUs, move VMs to a less busy host, or add hosts.

> **VCP-DCV Exam Note:** On the real-time chart, **1,000 ms of CPU Ready is 5%**. **Co-Stop** affects any VM with more than one virtual CPU. It isn't a Fault Tolerance metric. High Co-Stop usually means the VM has too many virtual CPUs, or it has [snapshots that are slowing its storage](https://knowledge.broadcom.com/external/article/304570/high-costop-cstp-values-seen-during-virt.html).

---

## Memory Metrics

| Metric | Description | What It Indicates |
|---|---|---|
| **Active** | An **estimate** of the memory used recently | How busy the memory is right now |
| **Consumed** | Physical memory allocated and backed by RAM (includes shared) | Actual host RAM in use |
| **Balloon** | Memory reclaimed by the balloon driver (vmmemctl) | The host is short of memory, or the VM has reached a memory limit |
| **Swap (In/Out)** | Memory swapped to the .vswp file on disk | Severe memory pressure — expect significant performance degradation |
| **Compressed** | Memory squeezed into a smaller space instead of being swapped | The host is close to swapping |
| **Overhead** | VMkernel overhead per VM | Fixed cost per VM for VMX process and virtualization structures |

### Balloon Driver Operation

When a host runs low on physical memory, the VMkernel inflates the **balloon driver** (vmmemctl) inside the guest OS. The balloon driver allocates guest OS memory pages and holds them — forcing the guest OS to use its own memory management (paging) to reclaim pages. The VMkernel then reclaims those physical pages for other VMs.

Balloon is preferred over swapping because guest-side paging is more intelligent (the guest knows which pages are truly idle) than VMkernel-level swapping.

How ESXi takes memory back, from least to most harmful:

1. **Page sharing** stores identical memory pages once. By default it only works **inside each VM**, not between VMs ([Broadcom KB 323624](https://knowledge.broadcom.com/external/article/323624/additional-transparent-page-sharing-mana.html)).
2. **Ballooning** asks the guest to give memory back. It needs VMware Tools.
3. **Compression** squeezes pages that would otherwise be swapped.
4. **Swapping** writes pages to the VM's `.vswp` file. This slows the VM down the most.

```powershell
# Balloon and swap for each host in a cluster over the last hour (in KB)
Get-Cluster "Production-Cluster" | Get-VMHost |
  Get-Stat -Stat mem.vmmemctl.average, mem.swapused.average -Realtime |
  Group-Object { $_.Entity.Name }, MetricId |
  Select-Object Name, @{N='MaxKB';E={($_.Group | Measure-Object Value -Maximum).Maximum}}
```

In `esxtop`, press **m** and look at these columns:

| Column | Meaning | Look closer at |
|---|---|---|
| **MCTLSZ** | Memory taken back by the balloon driver, in MB | 1 or more |
| **SWCUR** | Memory swapped out now, in MB | 1 or more |
| **SWR/s, SWW/s** | Swap reads and writes happening now | 1 or more |
| **ZIP/s, UNZIP/s** | Memory being compressed or uncompressed | 1 or more |

**SWCUR can stay above zero after the shortage ends**, because pages only come back when the VM needs them. If SWR/s and SWW/s are zero, the shortage may be over.

> **VCP-DCV Exam Note:** Know what each metric means and the order above. **Swap** is the worst sign. **Don't cut a VM's memory based on Active alone.** It's a short-term estimate, and databases and Java programs hold memory that it doesn't count. Check inside the guest first.

---

## Disk and Network Metrics

### Disk Latency Metrics

| Metric | Where the time is spent | Look closer at |
|---|---|---|
| **DAVG** | Outside the host: adapter, storage network and array | 25 ms or more |
| **KAVG** | Inside ESXi, usually waiting in a queue | 3 ms or more |
| **GAVG** | What the VM sees: DAVG + KAVG | 25 ms or more |

These limits are from [Broadcom KB 308290](https://knowledge.broadcom.com/external/article/308290/esxtop-overview-for-performance-troubles.html). [KB 344099](https://knowledge.broadcom.com/external/article/344099/using-esxtop-to-identify-storage-perform.html) is stricter and says none of the three should stay above **10 ms**. For flash storage, use the stricter figure and compare with what's normal for your array.

**What the figures tell you:**

- **High DAVG, low KAVG:** the delay is in the array or the storage network.
- **High KAVG:** I/O is queuing in ESXi. Check queue depth and the path policy.
- **Both normal, but the application is slow:** look inside the guest.

In `esxtop`, press **d** for storage adapters, **u** for storage devices, or **v** for each VM's disks.

```bash
# On the ESXi host: read, write and error counts for one device since the host started
esxcli storage core device stats get --device naa.xxxxxx
```

```text title="What to look for"
Failed commands, reads or writes that keep going up when you run it again.
This command shows counts, not latency. Use esxtop for latency.
```

### Network Metrics

| Metric | Description | Concern |
|---|---|---|
| **Received/Transmitted (KBps)** | Network throughput per VM or vmk adapter | Near NIC saturation |
| **Dropped Rx/Tx (packets)** | Packets dropped due to buffer overflow | Any sustained drop rate |
| **Packets Received/Transmitted** | Packet rate — useful for PPS-sensitive workloads | Context-dependent |

**Dropped receive packets** often mean the VM can't take packets fast enough. **Dropped transmit packets** often mean the network adapter is overloaded.

---

## Log Files

### ESXi Key Logs

The logs are in `/var/run/log`. `/var/log` leads to the same files.

| Log File | Location | Contents |
|---|---|---|
| **vmkernel.log** | `/var/log/vmkernel.log` | Core VMkernel messages — storage, networking, hardware events |
| **vmkwarning.log** | `/var/log/vmkwarning.log` | Warnings and alerts copied from the VMkernel log |
| **vobd.log** | `/var/log/vobd.log` | VMkernel Observation events, such as lost storage paths or network links |
| **hostd.log** | `/var/log/hostd.log` | Host daemon — all host management operations via vCenter or direct API |
| **vpxa.log** | `/var/log/vpxa.log` | vCenter agent on ESXi — communication with vCenter |
| **fdm.log** | `/var/log/fdm.log` | Fault Domain Manager — vSphere HA agent events |
| **shell.log** | `/var/log/shell.log` | ESXi Shell (SSH) command history |
| **auth.log** | `/var/log/auth.log` | Successful and failed ESXi Shell sign-ins |
| **syslog.log** | `/var/log/syslog.log` | Management services starting, scheduled tasks and console use |
| **vmksummary.log** | `/var/log/vmksummary.log` | Host starts and stops, and an hourly heartbeat |
| **esxupdate.log** | `/var/log/esxupdate.log` | Patch and update installs |
| **vmware.log** | The VM's own folder | Events for one VM |

Source: [Broadcom KB 306962](https://knowledge.broadcom.com/external/article/306962/location-of-esxi-log-files.html).

### vCenter Key Logs

| Log File | Location | Contents |
|---|---|---|
| **vpxd.log** | `/var/log/vmware/vpxd/vpxd.log` | Main vCenter service log — all vCenter operations |
| **SSO logs** | `/var/log/vmware/sso/` | Sign-in. Start with `websso.log`, `tokenservice.log` and `vmware-identity-sts.log` |
| **eam.log** | `/var/log/vmware/eam/` | ESX Agent Manager |
| **Content Library logs** | `/var/log/vmware/content-library/` | Content Library service |
| **vpxd-svcs.log** | `/var/log/vmware/vpxd-svcs/` | Permissions, tags and other supporting services |

Sources: [Broadcom KB 312194](https://knowledge.broadcom.com/external/article/312194/location-of-vcenter-server-log-files.html) and [KB 310254](https://knowledge.broadcom.com/external/article/310254/enabling-debug-logging-for-sso-and-authe.html).

> **VCP-DCV Exam Note:** Learn these pairs: **fdm.log** is vSphere HA, **vpxa.log** is the vCenter agent on the host, **hostd.log** is the host's own management service, and **vpxd.log** is vCenter.

```bash
# On the ESXi host: recent vSphere HA messages
tail -50 /var/log/fdm.log

# Recent warnings and alerts
tail -50 /var/log/vmkwarning.log

# Messages about one VM
grep "web-server-01" /var/log/hostd.log | tail -30
```

```text title="What to look for"
The time of the problem. ESXi logs use UTC, so convert from your local time first.
Messages that repeat, or that start just before the problem.
```

**ESXi replaces old log files as new ones are written.** Send logs to a central log server so you still have them after a crash.

---

## Log Bundle Generation

Support bundles contain host names, IP addresses and settings. Only send them through Broadcom's support site, and delete your copies when the case is closed.

### ESXi Support Bundle

**From vCenter:** right-click the vCenter or host and choose **Export System Logs**.

**From the host:**

```bash
# Save the bundle to a datastore with enough free space
vm-support -w /vmfs/volumes/datastore1

# See the options for your ESXi version
vm-support -h
```

```text title="What to look for"
The last lines give the full path of the .tgz file. Copy it off the host, then delete it from the datastore.
```

Source: [Broadcom KB 313542](https://knowledge.broadcom.com/external/article/313542).

### VCSA Support Bundle

Use any one of these ([Broadcom KB 330178](https://knowledge.broadcom.com/external/article/330178/collecting-diagnostic-information-for-vm.html)):

- **vSphere Client:** right-click the vCenter, choose **Export System Logs**, and include the vCenter Server logs.
- **Management page:** sign in to `https://<vcenter>:5480`, then choose **Actions → Create Support Bundle**.
- **Command line:** sign in to vCenter over SSH, type `shell`, then run:

```bash
vc-support -l
```

```text title="What to look for"
The name of the finished bundle. It's saved in /storage/log.
Copy it to your computer, then delete it so the log disk doesn't fill up.
```

---

## vSphere Cluster Services (vCLS) Retreat Mode

**vSphere Cluster Services (vCLS)** are small system VMs that vCenter adds to each cluster. **DRS needs at least one of them running.** vSphere HA uses DRS to choose the best host when it restarts VMs.

| Version | vCLS VMs in a cluster |
|---|---|
| Before 8.0 Update 3 (External vCLS) | Up to 3. Clusters with 1 or 2 hosts have 1 or 2 |
| 8.0 Update 3 and later (Embedded vCLS) | 2, or 1 in a single-host cluster |

vCenter looks after these VMs and creates them again if they're removed. Don't change them by hand.

**vCenter 9.0 deprecates vCLS.** Read [Broadcom KB 316514](https://knowledge.broadcom.com/external/article/316514/disable-vcls-on-a-cluster-via-retreat-mo.html) before you follow 8.x advice on version 9.

### Retreat Mode

**Retreat mode** removes the vCLS VMs from one cluster. Use it for a short time, such as to fix broken vCLS VMs or before you delete a cluster.

!!! warning "DRS stops working while retreat mode is on"
    - VMs aren't balanced between hosts.
    - **VMs don't move off a host by themselves when it enters maintenance mode.**
    - vSphere HA still restarts VMs, but not always on the best host.
    - On a vSAN cluster, the Cluster Service health shows **Degraded**.

**To turn it on (7.0 Update 3o, 8.0 Update 2 and later):**

1. Select the cluster and open **Configure → vSphere Cluster Services → General**.
2. Select **Edit vCLS Mode**.
3. Choose **Retreat Mode** and select **OK**.
4. Wait for the vCLS VMs to disappear.

**To turn it off:** go to the same place and choose **System Managed**. Then check that the vCLS VMs are back and DRS works.

For older versions, follow the steps in KB 316514.

> **VCP-DCV Exam Note:** In vSphere 8, retreat mode means **DRS doesn't work** and **HA restarts VMs without the best placement**. HA itself keeps working.

---

## VMware Skyline Has Ended

**Broadcom turned off VMware Skyline Advisor on October 4, 2024** and deleted the data it had collected ([Broadcom KB 319011](https://knowledge.broadcom.com/external/article/319011/vmware-skyline-frequently-asked-question.html)). If you still have a Skyline Collector, it no longer does anything useful. Follow your change process to remove it, along with its accounts and firewall rules.

**What to use instead:** **Diagnostics for VMware Cloud Foundation**. It checks for known problems, security issues and recommended updates.

| Version | What it covers |
|---|---|
| Aria Operations 8.18 | Only part of the old Skyline checks, mainly findings about missing patches |
| VCF Operations 9.0 and later | The full set of Skyline Advisor checks |

See [Broadcom KB 371661](https://knowledge.broadcom.com/external/article/371661) for the list of checks.

**vSAN Skyline Health** has a similar name but is a different feature. It's the vSAN health check inside vCenter.

---

## Performance Monitoring Tools

### ESXTOP

ESXTOP is the primary real-time performance tool for ESXi hosts. It runs interactively via SSH or in batch mode for data collection.

| ESXTOP view | Key | Important columns |
|---|---|---|
| CPU | c | %USED, %RDY, %CSTP, %MLMTD, %SWPWT |
| Memory | m | MCTLSZ (balloon), SWCUR, SWR/s, SWW/s, N%L |
| Network | n | MbTX/s, MbRX/s, %DRPTX, %DRPRX |
| Storage adapter | d | CMDS/s, DAVG, KAVG, GAVG |
| Storage device | u | CMDS/s, DAVG, KAVG, GAVG |
| VM disks | v | LAT/rd, LAT/wr |
| Power | p | Power states for each physical CPU |

```bash
# Live view. Press V (capital) to show only VMs, h for help, q to quit
esxtop

# Save 30 samples, 10 seconds apart, to a CSV file on a datastore
esxtop -b -a -d 10 -n 30 > /vmfs/volumes/datastore1/esxtop-host01.csv
```

```text title="What to look for"
The second command shows nothing until it finishes, after about 5 minutes.
The file can be large with -a (all counters). Open it in Windows Performance Monitor or Excel.
```

**Replay mode doesn't read CSV files.** `esxtop -R <folder>` replays performance snapshots collected by `vm-support -p`, after you unpack the bundle. See [Using Replay Mode](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-monitoring-and-performance-8-0/performance-monitoring-utilities-resxtop-and-esxtop/using-replay-mode.html).

### RESXTOP

RESXTOP is ESXTOP run from another computer, so you don't need SSH on the host. **It only runs on Linux**, and you [download it from Broadcom](https://developer.broadcom.com/tools/vmware-vsphere-resxtop/latest).

```bash
# Connect straight to a host. It asks for the password
resxtop --server esxi01.example.com --username root

# Connect through vCenter
resxtop --server vcenter.example.com --vihost esxi01.example.com --username administrator@vsphere.local

# Save 30 samples, 5 seconds apart
resxtop --server esxi01.example.com --username root -b -d 5 -n 30 > output.csv
```

```text title="What to look for"
The same screens and keys as esxtop. Replay mode (-R) isn't available.
```

If it asks you to trust a certificate, check that it belongs to your host before you accept it. Source: [Using the resxtop Utility](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-monitoring-and-performance/performance-monitoring-utilities-resxtop-and-esxtop/using-the-resxtop-utility.html).

### PowerCLI Get-Stat

```powershell
# Which real-time counters does this VM have?
Get-StatType -Entity (Get-VM "db-server-01") -Realtime | Sort-Object

# Average and highest CPU use over the last hour
Get-Stat -Entity (Get-VM "db-server-01") -Stat cpu.usage.average -Realtime |
  Where-Object { $_.Instance -eq '' } |
  Measure-Object Value -Average -Maximum

# The last 7 days, in 30-minute averages
Get-Stat -Entity (Get-VM "db-server-01") -Stat cpu.usage.average `
  -Start (Get-Date).AddDays(-7) -IntervalMins 30
```

- Use **`-Realtime`** for 20-second samples. They only go back about an hour.
- Use **`-IntervalMins`** or **`-IntervalSecs`** for older data. There's no `-Interval` option.
- If a counter returns nothing for older data, vCenter may not be saving it. Check with `Get-StatType`.

Source: [Get-Stat reference](https://developer.broadcom.com/powercli/latest/vmware.vimautomation.core/commands/get-stat).

### Key Metrics Summary Table

| Metric | ESXTOP column | Look closer at | First things to check |
|---|---|---|---|
| CPU Ready | %RDY | 10% per virtual CPU (1,000 ms on the real-time chart is 5%) | CPU limits, oversized VMs, a busy host |
| CPU Co-Stop | %CSTP | 3% | Too many virtual CPUs, or snapshots |
| CPU limit | %MLMTD | 1% | Remove the limit |
| Balloon | MCTLSZ | 1 MB | Host memory, and memory limits on the VM |
| Swapping now | SWR/s, SWW/s | 1 | Host memory. Act quickly |
| Device latency | DAVG | 25 ms (10 ms for the stricter limit) | Array and storage network |
| Kernel latency | KAVG | 3 ms | Queue depth and path policy |
| Dropped packets | %DRPTX, %DRPRX | 1% | Network adapter load, guest network driver |
| Local memory | N%L | Below 80% | NUMA placement and VM size |

---

## Related Pages

- [vSphere Networking Concepts](../vsphere-networking/)
- [Cluster Services — DRS, HA, and vSAN](../cluster-services/)
- [vSphere Lifecycle Management](../vsphere-lifecycle/)
- [ESXi Troubleshooting](../../products/esxi/)
- [Aria Operations](../../products/aria-operations/)
