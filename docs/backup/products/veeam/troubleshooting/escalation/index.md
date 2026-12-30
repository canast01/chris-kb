---
tags:
  - veeam
  - troubleshooting
description: "When and how to open a Veeam support case: severity, what to collect, text template, how to speed it up, and what not to do before support answers."
---
# Veeam — Escalation

<div class="kb-summary">
When to call Veeam support, and what to have ready.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
a: "Restore blocked,\nor under attack?"
b: "Case now,\nthen call"
c: "Try for\n1 hour"
d: "Collect logs,\nopen a case"
a -> b: "yes"
a -> c: "no"
c -> d: "not solved"
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a Veeam account that is **Case Administrator** for your company, and the support contract
- **Changes:** nothing. Collecting logs only reads
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values
- **Check today, not on the bad day:** can at least two people sign in to [my.veeam.com](https://my.veeam.com) and see **Open a case**?

## When

| Situation | Severity | Do this |
|---|---|---|
| You can't restore data that you need now. Backup server is down. Attack | **1** | Open a case, **then call** |
| Many jobs fail, no new backups | 2 | Open a case the same day |
| One job fails, or something is slow | 3 | First try [Common Issues](../common-issues/index.md) |
| Question | 4 | Case, or the [forum](https://forums.veeam.com) |

Veeam sets the final severity and the response times by its [support policy](https://www.veeam.com/support-policy.html).

## Who Else?

| Problem | Ask |
|---|---|
| Snapshot, consolidation, CBT, vCenter | Broadcom (VMware) |
| Repository disks, SAN, NAS | Maker of the storage |
| VSS error in Windows or SQL Server | Microsoft |
| Object storage | Cloud provider |

If you aren't sure: Veeam first. Their engineers see in the log which side failed.

## What to Collect

- [ ] Version and build: **Help > About**
- [ ] Support ID: **Help > License**
- [ ] Exact error text, the job, the machine, the time **with time zone**
- [ ] Since when? What changed before that?
- [ ] What you tried
- [ ] [Logs](../diagnostics/index.md#6-collect-logs)

## Open the Case

1. Sign in to [my.veeam.com](https://my.veeam.com) > **Support** > **Open a case** > **Technical product support**
2. Fill in the text below, and attach the logs
3. **Severity 1: then call.** The phone system asks for the case number. The numbers are in the portal

```text
Product and build:  Veeam Backup & Replication 13.2.0.193, appliance / Windows
Problem:            <what fails, with the exact error text>
Effect:             <what you can't do. How many machines? Which deadline?>
Since:              <date, time, time zone>
Changed before:     <update, password, network, storage, nothing known>
Tried:              <steps, and what happened>
Logs:               <file name, job, day>
Contact:            <name, phone, when you can be reached>
```

Source: [KB1771](https://www.veeam.com/kb1771).

## While You Wait

**Don't:**

- delete backups, snapshots or files in the repository
- edit the database
- install an update "to see if it helps"
- run the same failed job again and again

**Do:**

- save the logs before Veeam deletes them
- check that the second copy is good, and don't touch it
- find another way: restore from the copy, from tape, or with the machine's replica

## It Takes Too Long

1. Write in the case what the delay costs you, with numbers
2. Ask for a higher severity, or for the manager on duty. The portal has **Talk to a manager**
3. Tell your Veeam partner or account manager the case number

## Afterwards

- [ ] Cause and fix are written down, with the case number
- [ ] The backups of the lost days: are they missing? Tell the owner
- [ ] Can a check find this earlier next time? Add it to the [Health Checks](../../operations/health-checks/index.md)

## See also

- [Common Issues](../common-issues/index.md)
- [Diagnostics](../diagnostics/index.md)
