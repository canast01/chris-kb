---
tags:
  - commvault
  - troubleshooting
  - escalation
description: "When and how to open a Commvault support case: what to collect, how to send logs safely, severity, and what not to do meanwhile."
---
# Commvault — Escalation

<div class="kb-summary">
When to call Commvault, what to send, and what to leave alone until they answer.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
a: "Can't restore,\nor all is down"
b: "Collect facts"
c: "Send logs"
d: "Open the case"
e: "Call, if\nurgent"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a login for the support portal, and an administrator of Commvault. **Get the login now,** it can take a day or two
- **Changes:** sending logs starts a job, but changes nothing else
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

## When to Call

| What happens | Our advice |
|---|---|
| An important restore fails | **Call at once** |
| The CommServe is down, and you can't recover it | **Call at once** |
| You see an attack | Your **security team** first, then Commvault |
| No backups for a day | Open a case, and call |
| The deduplication database can't repair itself | Open a case. Don't try things |
| One server fails | First [Common Issues](../common-issues/index.md), then a case |

## Collect the Facts

- [ ] **CommCell ID** and release with its maintenance release. You find them at **Manage > CommCell**
- [ ] **Job numbers** and the exact error text
- [ ] When did it start? When did it last work?
- [ ] What changed in the last days?
- [ ] How many servers have the problem?
- [ ] What did you try already?

**If the CommServe is down, you can't look up the CommCell ID.** Write it down today.

## Send the Logs

1. Go to the right place. For one job: **Monitor > Jobs**, menu of the job, **Logs > Send logs**. For all: **Manage > CommCell > Send logs**. For a server: **Manage > Infrastructure > Servers**, menu, **Send logs**
2. Look what is chosen. **Leave out the database, unless support asks for it.** It holds names and settings of your whole company
3. **Output:** **Upload to support**, or **Output to path** if you want to look at it first

More: [Send logs](https://documentation.commvault.com/11.44/software/sending_log_files.html).

!!! danger "Check for secrets before you share anything with support"
    Logs can contain server names, user names, paths and addresses. Sometimes also passwords, in scripts that run before a backup. Ask your security team what may leave the company. Never send tokens, passphrases or encryption keys.

## Open the Case

1. Go to [support.commvault.com](https://support.commvault.com), and sign in
2. Make a new case. Give the CommCell ID and the release
3. Choose the severity **honestly**, by what it does to your business
4. **First line:** what fails, for how many, since when
5. Add the facts from above, and the job number of the log upload
6. **Is it urgent? Then also call.** The numbers and the response times of your contract are in the [support guide](https://support.commvault.com/AdditionalInfo/GlobalTechnicalSupportGuide)

An example:

```text
Restore of 1 VM fails since 2026-12-29 02:15 UTC. The business is stopped.
CommCell ID: <id>   Release: 11.44.37
Jobs: 84321, 84322   Error: <exact text>
Last good restore: 2026-12-01
Changed: MediaAgent updated on 2026-12-28
Tried: the second copy, same error. Services run, ports are open.
Logs: uploaded, job 84330
```

## While You Wait

| Don't | Why |
|---|---|
| Seal or delete the deduplication database | You may lose space or data. It can't be undone |
| Delete jobs or logs | Support needs them |
| Upgrade | Then nobody knows what was the cause |
| Go back to a VM snapshot of the CommServe | Commvault warns that data can be lost |
| Restart everything again and again | Running jobs end, and the logs are overwritten |

**Do:** save the logs, write down each step with its time, and look for another way. Is there a second copy? Can another MediaAgent do the work?

## See also

- [Diagnostics](../diagnostics/index.md)
- [Common Issues](../common-issues/index.md)
- [Backup and Restore](../../operations/backup-restore/index.md)
