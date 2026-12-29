---
tags:
  - netapp
  - troubleshooting
search:
  boost: 1.5
description: "When to call NetApp Support for ONTAP, what to collect, what not to change, and how to get a case moving."
---
# ONTAP — Escalation

<div class="kb-summary">
When to call NetApp Support, what to have ready, and what not to touch while you wait.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

```d2
direction: down
q: "Is data offline, or at risk?" {shape: diamond}
call: "Phone NetApp now: P1"
save: "Don't change anything more"
web: "Open a case on the website: P2 to P4"
col: "Check for secrets, then send AutoSupport"
mgr: "No progress: ask for the Duty Manager" {shape: hexagon}
q -> call: "yes"
q -> web: "no"
call -> save -> col
web -> col
col -> mgr
```

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** the names and addresses are examples. Replace them, and check the cluster name in the prompt before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's guides, but **weren't run on a real cluster**

## When to call straight away

- A node, or data that people need, is **down**
- **More than one disk** failed in a group, or a local tier is offline
- A node restarts again and again
- Giveback refuses, and you don't know why
- The nodes disagree about the cluster (`cluster ring show`)
- You think that data is damaged, or that someone attacked the system. For an attack, **call your security team first**

Phone numbers and priorities: [NetApp Support Cases](../../operations/support-cases/index.md). **For a P1, phone.** Don't only use the website.

## While you wait, don't

- Restart, or force a takeover or giveback
- Pull, move, assign or `unfail` disks
- Delete snapshots, or break or resync SnapMirror
- Upgrade ONTAP or firmware
- Remove logs

Each of these can destroy data or the proof of what happened.

## Check for secrets

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

AutoSupport can hide private data such as names and addresses. See `-remove-private-data` in NetApp's [reference](https://docs.netapp.com/us-en/ontap-cli/system-node-autosupport-modify.html).

## What to collect

These only show information. Save the output with the time:

```bash
version
cluster show
system node show -fields serialnumber,model,uptime,health
storage failover show
system health alert show -instance
storage aggregate show -fields node,state,raidstatus,percent-used
storage disk show -broken
volume show -state !online
network interface show -status-oper down
event log show -severity EMERGENCY|ALERT|ERROR -time >1d
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/system-node-show.html
```

Then send the full data over AutoSupport's normal, secure route:

```bash
system node autosupport invoke -node * -type all -message "Case number: problem in a few words"
system node autosupport history show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/system-node-autosupport-invoke.html
```

**Don't add a mail address with `-uri`.** Without it, ONTAP uses your normal HTTPS route. If the cluster has no internet, ask Support how to upload the files.

For a **performance** problem, Support needs data from the time it was slow. Write down the start and end time, and ask them about a [performance archive](https://docs.netapp.com/us-en/ontap-cli/system-node-autosupport-invoke-performance-archive.html).

## What to write in the case

```text
Problem:      What doesn't work? Who notices it?
Started:      Date, time and time zone
Impact:       Which services are down? How many users?
System:       Cluster name, serial numbers, ONTAP version
Changes:      What changed in the last days?
Tried:        What did you do, and what happened?
Contact:      Name and phone number, also at night
```

## If the case doesn't move

1. Phone Support with the case number and ask for the **Duty Manager**
2. Tell them what changed: more users, less protection, a deadline
3. Tell your NetApp account team

NetApp explains this in [How to escalate a case](https://kb.netapp.com/cs/General_Support/How_to_escalate_a_NetApp_Technical_Support_Case).

## Verify

- You have a case number, a priority and a next step with a time
- `system node autosupport history show` says that the data was sent
- Your team knows what nobody may touch

## See also

- [NetApp Support Cases](../../operations/support-cases/index.md)
- [ONTAP — Diagnostics](diagnostics.md)
- [ONTAP — Common Issues](common-issues.md)
