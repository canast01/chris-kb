---
tags:
  - troubleshooting
  - vmware
  - vsan
  - vsphere-8
search:
  boost: 1.5
description: "Find a vSAN problem step by step: health, objects, network, disks and speed, with the command and what a good answer looks like."
---
# vSAN — Diagnostics

<div class="kb-summary">
Five checks, in this order: health, objects, network, disks, speed. Each shows what a good answer looks like.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
h: "1. Skyline Health:\nwhat is red?"
o: "2. Objects:\nis data in danger?"
n: "3. Network:\ndo all hosts\nsee each other?"
k: "4. Disks:\nis one broken?"
s: "5. Speed"
h -> o -> n -> k -> s
```

## Before you begin

- **Access:** *Administrator* in vCenter, and root on the hosts over SSH
- **These commands only read.** They change nothing
- **Objects are *Inaccessible*?** Don't restart hosts and don't pull disks. Read [Escalation](escalation.md) first

## 1. Skyline Health

Cluster → **Monitor → vSAN → Skyline Health → Retest**. Open the red lines first. Each one has a button that explains it.

Without vCenter, on any host:

```bash
esxcli vsan health cluster list
```

**Good:** every line is `green`.

## 2. Is Data in Danger?

```bash
esxcli vsan debug object health summary get
```

**Good:** only the line `healthy` has a number above 0.

| State | Meaning | Do this |
|---|---|---|
| **inaccessible** | Too many copies are missing. The machine can't read its disk | Bring back the missing hosts, disks or network. Then [support](escalation.md) |
| **reduced-availability-with-no-rebuild** | One copy is missing, and vSAN **can't** repair it | Look for free space and enough hosts ([KB 385514](https://knowledge.broadcom.com/external/article/385514)) |
| **…no-rebuild-delay-timer** | One copy is missing. vSAN waits 60 minutes, in case the host comes back | Bring the host back. Or start the repair now in Skyline Health |
| **reduced-availability-with-active-rebuild** | vSAN is repairing | [Watch the resync](../operations/procedures.md#watch-a-resync) |

Source: [KB 326929](https://knowledge.broadcom.com/external/article/326929).

**Which machine is it?** Take the UUID from Monitor → vSAN → *Virtual Objects*, or list the bad ones:

```bash
esxcli vsan debug object list | awk '/Object UUID:/{u=$NF} /Health:/ && !/Health: healthy/{print u, $0}'
# The line "Path" shows the name of the machine
esxcli vsan debug object list -u <object-uuid>
```

!!! tip "Only swap files are inaccessible?"
    Skyline Health then offers **Purge inaccessible VM Swap Objects**. That's safe.

## 3. The Network

Most vSAN problems are network problems. Run this on **every** host:

```bash
esxcli vsan cluster get
```

**Good:** the same number of members on every host, and it's the number of your hosts. Do some hosts show a smaller number? Then the cluster is split.

```bash
# Is the adapter there, and does it have an address?
esxcli vsan network list
esxcli network ip interface ipv4 get
# Does this host know all the others?
esxcli vsan cluster unicastagent list
# Can it reach them?
vmkping -I vmk2 <vsan-address-of-other-host>
# Only with MTU 9000
vmkping -I vmk2 -d -s 8972 <vsan-address-of-other-host>
# Errors on the card?
esxcli network nic stats get -n vmnic2
```

| You see | Look at |
|---|---|
| No answer at all | VLAN on the switch port, address, cable |
| Small packets work, large ones don't | A device on the way with a smaller MTU |
| `unicastagent list` is missing a host | [KB 326954](https://knowledge.broadcom.com/external/article/326954). Ask support before you add it by hand |
| Errors on the card go up | Cable, optic or switch port |

## 4. The Disks

```bash
esxcli vsan debug disk summary get
esxcli vsan storage list
# One disk: its own error counters
esxcli storage core device smart get -d <naa-name>
# What did ESXi say about it?
grep "<naa-name>" /var/run/log/vmkernel.log | tail -20
```

**Good:** every disk is green, and `In CMMDS` is `true`.

*Impending permanent disk failure* means: vSAN has found a dying disk, and moves the data away by itself. Wait until that is done, then [replace the disk](../operations/disks-and-hosts.md#replace-a-failed-disk). Source: [KB 326878](https://knowledge.broadcom.com/external/article/326878).

## 5. Speed

Start with [A machine is slow](../operations/cluster-services.md#a-machine-is-slow). It leads you to the host, the network or the disk.

**Congestion** tells you that the disks can't keep up. Skyline Health shows it: below 200 is green, 200 to 220 is yellow, above is red. A low number with normal speed is no problem ([KB 326891](https://knowledge.broadcom.com/external/article/326891)).

## Where Are the Logs?

| Log | Where | For |
|---|---|---|
| `vmkernel.log` | Host, `/var/run/log/` | Disks and network |
| `clomd.log` | Host, `/var/run/log/` | Why vSAN doesn't repair |
| `vsanmgmt.log` | Host, `/var/run/log/` | Health and performance service |
| `vmware-vsan-health-service.log` | vCenter, `/var/log/vmware/vsan-health/` | Skyline Health itself |

**RVC** is deprecated since VCF 9.0. Use the commands on this page.

## Verify resolution

- [ ] Skyline Health is green after a *Retest*
- [ ] Only `healthy` has a number in the object summary
- [ ] Every host shows all members
- [ ] The resync is done

## See also

- [vSAN — Common Issues](common-issues.md)
- [vSAN — Escalation](escalation.md)
- [vSAN — Commands](../operations/cli-reference.md)
