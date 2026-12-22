---
tags:
  - nutanix
  - troubleshooting
  - logs
description: "Find the cause of a Nutanix problem: which checks to run, which log to read on the CVM or AHV host, and how to collect logs for Nutanix Support."
---
# Nutanix — Diagnostics

<div class="kb-summary">
Work from the outside in: scope, health, alerts, then logs. Most problems are found before you open a log.

*Applies to: AOS 7.x · AHV 10.x and 11.x*
</div>

---

## Before you begin

- Everything on this page only reads or collects.
- Write down **when** the problem started, with the time zone. Nutanix service logs use **UTC**.
- Logs are overwritten after a while. Collect them early.

```d2
direction: right

s: "1. Scope\none VM, host or all?"
h: "2. Health\nservices, NCC"
a: "3. Alerts and tasks\nwhat changed?"
l: "4. Logs\naround that time"
c: "5. Collect\nand open a case"

s -> h -> a -> l -> c
```

---

## Step 1: find the scope

| Who has the problem? | Look at |
|---|---|
| One VM | The VM: CPU, memory, disk, its operating system |
| All VMs on one host | That host, its CVM and its switch ports |
| All VMs in one VLAN | Network and firewall |
| All VMs | Storage, a rebuild, a full cluster, the core network |

Ask what changed: an upgrade, a new VM, a backup job, a network change.

---

## Step 2: check the health

```bash
cluster status | grep -v UP
ncli cluster get-domain-fault-tolerance-status type=node
ncc health_checks run_all
```

The NCC result is also in `/home/nutanix/data/logs/ncc-output-latest.log`.

---

## Step 3: look at alerts, events and tasks

```bash
ncli alerts list max-alerts=50
ncli events list max-events=50
ncli task list
```

In Prism, compare the time of the first alert with the start of the problem. The **first** alert is often the cause, and the later ones are results.

---

## Step 4: test the network between the nodes

```bash
# Time must be the same everywhere
allssh "date"

# Results of the regular pings between CVMs, hosts and gateway
tail -50 /home/nutanix/data/logs/sysstats/ping_all.INFO

# Errors on the host's network cards
hostssh "ip -s link"
```

Look for `unreachable` or high times. Packet loss between nodes makes storage slow for everyone.

---

## Step 5: read the right log

On the CVM, logs are in `/home/nutanix/data/logs`. Most services have files that end in `.INFO`, `.WARNING`, `.ERROR` and `.FATAL`. A new **FATAL** file means the service stopped.

```bash
# Which services stopped, on all CVMs? Newest first
allssh "ls -lt /home/nutanix/data/logs/*.FATAL* 2>/dev/null | head -5"
```

A FATAL file only shows the last reason. Read the `.INFO` file of the same service from just before that time.

| Problem | Log on the CVM |
|---|---|
| Storage, latency | `stargate.INFO` |
| Metadata | `cassandra_monitor.INFO`, `dynamic_ring_changer.out` |
| Rebuild, cleaning, space | `curator.INFO` |
| Replication, snapshots | `cerebro.INFO` |
| VM power, moves, high availability | `acropolis.out`, on the CVM that is the Acropolis leader |
| Services don't start | `genesis.out` |
| Upgrades | `lcm_ops.out`, `genesis.out` |
| Prism | `prism_gateway.log` |
| Alerts and mail | `alert_manager.INFO` |
| The CVM's own disk | `disk_usage.log` |

| Problem | Log on the AHV host |
|---|---|
| One VM: start, stop, move | `/var/log/libvirt/qemu/<vm-uuid>.log` |
| VM management in general | `/var/log/libvirt/libvirtd.log` |
| Virtual switch | `/var/log/openvswitch/ovs-vswitchd.log`, `/var/log/acropolis_ovs.log` |
| Storage path when a CVM is down | `/var/log/iscsi_redirector` |
| The CVM doesn't start | `/var/log/NTNX.serial.out.0` |

From AHV 11.2, SSH from outside to a host is limited by default. Connect to the CVM first, or use the host's console.

---

## Slow VMs

1. In Prism, open the VM and look at its **I/O latency**, IOPS and bandwidth.
2. Compare it with the latency of the whole cluster.
3. Compare the time with backups, scans and rebuilds.

| You see | Likely cause |
|---|---|
| High latency on all VMs | Failed disk or node, rebuild, full cluster, network errors |
| High latency on one VM | One busy disk inside the VM. Spread the load over several virtual disks |
| Low latency, but the VM is slow | CPU, memory or the application |
| High **CPU ready time** | Too many virtual CPUs for the host, or VMs that are too large |
| Slower after a move | Data is still being brought closer. It improves by itself |

---

## Step 6: collect logs

Choose the time around the problem. The default is the last four hours.

```bash
# The last 2.5 hours
logbay collect --duration=-2h30m

# A fixed start time, in the cluster's time zone, and 1 hour from there
logbay collect --from=2026/12/22-14:00:00 --duration=+1h

# Only certain parts
logbay collect -t cvm_logs,ahv_logs,alerts

# One file for the whole cluster, with addresses and names hidden
logbay collect --aggregate=1 --anonymize=1
```

You'll find the files in `/home/nutanix/data/logbay/bundles`. In Prism, use **Health → Actions → Collect Logs**.

Copy the bundle off the CVM and delete it there. Bundles are large, and can fill the CVM's disk.

After a failed upgrade, LCM collects its logs by itself in `/home/nutanix/data/log_collector`.

---

## Verify resolution

Look at the same graph, log or alert that showed the problem. Watch it for at least as long as the problem took to appear before.

---

## Sources

- [Logs for AHV problems](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA00e000000CuaDCAS)
- [Logbay](https://portal.nutanix.com/page/documents/details?targetId=NCC-Guide-NCC:ncc-ncc-logbay-cli-r.html)
- [Stargate logs](https://portal.nutanix.com/page/documents/details?targetId=Advanced-Admin-AOS:tro-stargate-log-entries-c.html)

## See also

- [Nutanix — Common Issues](../common-issues/)
- [Nutanix — Internals](../../internals/)
