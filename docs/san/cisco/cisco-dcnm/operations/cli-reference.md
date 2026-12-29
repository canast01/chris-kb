---
tags:
  - operations
  - san
description: "The appmgr commands for a Cisco DCNM 11.5 appliance: check services, stop and start them safely, back up and collect support files."
---
# Cisco DCNM — CLI Reference

<div class="kb-summary">
The `appmgr` commands for a DCNM 11.5 appliance: check services, restart them safely, back up and collect support files.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
q: "Do you have two servers?" {shape: diamond}
one1: "Stop everything"
one2: "Start everything"
s1: "Stop the standby"
s2: "Stop the active"
s3: "Start the active"
s4: "Start the standby"
ok: "appmgr status all"
q -> one1: "No"
one1 -> one2
one2 -> ok
q -> s1: "Yes"
s1 -> s2
s2 -> s3
s3 -> s4
s4 -> ok
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **There are no more fixes or security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md), and use this page only until then.

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.x guides. Nothing here was run on a real DCNM server.

## Before you begin

- **Access:** an SSH login to the appliance. Some tasks need root
- **Storage traffic:** DCNM isn't in the storage path. If it stops, hosts keep their storage
- **Changes:** get approval, and agree on a time, before you change anything

!!! warning "Old commands were removed"
    Older versions of this page had scripts, service names and folders that we couldn't find in Cisco's guides. **Don't use saved copies.**

`appmgr` is only on the **OVA or ISO appliance**. On Windows or Linux, use the web page or the operating system's own tools.

## Check the Server

These only read information:

```bash
appmgr status all
appmgr show ha-role
appmgr afw show-cert-details
df -h
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

| Command | What it shows |
|---|---|
| `appmgr status all` | Whether each service is running |
| `appmgr show ha-role` | Whether this server is active or standby, if you have two |
| `appmgr afw show-cert-details` | The web certificate that's installed |

You can also use **Administration > DCNM Server > Server Status** in the web page.

## Restart DCNM

!!! warning "This stops monitoring"
    You can't see alerts or manage switches from DCNM while it's stopped. Save the logs first if you're looking for the cause of a fault.

**One server:**

```bash
appmgr stop all
appmgr status all
appmgr start all
appmgr status all
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

**Two servers:** the order matters. Wait for each step to finish, and check it with `appmgr status all`:

1. On the **standby**, run `appmgr stop all`
2. On the **active**, run `appmgr stop all`
3. On the **active**, run `appmgr start all`. Check that you can log in to the web page
4. On the **standby**, run `appmgr start all`
5. In the web page, check that the **Native HA** status is **OK**

This order is from [Cisco's guide for 11.5(3)](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1153/installation/lanfabric/cisco-dcnm-lanfabric-install-and-upgrade-guide-1153/managing_applications_in_a_high_availability_environment.html).

## Switch to the Standby Server

Use the **Failover** button on the **Native HA** page, under **Administration**. **Only do it if the status is OK.** If the two servers aren't in step, you can lose data.

Cisco says not to use `appmgr stop all` to force a switch. `appmgr failover` exists for when the web page won't open, but it has the same risk.

## Back Up and Collect Support Files

```bash
appmgr backup
appmgr tech_support
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Copy the files to another server. See [Backup and Restore](backup-restore.md) and [Collect the Logs](../troubleshooting/diagnostics.md#collect-the-logs).

## Check a Switch

If DCNM and a switch disagree, trust the switch. Log in to it with SSH:

```bash
show version
show topology
show zoneset active
show snmp user
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

See the [MDS command reference](../../mds/operations/cli-reference.md).

## Verify

- Every service is running
- You can log in to the web page
- New data arrives from every switch

## See also

- [Cisco DCNM — Health Checks](health-checks.md)
- [Cisco DCNM — Diagnostics](../troubleshooting/diagnostics.md)
