---
tags:
  - netapp
  - troubleshooting
search:
  boost: 1.5
description: "Read-only ONTAP commands to find the cause of a problem: cluster, disks, network, access, performance, events and AutoSupport."
---
# ONTAP — Diagnostics

<div class="kb-summary">
Commands that find the cause of a problem. **They only show information**, except where the page says so.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

```d2
direction: down
c: "Server or program"
n: "Network: switch, port, address (LIF)"
s: "SVM: NFS, SMB, iSCSI, FC and access rules"
v: "Volume or LUN: online? space?"
a: "Local tier: online? RAID normal?"
d: "Disks and shelves"
c -> n: "ping, port test"
n -> s: "check-access"
s -> v: "latency by layer"
v -> a
a -> d
```

Work from the top down. Stop at the first layer that isn't right.

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** the names and addresses are examples. Replace them, and check the cluster name in the prompt before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's guides, but **weren't run on a real cluster**

## Three tips for the ONTAP command line

**1. Filter inside the command.** ONTAP isn't Linux: `awk`, `sort` and `head` don't work there.

| You want | Write |
|---|---|
| More than 80% used | `volume show -percent-used >80` |
| Everything that isn't online | `volume show -state !online` |
| Names that start with `db` | `volume show -volume db*` |
| One of two values | `event log show -severity ERROR|ALERT` |
| Only some columns | `volume show -fields size,percent-used` |

**2. Go back to normal rights.** Some commands need `set -privilege advanced`. Type `set -privilege admin` straight after.

**3. Stop long lists from pausing:** `rows 0`.

## The cluster

```bash
cluster show
system health subsystem show
system health alert show
storage failover show
system node show -fields uptime,health,model
version
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/system-health-subsystem-show.html
```

If commands are slow, or nodes disagree, check the cluster's internal databases:

```bash
set -privilege advanced
cluster ring show
set -privilege admin
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/cluster-ring-show.html
```

For each unit (`mgmt`, `vldb`, `vifmgr`, `bcomd`, `crs`), all nodes must show the **same master** and the same epoch. None may be `offline`. If not, **call NetApp Support**. Don't restart nodes to try to fix it.

## Disks and local tiers

```bash
storage aggregate show -fields node,state,raidstatus,percent-used
storage aggregate show-status -aggregate aggr1_node1
storage disk show -broken
storage disk show -errors
storage aggregate show-spare-disks
storage shelf show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/storage-aggregate-show-status.html
```

`raidstatus` should say `normal`. `reconstruct` means that a disk is being rebuilt. `degraded` means that a disk is missing.

## Volumes and LUNs

```bash
volume show -state !online
volume show -percent-used >85 -fields size,used,available,percent-used
volume show-space -vserver svm1 -volume vol1
lun show -state offline
snapmirror show -healthy false -fields state,status,lag-time,unhealthy-reason
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/volume-show-space.html
```

## Network

```bash
network port show -fields link,mtu,speed-oper,health-status
network interface show -status-oper down
network interface show -is-home false
network route show
network ping -vserver svm1 -lif nfs_lif1 -destination 192.0.2.50
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/network-ping.html
```

To test large packets (jumbo frames, MTU 9000), don't let the network split them:

```bash
network ping -vserver svm1 -lif nfs_lif1 -destination 192.0.2.50 -packet-size 8972 -disallow-fragmentation true
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/network-ping.html
```

If this fails and a normal ping works, the MTU is wrong somewhere on the way.

To test the private cluster network, use `cluster ping-cluster -node node1` (advanced rights). It sends test messages between the nodes.

## Access and sign-in

```bash
vserver show -vserver svm1 -fields admin-state,operational-state
vserver export-policy check-access -vserver svm1 -volume vol1 -client-ip 192.0.2.50 -authentication-method sys -protocol nfs3 -access-type read
vserver nfs connected-clients show -vserver svm1
vserver cifs check -vserver svm1
vserver cifs session show -vserver svm1
vserver iscsi session show -vserver svm1
vserver services name-service dns check -vserver svm1
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/vserver-nfs-connected-clients-show.html
```

Time matters for Windows sign-in. `cluster time-service ntp status show` (advanced rights) shows whether each node reaches its time servers.

## Performance

```bash
qos statistics volume latency show -vserver svm1 -volume vol1 -iterations 10
qos statistics volume performance show -vserver svm1 -volume vol1 -iterations 10
statistics top client show
statistics top file show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/qos-statistics-volume-latency-show.html
```

The latency command splits the time by layer. [Common Issues](common-issues.md#storage-is-slow) explains the columns.

**There's no single "good" number.** It depends on your disks and your work. Save the numbers on a normal day and compare. [Unified Manager](https://docs.netapp.com/us-en/active-iq-unified-manager/) and [Harvest](https://netapp.github.io/harvest/) keep a history, which these commands don't.

## Events

```bash
event log show -severity EMERGENCY|ALERT|ERROR -time >1d
event log show -message-name monitor.volume*
event catalog show -message-name callhome.spares.low -instance
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/event-log-show.html
```

`-time >1d` means the last day. `event catalog show` explains an event and says what to do.

| Event | Level | Means |
|---|---|---|
| `monitor.volume.full` | ALERT | A volume or local tier is at least 98% full |
| `monitor.volume.nearlyFull` | ERROR | It's at least 95% full |
| `wafl.vol.autoSize.fail` | NOTICE | A volume couldn't grow by itself |
| `wafl.vol.outOfInodes` | ERROR | No room for new files, even if there's free space |
| `raid.config.filesystem.disk.failed` | ERROR | A disk with data failed |
| `raid.rg.degraded` | NOTICE | A disk group lost protection |
| `callhome.spares.low` | ERROR | There's no suitable spare disk |
| `callhome.hainterconnect.down` | ALERT | The link between two partner nodes is down |
| `cf.fsm.takeover.noHeartbeat` | ALERT | The partner doesn't answer, so this node tries a takeover |
| `vifmgr.lifdown.noports` | ALERT | An address is down: there's no good port for it |
| `secd.conn.auth.failure` | NOTICE | The SVM can't reach or sign in to a server such as LDAP or a domain controller |

**Some serious faults are only `NOTICE`,** such as a disk group without protection. Don't look only at errors. Names and levels come from NetApp's [event reference](https://docs.netapp.com/us-en/ontap-ems/).

## Collect data for NetApp

**This sends data to NetApp.** Read [the secrets check](escalation.md#check-for-secrets) first.

```bash
system node autosupport invoke -node * -type all -message "Case number: problem in a few words"
system node autosupport history show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/system-node-autosupport-invoke.html
```

## Verify

- You can name the layer with the fault, and show the output that proves it
- You're back at normal rights: the prompt doesn't show `*`

## See also

- [ONTAP — Common Issues](common-issues.md)
- [ONTAP — Escalation](escalation.md)
- [ONTAP — CLI Reference](../operations/cli-reference.md)
