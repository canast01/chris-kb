---
tags:
  - dell
  - operations
---
# RecoverPoint — Scripts

<div class="kb-summary">
Why the old RecoverPoint scripts were removed, and how to check protection without trusting a false pass.

*Applies to: RecoverPoint. Check the guide for your exact product and version.*
</div>

```d2
direction: down

s1: "Check every cluster you can reach" {shape: rectangle}
s2: "Compare every group and copy with the approved list" {shape: rectangle}
s3: "Treat a failed check as unknown" {shape: rectangle}
s4: "Check images, links and journals" {shape: rectangle}
s5: "Get help before a change" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

- **Access:** a read-only account, if your version supports one
- **Records:** your approved list of every array or cluster, and all its groups, copies, links and RPAs
- **Guide:** the vendor's guide for your **exact product and version**
- **Support:** the incident lead and Dell Support contact details

!!! danger "Don't use scripts from old versions of this page"
    In a test with a fake failed connection, the daily, pre-change and post-change scripts
    **all reported success**. The pre-change script said every group was active, the RPAs
    were healthy and there were no alarms, **without getting any data**. All the scripts
    have been removed, because the others weren't tested.

## Check by Hand

There's **no tested replacement script yet**. This is general safety advice. Use the
RecoverPoint guide for your exact product and version. RecoverPoint for VMs has its own
guides.

1. Check **every cluster** you can reach. **If you can't check one, its state is unknown.**
2. Compare **every** consistency group, copy, link and RPA with your approved list. An
   error, empty list or missing item **doesn't mean it's healthy**.
3. Read every alert, and check whether it's still active and what it affects.
4. Check the transfer state, the journal space, and the time of the latest usable image for
   each copy.
5. Check whether image access is on and **which hosts can write to that copy**. Don't turn
   it on or off to test it, because that can affect writes, journals or recovery.
6. Have the app owners check that the recovery image is right. Before any failover,
   recovery or production restore, follow Dell's guide and get expert help. **The wrong
   choice can overwrite data.**

## Test a Script Safely

**Only use fake responses or a separate test system. Never cause failures on production.**
Test each of these:

| Test | What the script must do |
|---|---|
| Sign-in or the connection fails | Report a failed check and return an error |
| The connection drops **after** sign-in | Report a failed check, **not a pass** |
| A result is empty, incomplete or the wrong type | Report a failed check |
| An item is missing | Compare with the approved list and report it |
| Everything is unhealthy | Report **every** problem |
| A status contains the healthy word, such as `Inconsistent` | **Match the whole status**, not part of it |

Check the result of **each command**. Don't hide errors, and don't use `|| true` to carry on
after a failed check. Make sure a count is a number before you compare it.

Keep SSH host key and certificate checks on. Use a read-only account if you can, and keep
passwords out of commands, scripts and logs. Have a second person review the script before
anyone relies on it.

## If an Old Script Was Used

1. If it helped approve a change or recovery, **stop and check again by hand**. If that work
   has started, ask the incident lead or change owner before you stop or undo anything.
2. If it runs automatically, replace it with monitoring that **raises an alert when it can't
   get data**. Don't leave a gap with no monitoring.
3. If it may have connected to the wrong server, or a password may have been exposed, tell
   your security team.

## Verify

- Every test in the table gave an error and **never a pass**
- Every expected item was checked, and **nothing was missing**
- Alerts reach the right people, **including when the script can't connect**
- A second person has approved the script

---

## See also

- [Recoverpoint — Procedures](../procedures/)
- [Recoverpoint — CLI Reference](../cli-reference/)
- [Recoverpoint — Health Checks](../health-checks/)
