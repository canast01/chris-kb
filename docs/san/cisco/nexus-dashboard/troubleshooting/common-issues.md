---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "Fix common Cisco Nexus Dashboard problems: an unhealthy cluster, a failed node, time errors, full disks and switches it cannot reach."
---
# Cisco Nexus Dashboard — Common Issues

<div class="kb-summary">
Fix common Nexus Dashboard problems: an unhealthy cluster, a failed node, time errors and switches it can't reach.

*Applies to: Cisco Nexus Dashboard 4.x*
</div>

```d2
direction: down
q1: "Is acs health clean?" {shape: diamond}
q2: "How many primary nodes work?" {shape: diamond}
one: "One is down: replace it"
two: "Two are down: call Cisco"
all: "All work: check time and network"
q3: "Is only one switch affected?" {shape: diamond}
sw: "Check its login and network"
ts: "Collect tech support, open a case"
q1 -> q2: "No"
q1 -> q3: "Yes"
q2 -> one
q2 -> two
q2 -> all
q3 -> sw: "Yes"
q3 -> ts: "No"
```

!!! note "What was checked"
    These facts come from published excerpts of Cisco's Nexus Dashboard 4.x guides. Nothing here was run on a real cluster. Version 3.x has different menus.

## Before you begin

- **Access:** a login that can only read is enough for the checks
- **Gather first:** when it started, what's affected, and what changed just before
- **Changes:** get approval before you change anything

!!! tip "Nexus Dashboard isn't in the storage path"
    If it stops, **hosts keep their storage**, and you can still manage each switch with SSH. If hosts have lost storage, go to [Cisco MDS — Common Issues](../../mds/troubleshooting/common-issues.md).

## The Cluster Isn't Healthy

Log in to a node with SSH, as `rescue-user`:

```bash
acs health
acs show nodes
acs show masters
acs ntp show
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`acs health` should say `All components are healthy`. If not, it lists the problem.

!!! danger "Don't reset a node to fix a problem"
    `acs reboot clean` **erases all Nexus Dashboard data on the node**, and `acs reboot factory-reset` resets it completely. On a cluster with one node, `acs reboot clean` can also break the cluster (Cisco bug CSCwt42224). Contact Cisco first.

## A Node Has Failed

A cluster with three primary nodes keeps working when **one** fails. It can't manage with two down, so **don't restart another node** while one is out.

| What you have | What to do |
|---|---|
| A standby node | **Admin > System Status > Nodes**, then **Failover** on the inactive node |
| No standby node | Build a new node with the **same version**, then use **Replace** |
| Two primary nodes down | Call Cisco. It needs a manual recovery |

For both, at least two primary nodes must be healthy, and the failed one must be **turned off**. Follow [Cisco's steps](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html).

## The Time Is Wrong

Nodes must be less than **1 second** apart, or the cluster becomes unreliable. Every node needs to reach your time servers and DNS. Check `acs ntp show` on each one, and change the settings in the web interface.

## A Disk Is Full, or the Database Isn't Healthy

```bash
acs opensearch health
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Collect tech support and call Cisco. **Never delete database files or indexes to make space.** You could lose data for good.

## A Switch Can't Be Reached

1. Log in to the switch with SSH from your own computer
2. Check the firewall between the nodes and the switch
3. Check that the account Nexus Dashboard uses still works, and its password hasn't changed
4. Check the settings on the switch with `show snmp user`

## An Upgrade Is Stuck

Don't restart nodes or start the upgrade again. Check the progress in the web interface, run `acs health` on each node, collect tech support and call Cisco. **You can't go back to an older version**, so a tested backup is your only way back.

## Verify resolution

- `acs health` says `All components are healthy` on every node
- Every switch can be reached, and new data arrives
- A new backup works

## See also

- [Nexus Dashboard — Diagnostics](diagnostics.md)
- [Nexus Dashboard — Escalation](escalation.md)
- [Nexus Dashboard — Backup and Restore](../operations/backup-restore.md)
