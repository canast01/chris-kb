---
tags:
  - nutanix
  - operations
  - health-check
description: "A short Nutanix health routine: what to run every day, week and month, what a good result looks like, and when to act on capacity."
---
# Nutanix — Health Checks

<div class="kb-summary">
A routine you can run in a few minutes, what a good result looks like, and what to do when something isn't right.

*Applies to: AOS 7.x*
</div>

---

## Before you begin

Sign in to any CVM as `nutanix` over SSH. Everything in the routine only reads, so you can run it at any time. The full NCC check adds some load, so run it outside your busiest hours.

---

## Run This Routine

```bash
# 1. Services. Look for anything that isn't UP
cluster status | grep -v UP

# 2. Can the cluster lose a node, and a disk? Look for a 0
ncli cluster get-domain-fault-tolerance-status type=node
ncli cluster get-domain-fault-tolerance-status type=disk

# 3. Open alerts
ncli alerts list

# 4. Storage space
ncli storagepool list

# 5. Hosts: all listed, and none left in maintenance mode
acli host.list

# 6. Replication, if you use protection domains
ncli protection-domain list-replication-status

# 7. Full check, once a week and before every change
ncc health_checks run_all
```

```d2
direction: down

s: "Run the routine"
u: "A service is down?" {shape: diamond}
f: "Fault tolerance 0?" {shape: diamond}
c: "Space above the\nresilient capacity?" {shape: diamond}
ok: "Healthy"
i: "Common issues page"
w: "Don't start maintenance.\nWait for the rebuild\nor open a case"
p: "Free or add space now"

s -> u
u -> i: "yes"
u -> f: "no"
f -> w: "yes"
f -> c: "no"
c -> p: "yes"
c -> ok: "no"
```

---

## What a good result looks like

| Check | Good | Not good |
|---|---|---|
| `cluster status` | Every service **UP** on every CVM | A service is **DOWN**, or a CVM doesn't answer |
| Fault tolerance | **1** or more for every component, or 2 with redundancy factor 3 | **0**: one more failure can stop VMs or lose data |
| Data Resiliency in Prism | **OK** | Warning or critical |
| Alerts | No open critical alerts | A critical alert that nobody works on |
| NCC | **PASS** | **FAIL** needs action. **WARN** needs a look. **ERR** means the check couldn't run |

Fault tolerance has several lines: extent groups, metadata, free space and more. **Read the line that shows 0.** It tells you why. For example, `FREE_SPACE` means the cluster is too full to rebuild after a node failure.

Right after a node returns, a 0 is normal until the rebuild is done.

---

## Storage space

The number to watch is the **resilient capacity** in Prism, not the total. Above it, the cluster can't rebuild all data after it loses a node.

| Used | Do this |
|---|---|
| Below 75% of resilient capacity | Follow the growth each month |
| 75% to 90% | Order nodes or disks, and clean up |
| Above resilient capacity | Free space now. No maintenance until it's fixed |
| **95% of the storage pool** | **The cluster becomes read-only and VMs stop** |

The first two limits are a suggestion. Set them to match how long it takes you to get new hardware.

**Free space:** delete old snapshots, clones and VMs you don't need. Space comes back after background cleaning, not at once.

---

## Every day

- Look at the Prism home page: Data Resiliency, critical alerts, failed tasks.
- Check last night's backups and replication.

## Every week

- Run `ncc health_checks run_all` and work on each FAIL. NCC prints a KB number with each problem.
- Check for disks or fans with errors under **Hardware**.
- Check that alert mail arrives: `ncli cluster send-test-email recipient=<you@example.com> subject="Weekly test"`

## Every month

- Compare storage, CPU and memory with last month. Could the cluster run everything with one host less?
- Look for new AOS, AHV, NCC and firmware versions in LCM, and check [support dates](../../release-notes/).
- Restore a VM from backup as a test.
- Look for certificates that end within 60 days.
- Check that the support contract is valid and Pulse is on.

---

## Verify

Keep the result of each weekly check, so you can compare later:

```bash
cp /home/nutanix/data/logs/ncc-output-latest.log ~/ncc-$(date +%F).log
```

Then copy it off the CVM and delete it there. The CVM's disk is small, and a full `/home` causes problems.

---

## Sources

- [NCC guide](https://portal.nutanix.com/page/documents/details?targetId=NCC-Guide-NCC:ncc-ncc-logbay-cli-r.html)
- [Resilient capacity](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA07V000000Tp1FSAS)
- [Fault tolerance shows 0, KB-2584](https://portal.nutanix.com/kb/2584)

## See also

- [Nutanix — Common Issues](../../troubleshooting/common-issues/)
- [Nutanix — Scripts](../scripts/)
