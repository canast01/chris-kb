---
tags:
  - dell
  - operations
description: "Why the old PowerStore scripts were removed, and how to make a script fail safely."
---
# PowerStore — Scripts

<div class="kb-summary">
Why the old PowerStore scripts were removed, and how to make a script fail safely.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "Find everything it can read or change" {shape: rectangle}
s2: "Make failures and empty results stop it" {shape: rectangle}
s3: "Test failures with fake responses" {shape: rectangle}
s4: "Test it away from production" {shape: rectangle}
s5: "Get it approved" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

!!! danger "Don't use scripts copied from old versions of this page"
    - In a fake array test, the connection failed right after sign-in. The old pre-change
      script still said **`PRE-CHECK PASSED — Safe to proceed`**.
    - The old cleanup script chose snapshots by name and age. Deleting a snapshot is
      **permanent**, and someone may still need it.
    - They also turned off certificate checks.

Use the [read-only status check](health-checks.md#collect-status). Its logic was tested
with fake responses, **not on a real array**. It doesn't decide whether the array is healthy.

**If an old script was used to approve a change,** check the array again. **If old cleanup
jobs are running,** pause them and check what they deleted. If their login or token may
have been exposed, have it replaced through your normal process.

## Make a Script Fail Safely

In Bash, an empty value can count as `0`, so a failed check could look like **zero
problems**. Every script must:

1. Check that **each command or request worked**.
2. Check that the result is the **right type**, not empty or an error message.
3. Check that a count is a number **before** comparing it.
4. Make sure **no results were left out** of the list. Compare it with your approved list.
5. Report **failed or unknown** when it can't check something. Never report a pass.
6. Return an error code if any check fails.

Use trusted certificates, the least access the script needs, and an approved password
vault. Don't put passwords or tokens in commands, code, shared temporary files or logs.

## Scripts That Delete or Change Things

There are **no delete or change scripts** here. Before anyone uses one:

1. Find out who needs each item, including backup tools, replication, legal holds and app
   owners. **A name and age aren't enough.**
2. Use the exact array and IDs, and have the owner check the list.
3. Set a limit on how many items it can change. **Stop if anything is unexpected.**
4. Check every item again just before changing it. A dry run can go out of date.
5. Plan how you'll recover. **Deleted snapshots can't be recovered from the Recycle Bin.**
6. Test it away from production, get it approved, and watch it while it runs.

## Test for Failures

Use a fake command or a test system to check each of these:

| Test | What should happen |
|---|---|
| Sign-in fails | It stops with an error |
| A request fails **after** sign-in | It reports a failed check, **not a pass** |
| The result is empty or the wrong type | It reports a failed check |
| The list is cut short | It gets the rest, or reports that the check is incomplete |
| One change fails | It stops, and shows what did and didn't change |

## Verify

- Each failure test gave an error and **never a pass**
- Every item was checked on the **right array**
- Passwords and tokens aren't in the script or its logs
- A second person reviewed every possible change

---

## See also

- [Powerstore — Procedures](../procedures/)
- [Powerstore — CLI Reference](../cli-reference/)
- [Powerstore — Health Checks](../health-checks/)
