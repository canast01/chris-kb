---
tags:
  - netbackup
  - troubleshooting
description: "When and how to open a Cohesity support case for NetBackup, what to collect, and a template for the text."
---
# NetBackup — Escalation

<div class="kb-summary">
When to ask Cohesity for help, and what to send.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
s: "Save\nevidence"
c: "Open\na case"
u: "Send\nthe files"
f: "Write down\nthe fix"
s -> c -> u -> f
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** an account at [Cohesity support](https://support.cohesity.com/), linked to your contract
- **Changes:** collecting files only reads. **Don't change much before you have saved the evidence**
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

## When to Call at Once

- The primary server doesn't start, or the database is damaged
- You can't restore, and somebody needs the data **now**
- Many backups are gone, and nobody knows why. **Call your security team first**
- You think about recovering the catalog
- An MSDP pool reports damaged data

**Phone is faster than the web** for these. You find the number for your country in the support portal. Have it on paper.

!!! danger "Before support answers: don't"
    - Don't delete files on the storage or in the catalog
    - Don't restore an old snapshot of the primary server
    - Don't install again

## Collect This

1. **Versions.** `cat /usr/openv/netbackup/bin/version` on each host in the problem, and your hotfixes
2. **The job:** its number and all its details, as text
3. **A time:** when did it begin, with the time zone?
4. **nbsu** from the primary server, the media server and the client:

```bash
/usr/openv/netbackup/bin/support/nbsu
```

5. **Debug logs** for the time of the problem. See [Logs](../diagnostics/index.md#4-logs)

**Easier:** once you have a case number, use **Help > Log collection > Add record** in the web UI. Choose the hosts and the time. NetBackup collects the files, and can send them to the case. In the Activity monitor, there's **Collect logs** for one job. See [Collect logs](https://docs.cohesity.com/docs/netbackup/11.3/86063237-174078192-0/v168540330-174078192).

## Text for the Case

```text title="Copy and fill in"
Product and version:   NetBackup 11.3, primary on <OS>
What doesn't work:     <one sentence>
Status code:           <code and message>
Since when:            <date, time, time zone>
How many:              <one client / one media server / all>
Did it work before:    <yes, until ...>
What changed:          <patch, password, firewall, name>
Effect on business:    <no backup for ... / restore of ... is blocked>
What we tried:         <steps and results>
Files:                 nbsu, job details, logs from <time> to <time>
Contact:               <name, phone, when>
```

**Say what the effect is.** "Payroll can't be restored, and it's due tomorrow" gets a better answer than "urgent".

## If It Takes Too Long

1. Ask in the case for an **escalation** to a manager
2. Call, and repeat the effect on your business
3. Talk to your account team at Cohesity

## If It's Not NetBackup

| Problem | Who else |
|---|---|
| Snapshot fails also by hand in vSphere | VMware by Broadcom |
| Tape drive or library | Its maker |
| Database tool reports the error | Your database team |
| Appliance hardware | Cohesity, as a hardware case |

## Afterwards

- [ ] Write down the cause and the fix, with the case number
- [ ] Set the log levels back
- [ ] Delete the collected files. They hold details about your network
- [ ] Can a check find it earlier next time? Add it to the [health checks](../../operations/health-checks/index.md)

## See also

- [Diagnostics](../diagnostics/index.md)
- [Known Issues](../known-issues.md)
