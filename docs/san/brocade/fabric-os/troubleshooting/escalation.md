---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "What to collect and what to leave alone before you open a support case for a Brocade switch or fabric."
---
# Brocade Fabric OS — Escalation

<div class="kb-summary">
What to collect, and what to leave alone, before you open a support case for a Brocade switch.

*Applies to: Brocade Fabric OS 9.x*
</div>

```d2
direction: down
a: "Stop other changes on the fabric"
b: "Run supportsave on each switch"
c: "Check the files for secrets"
q: "Have hosts lost storage?" {shape: diamond}
call: "Open the case, then phone"
web: "Open the case online"
a -> b -> c -> q
q -> call: "Yes"
q -> web: "No"
```

!!! note "What was checked"
    Commands were checked against Broadcom's Fabric OS 9.2.x command reference. Nothing here was run on a real switch. Command names and options can differ in other versions, so check yours with `help <command>`. On a director, `<port>` means slot and port, such as `3/12`.

## Before you begin

- **Access:** a switch login that can only read is enough for the checks
- **Gather first:** the time it started, the switch and port, and what changed just before
- **Changes:** get approval before you change a port or zoning

## Who to Call

Many Brocade switches are sold and supported by **the company you bought them from**, such as Dell, HPE, IBM or NetApp. Check your contract. If it's with Broadcom, use [support.broadcom.com](https://support.broadcom.com/).

If hosts have lost storage, open the case and then **phone**. Don't rely on the web form. Your contract says how fast they must answer.

## What to Collect

```bash
version
chassisshow
switchshow
fabricshow
islshow
porterrshow
mapsdb --show
errdump
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Then run `supportsave` on **every switch involved**, not just the one that shows the fault. It asks for the server, the login and the folder. It can use FTP, SCP or SFTP. **Use SCP or SFTP**, because FTP sends the password as plain text.

With SCP, test it before you need it. It makes many connections, and Broadcom warns that it can be very slow if each one asks for a password.

!!! danger "Check for secrets before you share anything"
    Logs and support files can contain passwords, keys, customer data and details about your systems. Get approval, and use only Broadcom's or your switch vendor's official upload. If you find a secret, **don't send the file. Contact the security team.**

## What to Write in the Case

```text
Problem:      <what is wrong, in one line>
Started:      <date, time and time zone>
Switches:     <names, models, serial numbers, Fabric OS versions>
Affected:     <number of hosts, and whether the other fabric works>
Changed:      <anything changed in the last 24 hours>
Tried so far: <each step and its result>
```

## What Not to Do

| Don't | Why |
|---|---|
| Restart a switch to see if it helps | It interrupts traffic, and evidence can be lost |
| Clear the counters or logs | Support needs them |
| Clear or disable zoning | It can cut hosts off from storage |
| Update Fabric OS during the fault | It adds a second change to investigate |
| Swap several parts at once | You won't know which one was bad |

## Verify resolution

- Support agrees on the cause
- Every host has all its paths, and `fabricshow` lists every switch
- The counters stay the same through a busy period
- The fix is written in your change records

## See also

- [Fabric OS — Common Issues](common-issues.md)
- [Fabric OS — Diagnostics](diagnostics.md)
