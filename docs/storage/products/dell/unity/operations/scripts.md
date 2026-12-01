---
tags:
  - dell
  - operations
description: "Why the Unity scripts were removed, what to check instead, and how to write safer checks."
---
# Unity — Scripts

<div class="kb-summary">
Why the Unity scripts were removed, what to check instead, and how to write safer checks.

*Applies to: Unity XT*
</div>

![Unity — Scripts](../../../../../assets/storage-dell-unity-operations-scripts.svg)

---

## Before you begin

- **People:** involve the storage team, and the host and app owners
- **Access:** sign in to Unisphere with your own account. View-only access is enough for most of these checks
- **Guide:** have Dell's guide for your exact version and a way to contact Dell support
- **Stop if:** you find a fault, or a check is blank or can't be confirmed. Don't start or continue a change

---

## Why the scripts were removed

!!! danger "All 11 Unity scripts were removed. Don't use saved or scheduled copies"
    We tested six of them with a **fake** `uemcli` that didn't connect to anything. Some said everything was fine when a check failed, came back blank or showed a real fault. The other five weren't tested, so we removed them too. **Turn off any copies, and don't trust their past results.** First, set up alerts in Unisphere or another tested tool, and check that they work.

| Test | What some scripts said |
|---|---|
| The command failed | The storage processor monitor said **PASS** |
| The result was blank, or an error came back with a success code | All six gave a pass. The pre-change script said it was **safe to proceed** |
| A storage processor had `Major failure (20)` | The storage processor monitor, daily, pre-change and post-change scripts all passed it |
| A pool was in a critical state (25) | The daily, pre-change and post-change scripts all passed it |
| A replication session was in an error state | The replication script said **all sessions were healthy**. It didn't recognize the session in the test output |

These tests used sample output, not a real Unity system. We don't know which exit code a real `uemcli` returns for each error.

## What to do instead

1. Check system health, alerts, **both** storage processors, pools, disks and replication in Unisphere. If anything is blank, missing or won't load, **that isn't a pass**.
2. Check that every host can reach its storage through **both** storage processors.
3. Send test alerts, and make sure the right people receive them. Check them regularly, and make sure someone is told if monitoring stops.
4. If a script approved a recent change, do these checks now.
5. If you find a problem or can't confirm something, **don't start or continue the change**. Contact the storage team and Dell support.

Some scripts put the password in the command, where other people using the same computer might see it. Some didn't check the system's certificate. If you used a real password, change it and tell the security team.

## If you write your own checks

This is general safety guidance, not a Dell procedure.

- Treat **UNKNOWN** as a problem, and return an error code. Use it for failed commands, timeouts, and blank, missing or unexpected results.
- Check that you got the **expected number** of storage processors, pools, disks and replication sessions.
- Pass an item only if its state is known to be healthy. Don't just search for words such as "Failed".
- Never hide errors, for example with `|| true`. Don't put passwords in commands or turn off certificate checks.
- Test failed, blank, incomplete, unexpected and faulty results. Then test it safely on a real system with Dell's guide for your version.
- A script can't approve a change. Someone must check the results.

Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19, September 2026) uses these health values in its tables or examples. Not every value applies to every item, and other versions weren't checked:

| Value | Meaning |
|---|---|
| `OK (5)` | The only value here that means just "OK" |
| `Unknown (0)` | The health isn't known. **This isn't a pass** |
| `OK BUT (7)` | **Don't pass it automatically.** Find out why |
| `Degraded/Warning (10)`, `Minor failure (15)` | There's a problem. Find out why |
| `Major failure (20)`, `Critical failure (25)`, `Non-recoverable error (30)` | There's a serious problem. Stop changes and contact Dell support |

---

## See also

- [Unity — Procedures](../procedures/)
- [Unity — CLI Reference](../cli-reference/)
- [Unity — Health Checks](../health-checks/)
