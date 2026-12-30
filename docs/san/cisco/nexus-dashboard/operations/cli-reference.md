---
tags:
  - san
  - operations
description: "The acs commands of Nexus Dashboard 4.3.1: which ones only read, which ones stop a node, and which ones erase it."
---
# Cisco Nexus Dashboard — CLI Reference

<div class="kb-summary">
The commands for a node, and which ones are dangerous.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: right
r: "Only read:\nhealth, show,\nversion, ntp show"
s: "Stop a node:\nreboot, shutdown"
e: "Erase a node:\nreboot clean,\nfactory-reset" {style.bold: true}
r -> s: "more\ndangerous"
s -> e: "most\ndangerous"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** the `rescue-user` password
- **Changes:** **some commands stop or erase a node**
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

Log in to a node:

```bash
ssh rescue-user@<node-address>
```

## Safe: They Only Read

| Command | What it shows |
|---|---|
| `acs health` | Problems. A good cluster says `All components are healthy` |
| `acs version` | The version of this node |
| `acs show cluster` | Settings of the cluster |
| `acs show nodes` | All nodes |
| `acs show masters` | Primary nodes |
| `acs show workers` | Secondary nodes |
| `acs show standbys` | Standby nodes |
| `acs ntp show` | Time servers |
| `acs lldp show` | Which switch ports the node is connected to. New in 4.3.1 |
| `kubectl get pods -A` | The programs inside. **Only look** |

## Support File

```bash
acs techsupport collect
```

It writes a large file to this node. Use the [web interface](../troubleshooting/diagnostics.md#collect-tech-support) first, and this only if that fails.

## Password

```bash
acs passwd
```

This changes the password of `rescue-user` only. When you change `admin` in the web interface, `rescue-user` normally gets the same new password.

## They Stop a Node

| Command | What it does |
|---|---|
| `acs reboot` | Restarts the node. Data and settings stay |
| `acs shutdown` | Turns the node off safely |

**One node at a time.** Wait until `acs health` is clean on every node before the next one. Use `acs shutdown` before work on the hardware or CIMC. Pulling the power can damage the data.

## They Erase a Node

!!! danger "Don't use these to fix a problem"
    - `acs reboot clean` **erases all Nexus Dashboard data on the node**
    - `acs reboot factory-reset` resets the node completely

    On a cluster with one node, `acs reboot clean` can also break the cluster (Cisco bug CSCwt42224). **Contact Cisco first.**

## Commands That Don't Exist

Older pages here listed `acs` commands for backups, apps, upgrades and certificates. They aren't in Cisco's guide. Use the web interface for these tasks.

Full list: [Cisco's troubleshooting guide](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html).

## See also

- [Diagnostics](../troubleshooting/diagnostics.md)
- [Health Checks](health-checks.md)
- [Cisco MDS — Operations](../../mds/operations/index.md), for commands on the switches
