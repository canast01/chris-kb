---
tags:
  - netapp
  - troubleshooting
search:
  boost: 1.5
description: "What to collect and what to avoid when you open a SnapCenter case with NetApp."
---
# SnapCenter — Escalation

<div class="kb-summary">
What to collect and what to avoid when you open a SnapCenter case with NetApp.

*Applies to: NetApp SnapCenter 6.2*
</div>
![SnapCenter — Escalation](../../../../../assets/storage-netapp-snapcenter-troubleshooting-escalation.svg)

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

- **Support agreement:** use it for severity levels, response times and phone numbers

---

## Before you open a case

1. If a production restore or most backups are failing, **call NetApp now**. Don't wait to
   collect everything.
2. Note the affected resources, latest good backups and recent changes, and when the
   problem started.
3. Note the SnapCenter, plug-in, ONTAP, application and operating system versions.

## Collect the details

```powershell
# Enter your sign-in details when asked. Don't type a password in the command.
Open-SmConnection -SMSbaseUrl https://snapcenter.example.com:8146
# Use the date of the problem, in the SnapCenter Server's time zone
Get-SmJobSummaryReport -Date "11/28/2026" | Format-List SmJobId, JobName, JobType, Status, JobError
Get-SmHost -IncludePluginInfo $true
```

Save the job and server logs using [Diagnostics](../diagnostics/#step-2-save-the-logs). If
storage may be involved, run this on the ONTAP cluster:

```bash
event log show -severity EMERGENCY -time >24h
event log show -severity ALERT -time >24h
event log show -severity ERROR -time >24h
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/event-log-show.html
```

Remove passwords, keys and other private details from the files. Upload them only to the
location NetApp gives you for the case.

## What NOT to Do

| Don't | Why | Do this instead |
|---|---|---|
| Restart services before you save the logs | You could lose details or interrupt jobs | Save the logs, then plan any restart with NetApp |
| Delete jobs, hosts or snapshots | You could lose details or recovery points | Keep them until NetApp and the application owner agree |
| Remap a LUN that might be in use | It could damage data or take an application offline | Find out who's using it, then ask NetApp |
| Resync or initialize a vault to clear an error | It could delete data or recovery points | Compare the copies, then ask NetApp |
| Upgrade during the incident | It can hide the cause | Agree on a plan with NetApp |

---

## Verify resolution

- New scheduled backups have succeeded, and you've tested a safe restore
- The case notes explain the cause and any follow-up work

---

## See also

- [SnapCenter — Diagnostics](../diagnostics/)
- [SnapCenter — Common Issues](../common-issues/)

---
