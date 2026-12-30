---
tags:
  - confluence
  - troubleshooting
  - support
description: "Open a Confluence support case with Atlassian: when to call, severity levels, what to send, how to remove secrets and what to do meanwhile."
---
# Confluence — Escalation

<div class="kb-summary">
When and how to ask Atlassian for help with Confluence.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
a: "Collect facts"
b: "Remove\nsecrets"
c: "Open a case"
d: "Work with\nsupport"
e: "Write down\nthe cause"
a -> b
b -> c
c -> d
d -> e
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a technical contact of the license, and a login on the nodes
- **Changes:** nothing in Confluence. But you send data to another company, so check it first
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

## When

**Now**, if one of these is true:

- Confluence is down for everyone, and [the first steps](../common-issues/index.md) don't help
- You see lost or wrong data
- An upgrade failed, and you're not sure how to go back
- You think that someone broke in. Call your **own security team first**

!!! danger "Before you try something risky"
    Never change the database by hand, and don't restore or delete, without a fresh backup. If you aren't sure, ask first.

## Where

[support.atlassian.com/contact](https://support.atlassian.com/contact/). You need your license's **support number (SEN)**, in **General Configuration > License Details**, and must be a *technical contact* of the license.

- Apps from other companies: ask **their** support. The address is in **Manage apps**
- Is Cloud down? See [status.atlassian.com](https://status.atlassian.com/) first
- Atlassian helps only with [supported versions](../../release-notes.md#supported-versions)

The old page had a telephone number and fixed answer times. We didn't find them in Atlassian's documentation.

## Severity

| Level | Atlassian's meaning |
|---|---|
| 1 | The live system is down, or a main function fails for many people |
| 2 | Serious: Confluence works, but badly |
| 3 | Moderate effect on the business |
| 4 | Question, or small effect |

Be honest. For level 1, someone must be there to work with support **all the time**. The times for an answer depend on your contract. See [Atlassian's offer](https://confluence.atlassian.com/support/atlassian-support-offerings-193299636.html).

## What to Send

```text
Problem:        <one sentence>
Since:          <date, time, time zone>
Who:            <all / one node / one space / some people>
Version:        <Confluence 10.2.x, database, number of nodes, Java>
Changed before: <upgrade, app, network, nothing known>
First error:    <copy from the log, with the time>
Tried so far:   <steps and results>
Effect:         <how many people, what can't they do>
```

Add the [support zip](../diagnostics/index.md#support-zip) from each affected node. For *slow*: also [thread dumps](../diagnostics/index.md#thread-dumps).

If you can't sign in, pack the logs by hand:

```bash
( umask 077
sudo tar -czf - /var/atlassian/application-data/confluence/logs /opt/atlassian/confluence/logs/catalina.out \
  > ~/confluence-logs-$(hostname -s)-$(date +%Y%m%d).tar.gz )
```

## Check for Secrets

!!! danger "Look inside before you upload"
    Logs and settings can contain passwords, tokens, names and page text.

```bash
mkdir -m 700 ~/check && unzip -q <support.zip> -d ~/check
grep -rniE 'password|passwd|secret|token|authorization|bearer|private key' ~/check | cut -c1-200 | less
```

- This finds many secrets, **not all**. Look at the files yourself too
- Replace what you find, and make a new zip
- Never send a heap dump, a database copy, `confluence.cfg.xml` or the folder `keys/` without the OK of your security team
- Did a real secret get out? **Replace it.** Deleting the file isn't enough

## While You Wait

- Tell people what's going on, and when they'll hear more
- Write down every step with the time
- Change **one thing at a time**. Don't change what support is looking at

## Verify

The case is finished when Confluence is stable again, the cause is known or written down as unknown, risky settings are back to normal, and the collected files are deleted.

## See also

- [Diagnostics](../diagnostics/index.md)
- [Common Issues](../common-issues/index.md)
