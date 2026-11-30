---
tags:
  - dell
  - operations
---
# SRDF/A — Scripts

<div class="kb-summary">
Why the old SRDF/A scripts were removed, and how to check replication without trusting a false pass.

*Applies to: SRDF/A. Check the guide for your exact product and version.*
</div>

```d2
direction: down

s1: "Check every array you can reach" {shape: rectangle}
s2: "Compare every pair with the approved list" {shape: rectangle}
s3: "Treat a failed check as unknown" {shape: rectangle}
s4: "Check both sides for invalid tracks" {shape: rectangle}
s5: "Get help before a change" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

- **Access:** a read-only account, if your version supports one
- **Records:** your approved list of every array or cluster, and all its pairs
- **Guide:** the vendor's guide for your **exact product and version**
- **Support:** the incident lead and Dell Support contact details

!!! danger "Don't use scripts from old versions of this page"
    In tests with fake results, **four scripts reported success when the connection
    failed**. The regular health check also reported success when **every pair was
    Inconsistent**, because its search for `Consistent` matched `Inconsistent`. All the
    scripts have been removed, because the others weren't tested.

## Check by Hand

There's **no tested replacement script yet**. Use Dell's guide for your version. Details
below come from the **Solutions Enabler 10.4 SRDF CLI guide**, and the rest is general
safety advice.

1. Use read-only queries on **both arrays**, if you can reach them. **If you can't check one
   side, its state is unknown.**
2. Read the result for **every pair**, and compare it with your approved list.
3. **Don't rely on `Consistent` alone.** It can miss changes that R1 still needs from R2.
   Check invalid tracks on **both sides** too. Dell's check for this uses `verify` with
   `-consistent -noinvalids`. Use the full command in Dell's guide.
4. With `verify`, **check one state at a time and read the whole message**. Only
   `All devices` means every device **in that group** is in that state. It doesn't cover
   missing pairs or other groups. With several states, **each device can be in any of
   them**.
5. Check which hosts can write to each copy, and have the app owners check their data.
6. Before any change, follow the [SRDF safety steps](procedures.md#before-any-srdf-change).
   **A clean check doesn't prove that a failover, restore or failback is safe.**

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

- [Srdf A — Procedures](../procedures/)
- [Srdf A — CLI Reference](../cli-reference/)
- [Srdf A — Health Checks](../health-checks/)
