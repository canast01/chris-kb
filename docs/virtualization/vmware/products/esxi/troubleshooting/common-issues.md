---
tags:
  - esxi
  - troubleshooting
  - vmware
  - vsphere-8
search:
  boost: 1.5
description: "Common ESXi problems: lost storage, slow processor, too little memory, a purple screen, wrong time and stuck snapshots, with the first check and fix."
---
# ESXi — Common Issues

<div class="kb-summary">
Find your problem in the table, run one check, and do the first fix. Every part links to the full steps.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. One host,\nor all hosts?"
o: "One: look at its\ncables, cards, paths"
m: "All: look at storage,\nnetwork or vCenter"
c: "2. What changed\nlast?"
f: "3. Change one thing,\nthen look again"
a -> o
a -> m
o -> c
m -> c
c -> f
```

| You see | Go to |
|---|---|
| The host is *not responding* or *disconnected* | [Host](#the-host-is-not-responding) |
| A datastore is gone or grey | [Storage](#the-storage-is-gone-apd-and-pdl) |
| Machines are slow, the processor is busy | [CPU](#high-cpu-ready-time) |
| Machines are slow, the memory is full | [Memory](#too-little-memory) |
| A purple screen | [Purple Screen](#purple-screen-psod) |
| *Consolidation is needed* | [Snapshots](#a-snapshot-doesnt-go-away) |
| Wrong time, or sign-in fails | [Time](#the-time-is-wrong) |
| vCenter doesn't trust the host | [Certificate](#vcenter-doesnt-trust-the-host) |

## Before you begin

- **SSH** to the host as `root`, and the vSphere Client
- Write down the exact message, the time, and what changed last
- **Don't restart the host first.** It stops all its machines, and can delete traces of the cause

## The Host Is Not Responding

Its machines usually go on running. Look at them first: do they answer?

```bash
# On the host
/etc/init.d/hostd status
/etc/init.d/vpxa status
df -h
```

**First fix:** right-click the host → **Connection → Connect**. Then check the network between vCenter and the host: TCP 443, and TCP and UDP 902.

**Never use** `services.sh restart` with vSAN, NSX, LACP or shared graphics cards ([KB 320280](https://knowledge.broadcom.com/external/article/320280)).

Full steps: [Host Disconnected](../../../topics/scenarios/esxi-host-disconnected.md)

## The Storage Is Gone (APD and PDL)

```bash
esxcli storage core path list | grep "State: dead"
grep -iE "APD|PDL|permanently inaccessible" /var/log/vmkernel.log | tail -20
```

| | APD: all paths down | PDL: device lost for good |
|---|---|---|
| **Why** | A cable, switch or port failed | The storage says: this volume doesn't exist any more |
| **The host** | Tries again. After 140 seconds it gives up, but machines go on trying | Stops at once |
| **First fix** | Repair the path | Ask the storage team. Was the volume removed by mistake? |

**After a long APD,** a host can stay stuck, even when the storage is back. Then it needs a restart ([KB 318850](https://knowledge.broadcom.com/external/article/318850)). Plan this: moving machines away often doesn't work in this state.

Full steps: [Datastore Inaccessible](../../../topics/scenarios/storage-apd-datastore-inaccessible.md)

## High CPU Ready Time

*Ready* means: the machine wants to work, but waits for a free processor.

Start `esxtop`, and press `c`. Divide the value of a machine by its number of CPUs:

| Column | Good | Look closer | Bad |
|---|---|---|---|
| `%RDY` per CPU | Under 5% | 5–10% | Over 10% |
| `%CSTP` per CPU | Under 3% | Over 3% for a long time | |
| `%MLMTD` | 0 | Over 0: somebody set a CPU limit | |

**First fix,** in this order:

1. `%MLMTD` over 0? Remove the limit of this machine.
2. `%CSTP` high? Give the machine **fewer** CPUs.
3. Many machines wait? Move some to another host, or switch on DRS.

**In the charts of vCenter,** Ready is in milliseconds. In the *Real-time* chart, divide by 200 to get percent, then by the number of CPUs. So 1,000 is 5% for a machine with one CPU ([KB 306576](https://knowledge.broadcom.com/external/article/306576)).

Full steps: [CPU and Memory Contention](../../../topics/scenarios/vm-cpu-memory-contention.md)

## Too Little Memory

Start `esxtop`, and press `m`:

| Column | Meaning | |
|---|---|---|
| `MCTLSZ` | Memory that guests gave back (ballooning) | A little is fine |
| `SWCUR` | Memory on disk now | May be left over from before |
| `SWR/s`, `SWW/s` | Reading and writing it **now** | Over 0: machines are slow |

**First fix:** move machines to another host. Then look for machines with far too much memory.

Full steps: [CPU and Memory Contention](../../../topics/scenarios/vm-cpu-memory-contention.md)

## Purple Screen (PSOD)

The host has stopped. With HA, its machines start on other hosts.

1. **Take a picture** of the whole screen, in iDRAC or iLO.
2. **Wait** until it says *Disk Dump Successful*. It can take up to an hour ([KB 337182](https://knowledge.broadcom.com/external/article/337182)).
3. Restart the host, and keep it in maintenance mode.
4. Collect the logs with `vm-support`, and open a [case](escalation.md).

Full steps: [Purple Screen](../../../topics/scenarios/psod-esxi-kernel-panic.md)

## A Snapshot Doesn't Go Away

*Virtual machine disks consolidation is needed* usually means: the backup program still holds the disk, or the datastore is full.

1. Is a backup running? Wait until it ends.
2. Is there free space on the datastore?
3. Right-click the machine → **Snapshots → Consolidate**.
4. *Failed to lock the file?* Look at the backup proxy. Is a disk of this machine still attached there? Remove it, but **never** choose *Delete files from datastore* ([KB 321295](https://knowledge.broadcom.com/external/article/321295)).

!!! danger "Never delete -delta or -00000x.vmdk files by hand"
    They hold the newest data of the machine. Without them, it's lost.

Full steps: [Snapshot Consolidation](../../../topics/scenarios/vm-snapshot-consolidation-required.md)

## The Time Is Wrong

```bash
date
esxcli system ntp get
ntpq -pn
```

- `reach` is **377**, and one line starts with `*`: all is well
- `reach` is **0**: no answer. Look for a firewall on UDP 123, or a wrong address
- After a restart, wait 15 minutes before you judge

**First fix:**

```bash
esxcli system ntp set --server=ntp1.example.com --server=ntp2.example.com
esxcli system ntp set --enabled=true
esxcli system ntp test
```

Full steps: [Wrong Time and Sign-In](../../../topics/scenarios/ntp-drift-sso-certificate.md). Source: [KB 312204](https://knowledge.broadcom.com/external/article/312204).

## vCenter Doesn't Trust the Host

This happens after you installed the host again, or changed its certificate.

1. Do you know why the certificate changed? If not, **stop**, and ask. Another machine could be using this address.
2. Right-click the host → **Connection → Connect**.
3. Compare the thumbprint with the one on the host, then accept it:

```bash
openssl x509 -in /etc/vmware/ssl/rui.crt -noout -fingerprint -sha256
```

**Don't remove the host from vCenter** as a quick fix. You lose its place in the inventory, its permissions and its history.

## Verify resolution

- [ ] The host is *Connected*, without a warning
- [ ] `esxcli storage core path list | grep -c "State: dead"` shows 0
- [ ] `ntpq -pn` shows a line with `*`
- [ ] The machines answer, tested by a person who uses them
- [ ] The host isn't in maintenance mode any more

## See also

- [ESXi — Diagnostics](diagnostics.md)
- [ESXi — Escalation](escalation.md)
- [Known Issues](known-issues.md)
- [HA Deep Dive](../../../internals/ha-deep-dive/index.md)
