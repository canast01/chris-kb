---
tags:
  - servicenow
  - operations
description: "ServiceNow health checks: MID Servers, scheduled jobs, email, imports, ECC queue, slow transactions and logs, with what to do for each finding."
---
# ServiceNow — Health Checks

<div class="kb-summary">
Ten minutes a day. The aim is to notice what fails silently: imports, emails, jobs and MID Servers.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

a: "Can users\nsign in?"
m: "MID Servers"
j: "Jobs and\nimports"
e: "Email"
l: "Errors and\nslow pages"
o: "Write it down,\nopen a ticket"

a -> m -> j -> e -> l -> o
```

## Before you begin

- You need the role `admin`, or a role that can read these pages.
- All checks **only read**. Don't repair anything along the way: open a ticket first.
- You only recognize unusual values if you know the usual ones. For two weeks, write down the figures at the same time each day.

## Run This Routine

| # | Look at | Good | If not |
|---|---|---|---|
| 1 | Sign in like a user, in a private window | Works, as fast as usual | [Common Issues](../../troubleshooting/common-issues/index.md) |
| 2 | *MID Server > Servers* | Each *Up* and *Validated: Yes* | [MID Server](#mid-server) |
| 3 | *System Diagnostics > System Events and Job Monitoring > Scheduled Jobs Dashboard* | No *Stuck Jobs*, no *Permanent Error Jobs* | [Jobs](#scheduled-jobs) |
| 4 | *System Import Sets > Import Sets*, since yesterday | Each expected import is there and processed | [Imports](#imports) |
| 5 | *System Diagnostics > Email Diagnostics* | Sending and receiving operational, queue isn't growing | [Email](#email) |
| 6 | *ECC > Queue*, state *error*, since yesterday | None, or known ones | [ECC queue](#ecc-queue) |
| 7 | *System Logs > Transactions*, today | Response time as usual | [Diagnostics](../../troubleshooting/diagnostics/index.md) |
| 8 | *System Logs > System Log > Errors*, today | No new kind of error | [Diagnostics](../../troubleshooting/diagnostics/index.md) |

**"Nothing there" isn't always good.** If an import didn't run at all, there's no error either. So check that what you expect is there.

## MID Server

The instance checks each MID Server every 5 minutes. If there's no answer, it becomes *Down*.

1. Open the MID Server, and look at its issues in *MID Server Issue*.
2. On its host: is the service running, is the disk full?

    ```bash
    systemctl list-units --type=service | grep -i mid     # the name was chosen at installation
    df -h
    ```

    ```powershell
    Get-Service -DisplayName "ServiceNow MID Server*" | Select-Object Name, DisplayName, Status, StartType
    Get-PSDrive -PSProvider FileSystem
    ```

3. Read `agent/logs/agent0.log.0`, **before** you restart.
4. Restart **once**, if the log shows no other cause: `./restart.sh` or `restart.bat` in the folder `agent`. Running jobs are interrupted.

*Validated* isn't *Yes*? Find out why, before you validate it: a server that you don't know must not get your passwords.

Checking automatically: [MID Server status](../scripts/index.md#mid-server-status).

## Scheduled jobs

| Card | Meaning | What to do |
|---|---|---|
| Stuck Jobs | Tied to a node that no longer exists, often after a clone | Is the job still needed? Then *recover* |
| Permanent Error Jobs | Doesn't run anymore | Find the cause, then *recover* |

**Recover can start a job straight away.** What does it do: send emails, change data? Then choose the time carefully. *Delete* removes it permanently.

Know the jobs that matter for you, and write down when they last ran: user import, closing old tickets, reports for customers, interfaces.

## Imports

- Number of rows as usual? 50 instead of 5,000 users is an error, even if the state is green.
- Look at the rows with errors, not only the total.
- User import: check that new people are there **and that people who left are deactivated**.

## Email

1. *Email Diagnostics*: is sending switched on, when was the last one sent, how many are waiting?
2. *System Logs > Emails*: look at failed ones.
3. Send a test email to yourself, and answer it if incoming email creates tickets.

## ECC queue

This is the exchange between instance and MID Servers. The state is set automatically.

1. Open an error, and read *Error string*, *Agent* and *Topic*.
2. Many from **one** MID Server: look there. Many for **one** target: password or firewall.
3. Remove the cause, and run the job again.

!!! danger "Don't set errors to *processed*"
    The old version of this page recommended that. It only hides the failure: the work still wasn't done, and the evidence is gone.

## Once a month

- [ ] Largest tables, and are they growing faster than usual?
- [ ] *System Diagnostics > Stats > Slow Queries*: anything new at the top?
- [ ] Accounts with `admin`: does everyone still need it?
- [ ] Certificates and passwords of interfaces: which ones expire next?
- [ ] Next upgrade: date known, test planned?

## Write it down

```yaml
date: 2027-01-08 08:10 UTC
checked_by: <name>
sign_in: ok
mid_servers: 3 of 3 up, validated
jobs: ok
imports: users 5,012 (yesterday 5,009), CIs MISSING -> INC0012345
email: ok, 2 waiting
ecc_errors: 4, all from srv-17, password expired -> INC0012346
response_time: 0.9 s (usual 0.8-1.1)
```

*Not checked* is a result too. Write it down instead of *ok*.

## Sources

- [MID Server heartbeat](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/r_MIDServerHeartbeat.html)
- [Scheduled Jobs dashboard](https://www.servicenow.com/docs/r/platform-administration/scheduled-jobs-dashboard.html)
- [Email diagnostics](https://www.servicenow.com/docs/r/platform-administration/r_MailDiagnostics.html)
- [ECC queue](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/ecc-queue-mid-server.html)
- [Transaction logs](https://www.servicenow.com/docs/r/platform-administration/platform-performance/c_TransactionLogResponseTimes.html)

## See also

- [ServiceNow — Scripts](../scripts/index.md)
- [ServiceNow — Diagnostics](../../troubleshooting/diagnostics/index.md)
