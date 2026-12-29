---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "Read-only Nexus Dashboard checks for the cluster, nodes, time, database and network, and how to collect a tech support file."
---
# Cisco Nexus Dashboard — Diagnostics

<div class="kb-summary">
Read-only checks for a Nexus Dashboard cluster, and how to collect a tech support file.

*Applies to: Cisco Nexus Dashboard 4.x*
</div>

```d2
direction: down
a: "acs health on every node"
b: "Nodes, time and network"
c: "Pods and database"
q: "Did you find the cause?" {shape: diamond}
f: "Fix it in the web interface"
t: "Collect tech support, call Cisco"
a -> b -> c -> q
q -> f: "Yes"
q -> t: "No"
```

!!! note "What was checked"
    These facts come from published excerpts of Cisco's Nexus Dashboard 4.x guides. Nothing here was run on a real cluster. Version 3.x has different menus.

## Before you begin

- **Access:** a login that can only read is enough for the checks
- **Gather first:** when it started, what's affected, and what changed just before
- **Changes:** get approval before you change anything

!!! danger "Don't reset a node to fix a problem"
    `acs reboot clean` **erases all Nexus Dashboard data on the node**, and `acs reboot factory-reset` resets it completely. On a cluster with one node, `acs reboot clean` can also break the cluster (Cisco bug CSCwt42224). Contact Cisco first.

## Check the Cluster

Log in with SSH as `rescue-user`. Run these on **each node**, because one node can look fine while another isn't:

```bash
acs health
acs version
acs show cluster
acs show nodes
acs ntp show
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

| Command | What it shows |
|---|---|
| `acs health` | Problems in the cluster |
| `acs show masters` | Primary nodes |
| `acs show workers` | Secondary nodes |
| `acs show standbys` | Standby nodes |

Every node should have the same version.

## Check the Time

Cisco's limits for the time servers:

| Value | Limit |
|---|---|
| Delay | Less than 100 ms |
| Offset | Within 25 ms |
| Jitter | Less than 10 ms |

## Check the Pods and Database

```bash
kubectl get pods -A
acs opensearch health
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Look for pods that aren't `Running` or `Completed`, or that keep restarting. **Only look.** Cisco documents only read-only `kubectl` commands, so don't delete, restart or change anything with it.

## Check the Network

From another computer on the management network:

```bash
nc -zv <node-address> 443
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

This only shows that the port answers. If it fails, check the node's power, then the firewall.

## Collect Tech Support

Do this **before** you restart anything.

1. Go to **Admin > Tech support**
2. Choose **Collect Tech Support Files**, give it a name, and choose **Collect**
3. Download it when it's finished

If that fails, log in to **each node** as `rescue-user` and run:

```bash
acs techsupport collect
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```


## Verify resolution

- `acs health` is clean on every node
- Pods have stopped restarting
- New data arrives from every switch

## See also

- [Nexus Dashboard — Common Issues](common-issues.md)
- [Nexus Dashboard — Escalation](escalation.md)
- [Nexus Dashboard — Health Checks](../operations/health-checks.md)
