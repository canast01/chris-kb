---
tags:
  - san
  - security
description: "Lock down a Brocade Fabric OS switch in a safe order, with read-only checks and a warning for each step that could cut off access."
---
# FabricOS — Hardening

<div class="kb-summary">
Lock down a Brocade switch in a safe order, with checks for each step.

*Applies to: Brocade Fabric OS 9.x*
</div>

```d2
direction: down
a: "1. Back up, and test the console"
b: "2. Change default passwords"
c: "3. Set time and logs"
d: "4. Set up HTTPS and SNMPv3"
e: "5. Set up the login server"
f: "6. Limit who can connect"
g: "7. Set default zone and SCC policy"
q: "Does everything still work?" {shape: diamond}
done: "Save a new backup"
undo: "Undo the last step"
a -> b -> c -> d -> e -> f -> g -> q
q -> done: "Yes"
q -> undo: "No"
```

The steps that could lock you out come late, after you've tested a way back in.

!!! note "What was checked"
    The facts come from Broadcom's Fabric OS 9.2.x administration guide and command reference. Nothing here was run on a real switch. Other versions can differ, so check yours with `help <command>`.

## Before you begin

- **Approval:** use a change window, and work on **one fabric at a time**
- **Way back in:** test the serial console login first. Keep a second session open while you work
- **Backup:** save the settings with `configupload -all`

!!! danger "Don't use the factory reset to harden a live switch"
    `factoryreset -set securitydefault` applies 9.2's secure settings, but Broadcom calls it **disruptive**. It deletes certificates and SSH keys, and logins and connections can fail.

## Checklist

| Control | Goal | How to check |
|---|---|---|
| Default passwords | All changed | `userconfig --show -a` has no `*` |
| Lockout | On | `passwdcfg --showall` |
| Time | At least two servers | `tsclockserver --show` |
| Audit log | On, and sent to your log server | `auditcfg --show -filter` |
| Log server | Set, and secure if it supports it | `syslogadmin --show -ip` |
| SNMP | SNMPv3 only | `snmpconfig --show snmpv1` |
| SSH and TLS | Strong settings | `seccryptocfg --verify default_strong` |
| HTTPS | Your own certificate | `seccertmgmt show -cert https` |
| Login server | Two, with local fallback | `aaaconfig --show` |
| IP filter | Only your management network. No Telnet or HTTP | `ipfilter --show` |
| Unused ports | Turned off | `switchshow` |
| Default zone | No Access | `defzone --show` |
| Switches that can join | Listed in an SCC policy | `secpolicyshow` |

## Audit Log

```bash
auditcfg --show -filter
auditdump --show
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`auditcfg --class` chooses what to record:

| Number | What it covers |
|---|---|
| **1** | Zoning |
| **2** | Security |
| **3** | Configuration |
| **4** | Firmware |
| **5** | Fabric |
| **7** | Logical switches |
| **8** | Commands that people type |
| **9** | MAPS |

The command **replaces** the list, so include every number you want. A good start is `auditcfg --class 1,2,3,4,5,8,9`, then `auditcfg --enable -all`. The switch keeps only the newest 1,024 entries, so **send them to a log server**.

## Log Server

Add one with `syslogadmin --set -ip <server> -secure`. Secure logs need a certificate on the switch first. Without `-secure`, the logs aren't encrypted. You can have up to six servers.

Then check that a new entry **really arrives**.

## Default Zone

The default zone applies when **no zoning is active**. Set it to **No Access**, so that devices can't all reach each other.

```bash
defzone --show
cfgactvshow
cfgtransshow
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

!!! danger "Check the active zoning first"
    If no zoning is active, or it's turned off later, No Access **stops every device from reaching its storage**. Continue only if `cfgactvshow` lists the right zoning, and `cfgtransshow` shows no open changes. Saving also saves anyone else's open changes.

In a change window, on one fabric, run `defzone --noaccess`, then `cfgsave`. Check the hosts' paths before you do the other fabric.

## Verify

Run each check in the [checklist](#checklist) again, and also check that:

- You can log in with the login server, **and** with the emergency account on the console
- Monitoring, SANnav and backups still connect
- Every host has all its paths

Then save a new backup with `configupload -all`. Use SCP or SFTP. **Treat the file as secret.**

## Review

| What | When |
|---|---|
| Accounts and roles | Every three months, and when someone leaves |
| IP filter | When your network changes |
| Certificates | At least 30 days before they end |
| Fabric OS version | Every three months, against Broadcom's security notices |

## See also

- [Authentication](authentication.md)
- [Access Control](access-control.md)
- [Encryption](encryption.md)
