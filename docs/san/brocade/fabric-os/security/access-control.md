---
tags:
  - san
  - security
description: "Control who can manage a Brocade switch and what can join the fabric: roles, IP filters, and SCC and DCC policies."
---
# FabricOS — Access Control

<div class="kb-summary">
Control who can manage a switch, and what can join the fabric.

*Applies to: Brocade Fabric OS 9.x*
</div>

```d2
direction: down
a: "IP filter: which computers can connect"
b: "Login: who you are"
c: "Role: what you can do"
d: "SCC policy: which switches can join"
e: "DCC policy: which devices, on which port"
f: "Zoning: who can talk to whom"
m: "Managing the switch" {shape: oval}
n: "Joining the fabric" {shape: oval}
m -> a -> b -> c
n -> d -> e -> f
```

!!! note "What was checked"
    The facts come from Broadcom's Fabric OS 9.2.x administration guide and command reference. Nothing here was run on a real switch. Other versions can differ, so check yours with `help <command>`.

## Before you begin

- **Approval:** use a change window, and work on **one fabric at a time**
- **Way back in:** test the serial console login first. Keep a second session open while you work
- **Backup:** save the settings with `configupload -all`

## Roles

Give people the smallest role that lets them do their job.

| Role | What it's for |
|---|---|
| **User** | Looking only |
| **BasicSwitchAdmin** | Mostly looking, with a few local commands |
| **Operator** | Routine switch maintenance. **It isn't read-only** |
| **ZoneAdmin** | Zoning only |
| **SwitchAdmin** | Most local commands. Not security, accounts or zoning |
| **FabricAdmin** | All switch and fabric commands. Not accounts |
| **SecurityAdmin** | Security and accounts |
| **Admin** | Everything |

```bash
userconfig --show -a
roleconfig --show -all
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```


## IP Filter

The IP filter is the switch's own firewall for management. It doesn't affect storage traffic.

```bash
ipfilter --show
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Switches with 9.2's default settings allow SSH (22), HTTPS (443), SNMP (161) and time (123), and block Telnet (23) and HTTP (80). **They allow them from any address.** To limit that to your management network, use your own policy.

!!! danger "A wrong filter locks you out"
    Read every rule, and make sure **your own address** and your monitoring and backup servers are allowed. Test the console login first. Only `--activate` puts it into use.

1. Copy a policy: `ipfilter --clone <new> -from <existing>`
2. Change the copy with `--addrule` and `--delrule`. Rules are read in order, from the top
3. Check it: `ipfilter --show <new>`
4. Get a second person to read it
5. Activate it: `ipfilter --activate <new>`
6. Open a **new** session to test it, before you close the old one

**Two hidden rules** at the end of every policy allow TCP and UDP ports **1024 to 65535** from anywhere. Block a port yourself if you don't want that.

Don't use `ipfilter --default` to tidy up. It **deletes all your own policies**.

## Which Switches Can Join: SCC

The SCC policy lists the switches that can join.

| Policy | What happens |
|---|---|
| None | Any switch can join |
| Active, with a list | Switches that aren't on it are cut off |
| Active, but **empty** | **Every neighboring switch is cut off** |

```bash
secpolicyshow
fddcfg --showall
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`fddcfg --showall` shows if the policy is the same across the fabric. **Strict** mode makes every switch use the same list.

!!! note "Fabric binding"
    Older versions of this page had a separate fabric binding command. It isn't in Broadcom's 9.2 list. An SCC policy in strict mode does that job.

## Which Devices Can Join: DCC

A DCC policy ties a device to a port. It's a lot of work to keep up to date, because **a replaced adapter won't connect until you change the policy**. Many sites use zoning and locked rooms instead.

!!! danger "Turning on a policy can cut off storage"
    `secpolicyactivate` turns on **every** pending SCC and DCC change, and can apply them to the whole fabric. Compare the lists with `fabricshow` and `nsallshow` first. Get a second person to check them, and test on one fabric while hosts use the other.

## Problems

| Problem | What to check |
|---|---|
| A person can't run a command | Their role, in `userconfig --show <name>` |
| SSH is refused | `ipfilter --show`, from the console |
| A new switch can't join | `secpolicyshow "SCC_POLICY"`, and the reason in `switchshow` |
| A new device can't log in | `secpolicyshow`, for a DCC policy on that port |

## See also

- [Authentication](authentication.md)
- [Hardening](hardening.md)
- [Common Issues](../troubleshooting/common-issues.md)
