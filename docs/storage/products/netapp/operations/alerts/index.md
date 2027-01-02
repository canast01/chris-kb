---
tags:
  - netapp
  - operations
description: "Set up ONTAP alerts by mail, syslog and SNMP, test them, and know what to do first for each kind of alert."
---
# NetApp Operations — Alerts

<div class="kb-summary">
Get ONTAP alerts to the right people, test them, and know what to do first.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

```d2
direction: down
o: "ONTAP finds a fault" {shape: cylinder}
e: "Event (EMS)"
h: "Health alert, with steps to fix it"
a: "AutoSupport: message to NetApp"
y: "Your team: mail, syslog or SNMP"
n: "NetApp Support can open a case"
o -> e
o -> h
e -> y: "only if YOU set it up"
e -> a: "serious faults"
a -> n
```

ONTAP doesn't tell **your team** about events until you set it up. AutoSupport goes to NetApp.

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** the names and addresses are examples. Replace them, and check the cluster name in the prompt before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's guides, but **weren't run on a real cluster**

## Get alerts by mail

ONTAP has a ready-made filter, `important-events`, for serious events:

```bash
event config modify -mail-server mail.example.com -mail-from cluster1@example.com
event notification destination create -name storage-team -email storage-team@example.com
event notification create -filter-name important-events -destinations storage-team
event notification show
```

Official help: [NetApp, configure ems events send email](https://docs.netapp.com/us-en/ontap/error-messages/configure-ems-events-send-email-task.html).

Send it to a **shared mailbox**, not to one person. For a log server, use `-syslog` with its address in place of `-email`.

Check the filter: `event filter show -filter-name important-events`. Some faults have a low level. For example, a disk group that loses protection (`raid.rg.degraded`) is only a `NOTICE`. You may want to add it to your own filter.

## SNMP

```bash
system snmp show
system snmp traphost show
system snmp community show
```

Official help: [NetApp, commands for managing snmp](https://docs.netapp.com/us-en/ontap/networking/commands_for_managing_snmp.html).

Use **SNMP version 3**, with a password and encryption. Versions 1 and 2c send everything as plain text. See [Hardening](../../ontap/security/hardening.md).

## AutoSupport

```bash
system node autosupport show -fields state,support,transport,last-subject,last-time
system node autosupport history show
```

Official help: [NetApp, system node autosupport show](https://docs.netapp.com/us-en/ontap-cli/system-node-autosupport-show.html).

You want `state` and `support` to be `enable`, `transport` to be `https`, and a recent time.

**Planned work?** Tell NetApp, so that it doesn't open cases. This is for 4 hours:

```bash
system node autosupport invoke -node * -type all -message MAINT=4h
```

Official help: [NetApp, autosupport case suppression maintenance](https://docs.netapp.com/us-en/ontap/system-admin/autosupport-case-suppression-maintenance.html).

Give a realistic time. While it runs, **you must watch the cluster yourself**.

## Test it

```bash
event notification destination show
system node autosupport invoke -node * -type test -message "Alert test"
event log show -severity EMERGENCY|ALERT|ERROR -time >7d
```

Official help: [NetApp, event notification destination show](https://docs.netapp.com/us-en/ontap-cli/event-notification-destination-show.html).

The AutoSupport test checks only the way to NetApp, **not your own mail or log server**. NetApp's command reference has no test for those. So compare the event log with the mailbox: is there a mail for each important event? Also check that the mail server accepts mail from this cluster.

Does somebody read the mailbox? **Check again after every change** to mail or the network.

## What to do first

| Alert | How fast | First step |
|---|---|---|
| Node down, or takeover | **Now** | [A node was taken over](../../ontap/troubleshooting/common-issues.md#a-node-was-taken-over) |
| Two or more disks failed in a group | **Now. Phone NetApp** | [When to call](../../ontap/troubleshooting/escalation.md#when-to-call-straight-away) |
| Local tier almost full | **Now, above 95%** | [A local tier is full](../../ontap/troubleshooting/common-issues.md#a-local-tier-aggregate-is-full) |
| Link between partner nodes is down | **Now.** Takeover may not work | Call NetApp Support |
| One disk failed | Today | [A disk failed](../../ontap/troubleshooting/common-issues.md#a-disk-failed) |
| Volume almost full | Today | [A volume is full](../../ontap/troubleshooting/common-issues.md#a-volume-is-full) |
| SnapMirror is late | Today | [SnapMirror — Common Issues](../../snapmirror/troubleshooting/common-issues.md) |
| Ransomware warning | **Now. Call the security team** | Don't clear the alert first |

These times are a sensible start, not NetApp's rules. Agree on your own.

## Health alerts

These come with steps to fix the fault. Read them first:

```bash
system health alert show -instance
system health alert modify -node node1 -monitor node-connect -alert-id DualPathToDiskShelf_Alert -alerting-resource "50:05:0c:c1:02:00:0f:02" -acknowledge true
```

Official help: [NetApp, system health alert show](https://docs.netapp.com/us-en/ontap-cli/system-health-alert-show.html).

`-acknowledge` means that somebody is working on it. **It doesn't fix anything.** Most alerts go away by themselves after the repair. Don't use `delete` or `-suppress` to make the screen look clean: you may hide the next fault.

## Verify

- A real event reached the team's mailbox
- AutoSupport's last message was sent, and is recent
- Somebody is on duty for the "Now" alerts, also at night

## See also

- [NetApp — Health Checks](../health-checks/index.md)
- [NetApp — Support Cases](../support-cases/index.md)
- [ONTAP — Diagnostics](../../ontap/troubleshooting/diagnostics.md#events) — what the events mean
