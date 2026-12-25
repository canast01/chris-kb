---
tags:
  - servicenow
  - templates
  - incident-management
description: "ServiceNow incident templates: create one, states and hold reasons, and texts to copy for server down, slow application, sign-in, storage, backup and security."
---
# ServiceNow — Incident Templates

<div class="kb-summary">
With a good template, the first message already contains what the next person needs. That often saves an hour.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

n: "New"
p: "In Progress"
h: "On Hold"
r: "Resolved"
c: "Closed"

n -> p
p -> h: "waiting"
h -> p
p -> r -> c
r -> p: "reopened"
```

## Create a template

Role: `admin` for templates for everybody.

1. **System Definition** → **Templates** → **New**.
2. Table: **Incident**.
3. Visible for: **Global** for all, or a **Group**. If all are empty, only you can see it.
4. Under **Template**, set fields such as category, assignment group and description.

Use it at the incident: form menu → **Templates**. *Impact* and *Urgency* belong in the template only if they're always the same. ServiceNow calculates the priority from both.

## Text for each incident

```text
What doesn't work:   <service, what the user sees, exact error text>
Since when:          <date, time, time zone>
Who:                 <one, some, all; which place>
What still works:    <helps to narrow it down>
Last change:         <CHG number, or "none known">
Already tried:       <what, with result>
```

## Server doesn't respond

```text
Server:              <name>, role <role>
Ping / console:      <yes/no> / <picture attached>
Monitoring since:    <time>
VM or hardware:      <host, other VMs on it affected?>
Service behind it:   <name>, second server runs: <yes/no>
```

## Application is slow

```text
Application:         <name>, page or function <which>
Normal / now:        <2 s / 30 s>
Always or at times:  <when>
Who:                 <all, one office, only VPN>
```

## Sign-in fails

```text
User:                <name>. NEVER write a password here
System:              <name>
Error text or code:  <exact>
Works elsewhere:     <other system, other device>
Password changed:    <yes/no, when>
```

## Storage is full or slow

```text
System / volume:     <name>
Used / growth:       <95 %> / <per day>
Which servers:       <list>
Snapshots:           <old ones there?>
```

## Backup failed

```text
Job / server:        <name>
Last GOOD backup:    <date>   <- the most important line
Error text:          <exact>
Failed how often:    <number of nights>
```

## Suspicion of an attack

```text
What was noticed:    <mail, encrypted files, unknown sign-in>
Device:              <name>. Don't switch it off; disconnect it from the network
Clicked or typed in: <what, when>
```

**Call the security team at once.** Don't wait for the ticket. Restrict who can see it: not everybody should be able to read details of an attack.

## On hold

| Reason | Then |
|---|---|
| Awaiting Caller | You must write a comment. When the caller answers, it goes back to *In Progress* by itself |
| Awaiting Change | Connect the change |
| Awaiting Problem | Connect the problem |
| Awaiting Vendor | Write the case number of the vendor in the work notes |

*On Hold* isn't a place for work you don't want to do. Look through the list each week.

## Resolve

Write the **cause and the fix**, not *done*. The next person with this error will search for it. Resolved incidents are closed automatically, as standard after 7 days; until then the caller can reopen them.

## Sources

- [Create a template](https://www.servicenow.com/docs/r/it-service-management/incident-management/t_CreateAnIncidentTemplate.html)
- [States](https://www.servicenow.com/docs/r/it-service-management/incident-management/c_IncidentManagementStateModel.html)
- [Automatic closing](https://www.servicenow.com/docs/r/it-service-management/incident-management/configure-incident-auto-close.html)
- [Reopen](https://www.servicenow.com/docs/r/it-service-management/incident-management/reopening-incident.html)

## See also

- [Incident Triage](../../incident-management/triage/index.md)
- [Root Cause Analysis Template](../rca-template/index.md)
