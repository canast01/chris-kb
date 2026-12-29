---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "Common Cisco DCNM problems and safe checks for a product that Cisco stopped supporting on April 30, 2026."
---
# Cisco DCNM — Common Issues

<div class="kb-summary">
Common DCNM problems, and safe checks for a product that Cisco no longer supports.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
q1: "Do hosts still reach their storage?" {shape: diamond}
sw: "Check the MDS switches first"
q2: "Does the DCNM page open?" {shape: diamond}
srv: "Check the DCNM server"
q3: "Is only one switch affected?" {shape: diamond}
one: "Check its login and network"
many: "Check DCNM's logs"
mv: "Plan the move to Nexus Dashboard"
q1 -> sw: "No"
q1 -> q2: "Yes"
q2 -> srv: "No"
q2 -> q3: "Yes"
q3 -> one: "Yes"
q3 -> many: "No"
srv -> mv
many -> mv
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **Cisco won't fix DCNM problems or release security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md).

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.5 guides and its end-of-life notice. Nothing here was run on a real DCNM server.

## Before you begin

- **Access:** a login that can only read is enough for the checks
- **Gather first:** when it started, what's affected, and what changed just before
- **Changes:** get approval before you change anything

!!! tip "DCNM isn't in the storage path"
    If DCNM stops, **hosts keep their storage**. You lose the view and the tools, but you can still manage each switch with SSH. If hosts have lost storage, go to [Cisco MDS — Common Issues](../../mds/troubleshooting/common-issues.md).

## The Web Page Doesn't Open

On the OVA or ISO appliance, log in with SSH:

```bash
appmgr status all
df -h
free -h
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

- If a disk is full, find out what's using it. **Don't delete database files or logs that you don't recognize.** If it's a virtual machine, adding disk space is safer
- If a service is down, save the logs **before** you restart anything. See [Collect the Logs](diagnostics.md#collect-the-logs)

`appmgr` is only on the appliance. On Windows or Linux, check DCNM's services with the operating system's own tools.

## One Switch Can't Be Reached

| Check | How |
|---|---|
| The switch is up | Log in to it with SSH from your own computer |
| The network path | Check the firewall between DCNM and the switch, for SSH and SNMP |
| The login | Check that DCNM's account still works, and its password hasn't changed |
| SNMP | On the switch, run `show snmp user`. The settings must match DCNM's |

Don't remove the switch from DCNM and add it again as a first step. You could lose its history.

## Charts Are Empty

Check that performance collection is turned on for that fabric, that the switch can be reached, and that the server's disk isn't full. Then check that the clock is right on the server and the switches.

## People Can't Log In

Try a **local** DCNM account. If it works, the problem is with your login server (LDAP, RADIUS or TACACS+), or the network path to it. Don't put a password on a command line to test it.

## Something Broke After a Change

If you have a virtual machine snapshot or a backup from before the change, you may be able to go back. Plan it first: **you lose everything recorded since then**, and the switches may have changed in the meantime. See [Backup and Restore](../operations/backup-restore.md).

## Verify resolution

- The web page opens, and people can log in
- Every switch can be reached, and new data arrives
- You have a recent backup, and a date for the move

## See also

- [Cisco DCNM — Diagnostics](diagnostics.md)
- [Cisco DCNM — Escalation](escalation.md)
- [Cisco Nexus Dashboard](../../nexus-dashboard/index.md)
