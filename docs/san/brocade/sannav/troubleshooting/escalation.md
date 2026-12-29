---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "How to collect SANnav support files safely, what to write in the case, and what not to do while SANnav is down."
---
# Brocade SANnav — Escalation

<div class="kb-summary">
How to collect SANnav support files safely, what to write in the case, and what not to do.

*Applies to: Brocade SANnav Management Portal 3.0*
</div>

```d2
direction: down
q1: "Is a SANnav backup running?" {shape: diamond}
w: "Wait until it finishes"
q2: "Does the web page work?" {shape: diamond}
web: "Collect files in the web page"
cli: "Collect files with sannavcc"
s: "Check for secrets, then open a case"
q1 -> w: "Yes"
w -> q2
q1 -> q2: "No"
q2 -> web: "Yes"
q2 -> cli: "No"
web -> s
cli -> s
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.0 and 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** a SANnav login, and the `sannavmgr` account on the server
- **Gather first:** the time it started, the switches affected, and any change to passwords, certificates, firewalls or versions
- **Good to know:** SANnav manages the switches. **If it's down, storage traffic normally keeps going**

## Collect the Support Files

**Don't start this while a SANnav backup is running.** Check that there's enough free disk space.

**If the web page works:** go to **SANnav > Services > SANnav Support Data Collection**, and generate a new file. You can then download it.

**If SANnav is down:** as `sannavmgr`, use the menu, choice **8**, then **10**:

```bash
cd <install_home>/bin
./sannavcc
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Broadcom says to use the menu **only when SANnav is down, or when support asks**. It can disrupt SANnav while it's running.

If a switch is involved, also run `supportsave` on it. See [Fabric OS escalation](../../fabric-os/troubleshooting/escalation.md).

!!! danger "Check for secrets before you share anything"
    Logs and support files can contain passwords, keys, customer data and details about your systems. Get approval, and use only Broadcom's or your switch vendor's official upload. If you find a secret, **don't send the file. Contact the security team.**

The files can include the database, settings and logs, so **treat all of it as sensitive**.

## What to Write in the Case

```text
Problem:      <what is wrong, in one line>
Started:      <date, time and time zone>
SANnav:       <full version, server operating system>
Switches:     <number affected, Fabric OS versions>
Changed:      <upgrades, passwords, certificates, firewalls>
Tried so far: <each step and its result>
```

Open the case with the company that supports your SANnav: Broadcom, or the vendor you bought it from. Your contract says how fast they must answer.

## What Not to Do

| Don't | Why |
|---|---|
| Restart SANnav during a failed upgrade | Ask support first. It could make recovery harder |
| Delete or change database files | You could lose your history and settings |
| Run the upgrade again straight away | Let support look at why it failed |
| Change zoning in two places at once | Agree on one person and one tool until SANnav is healthy |

## If SANnav Is Down

You can still manage each switch from its command line or Web Tools. **You may not get alerts from SANnav**, so check the switches yourself with `mapsdb --show` until it's back.

## Verify resolution

- You can log in, and every switch shows as reachable
- A test alert arrives, and charts have new data
- A new backup finishes

## See also

- [SANnav — Diagnostics](diagnostics.md)
- [SANnav — Common Issues](common-issues.md)
