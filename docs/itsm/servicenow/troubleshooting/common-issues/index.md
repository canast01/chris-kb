---
tags:
  - servicenow
  - troubleshooting
search:
  boost: 1.5
description: "ServiceNow common issues: sign-in, missing records and menus, slow pages, MID Server down, email, failed imports, approvals and assignment."
---
# ServiceNow Common Issues

<div class="kb-summary">
The problems that come up most often, with the checks in the order that saves the most time.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: down

q: "Who has the problem?"
o: "One person"
s: "Some people"
a: "Everybody"
o1: "Account, role,\nbrowser"
s1: "Same group, place\nor page?"
a1: "Status, network,\nsingle sign-on"
e: "Call Now Support"

q -> o -> o1
q -> s -> s1
q -> a -> a1 -> e
```

## Before you begin

- Ask: **what exactly, since when, who else, what was changed?** Have them send the exact message, the time and the number of the record.
- Try it yourself with a comparable account, not as an administrator.
- Look first, change later. Only one thing at a time, and write it down.

## Sign-in

| What you see | Look at | Solution |
|---|---|---|
| Nobody can sign in | Does the sign-in page open? Also from a phone, without the company network? | No: Now Support. Yes: check single sign-on |
| Error after single sign-on | Certificate of the identity provider expired or changed? Clock correct? | Update the certificate: [Authentication](../../security/authentication/index.md) |
| One person | *User Administration > Users*: active, not locked, user ID the same as in the directory? | Correct it in the directory, and import again |
| Interface gets 401 | Password changed, account locked, or basic sign-in switched off | Set a new password in the password store. Don't let it keep trying |

## Something is missing

| What you see | Look at | Solution |
|---|---|---|
| Menu is missing | Role | Add the person to the right **group**, don't give the role directly |
| Records are missing | Filter of the list, then access rules | [Access Control](../../security/access-control/index.md) |
| *Rows removed by security constraints* | An access rule hides them | Often intended. Ask the owner of the data |
| Record is gone | *Rollback & Recovery > Delete Recovery* | [Restore](../../operations/backup-restore/index.md#restore-a-deleted-record), within 7 days |
| Button is missing | State of the record, role | Example: only `itil_admin` or `admin` can close an incident |

## Slow

1. Only one person? Private window, other browser, other network.
2. Only one list or page? Remove the filter and columns, set fewer rows per page.
3. Everybody? [Diagnostics](../diagnostics/index.md#slow).

## MID Server is *Down*

1. Is it still being upgraded? Then wait, and look at *MID Server Upgrade History*.
2. On the host: is the service running, is there space on the disk, is the clock right?
3. Can it reach the instance?

    ```bash
    curl -sS -o /dev/null -w '%{http_code}\n' https://<instance>.service-now.com/
    ```

    Certificate error? A proxy probably opens the connection. **Never switch off the check.**

4. In `agent/logs/agent0.log.0`, look for *User cannot be authenticated or is missing the proper roles*. Then it's the password or role of the MID Server user.
5. Save the log, then restart once.

More: [Diagnostics](../diagnostics/index.md#mid-server).

## Email

| What you see | Look at |
|---|---|
| No emails at all | *Email Diagnostics*: is sending switched on? On test instances it's often off on purpose |
| One person gets none | Their address, their notification settings, then *System Logs > Bounce Email Addresses* |
| One notification is missing | *System Notification > Email > Notifications*: active, condition met? The person who made the change usually gets none |
| Replies don't reach the ticket | *System Logs > Emails*, then the inbound actions |

## Jobs and imports

| What you see | Look at | Solution |
|---|---|---|
| Import didn't run | *Scheduled Jobs Dashboard* | [Scheduled jobs](../../operations/health-checks/index.md#scheduled-jobs) |
| Import has errors | Rows with errors in the import set | Correct the data at the source |
| Duplicates | *Coalesce* in the transform map | Choose a field that's really unique. Then clean up, first on test |
| Discovery finds nothing | Status of the run, then its log | Port, password or address range |

## Processes

| What you see | Look at |
|---|---|
| Ticket has no group | Assignment rules, category, CI |
| Change is stuck | Open approvals, empty mandatory fields. With the API, `nextstates` shows [what's missing](../../operations/procedures/index.md#change-states). **Don't force the state** |
| Approver is on vacation | Set up a delegate. Nobody approves in someone else's name |
| Flow has stopped | The execution details of the run, and the error there |

## Is it solved?

- [ ] The person affected has confirmed it, not only you
- [ ] The cause is known. If not: open a [problem](../../operations/procedures/index.md#create-a-problem)
- [ ] Debug settings are switched off again
- [ ] The solution is in the ticket, so that the next person finds it

## Sources

- [MID Server user and connection](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/mid-server-connectivity-issues.html)
- [Email diagnostics](https://www.servicenow.com/docs/r/platform-administration/r_MailDiagnostics.html)
- [Resolve and close an incident](https://www.servicenow.com/docs/r/it-service-management/incident-management/resolve-and-close-an-incident.html)

## See also

- [ServiceNow — Diagnostics](../diagnostics/index.md)
- [ServiceNow — Known Issues](../known-issues.md)
- [ServiceNow — Health Checks](../../operations/health-checks/index.md)
