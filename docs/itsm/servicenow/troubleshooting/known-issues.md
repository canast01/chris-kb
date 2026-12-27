---
tags:
  - servicenow
  - itsm
  - known-issues
  - troubleshooting
description: "ServiceNow known issues: ignored query conditions, empty API pages, MID Servers after upgrades and clones, stuck jobs, auto-close, XML import and rollback limits."
---
# ServiceNow — Known Issues and Error Codes

<div class="kb-summary">
Not errors in one version, but documented behavior that regularly surprises people. For errors in your version, search the knowledge base in Now Support.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

w: "When did\nit begin?"
u: "After an upgrade"
c: "After a clone"
a: "With the API\nor an import"
o: "Otherwise"

w -> u
w -> c
w -> a
w -> o
```

## Before you begin

- Compare the version: type `stats.do` in the navigator.
- For errors in a particular version, the list of known errors in [Now Support](https://support.servicenow.com/) is the right place. It changes with each patch, so it isn't copied here.

## After an upgrade

| What you see | Why | What to do |
|---|---|---|
| MID Server doesn't update | `install.service-now.com` is blocked, or the certificate check (OCSP) is | Open the [firewall](../architecture/ports.md) |
| The same on Windows | Service *Application Experience* is switched off, or the virus scanner blocks the update | Article KB0597552, or KB0870329 for virus scanners. Exceptions only together with the security team |
| MID Server stays on an old version | `mid.version.override` or `mid.pinned.version` is set | Remove it. ServiceNow advises against it, because different versions can cause outages |
| A correction doesn't work | You had changed this record, so the upgrade skipped it | [Skipped records](../operations/install-upgrade/index.md#3-skipped-records) |
| The upgrade doesn't start | The upgrade jobs were changed | Look for the warning in *Upgrade Monitor* |

## After a clone

| What you see | Why | What to do |
|---|---|---|
| MID Servers of the target are *Down* | Users were copied, so the password no longer fits | *MID Server Issue* shows the user. Correct the password |
| Jobs don't run | They're tied to a node of the source | *Scheduled Jobs Dashboard > Stuck Jobs* |
| Nobody can sign in | Only some of the user tables were excluded or preserved | Roll the clone back, and correct the profile |
| History in tickets is missing | Audit and log data isn't cloned by default | Normal |
| Work on the target is gone | It was overwritten | [Roll back](../operations/backup-restore/index.md#roll-back-a-clone) within 7 days |

## API and import

| What you see | Why | What to do |
|---|---|---|
| Too many records | Wrong field name. This part of the query is ignored | [Traps](../operations/cli-reference/index.md#traps) |
| Empty page, although there are more | The limit is applied before access is checked | Follow the `next` link |
| After an XML import, nothing is calculated or sent | Business rules don't run | Use an import set if you need them |
| Emails or changes after *Undelete Record* | The record is inserted again, so business rules run | Try it on a test instance first |

## Tickets

| What you see | Why | What to do |
|---|---|---|
| Resolved incidents are never closed | An inactivity monitor updates them, and that restarts the time | Reset condition: state is not *Resolved* |
| A major incident isn't closed | Automatic closing leaves these out | Close it by hand, after the review |
| Incident goes from *On Hold* to *In Progress* on its own | The caller has replied | Normal. Read the reply |

## Speed

| What you see | Why | What to do |
|---|---|---|
| Creating an index takes an hour or more | Large table, such as Incident or CMDB | Schedule it for a quiet time |
| Transaction is canceled | It ran longer than the quota allows | Make the query smaller. Don't simply raise the quota |

## Sources

- [MID Server upgrades](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/c_UpgradeAndTestMIDServer.html)
- [MID Server after a clone](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/mid-post-clone-issue-resolution.html)
- [Scheduled Jobs dashboard](https://www.servicenow.com/docs/r/platform-administration/scheduled-jobs-dashboard.html)
- [Table API](https://www.servicenow.com/docs/r/api-reference/rest-apis/c_TableAPI.html)
- [Closing incidents automatically](https://www.servicenow.com/docs/r/it-service-management/incident-management/configure-incident-auto-close.html)
- [Transaction quotas](https://www.servicenow.com/docs/r/platform-administration/platform-performance/c_TransactionQuotas.html)

## See also

- [ServiceNow — Common Issues](common-issues/index.md)
- [Ansible — Known Issues](../../../automation/ansible/troubleshooting/known-issues.md)
