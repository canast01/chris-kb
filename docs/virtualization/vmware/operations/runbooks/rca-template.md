---
tags:
  - operations
description: "Template for a root cause analysis after a virtualization incident, with an example of each part."
---
# RCA Template

<div class="kb-summary">
Copy this after an incident. It answers: what happened, why, and how do we stop it from happening again?

*Applies to: Any virtualization incident*
</div>

```d2
direction: right

w: "What happened?\ntimeline"
y: "Why?\nask again and again"
r: "Root cause"
f: "Actions\nowner and date"
c: "Check that\nthey worked"

w -> y -> r -> f -> c
```

## Before you begin

- **The service is stable.** Review afterwards, not during the incident
- **Collect the facts first:** [Evidence Collection](evidence-collection.md)
- **Look for causes, not for somebody to blame.** "Someone made a mistake" isn't a root cause. Why was the mistake possible?
- **No passwords or customer data** in the document

## The template

```text
ROOT CAUSE ANALYSIS

Title:            <one line>
Ticket / case:    <numbers>
Author, date:     <name, date>
Status:           Draft | Reviewed | Closed

SUMMARY (3 sentences: what broke, for whom, why)

IMPACT
  Start - end:         <date, time, time zone>
  Affected:            <users, services, VMs, hosts>
  Data lost:           yes / no, <what>

TIMELINE
  HH:MM  First sign of the problem
  HH:MM  Somebody noticed (how?)
  HH:MM  Work started
  HH:MM  Cause found
  HH:MM  Fix applied
  HH:MM  Users confirmed that it works

ROOT CAUSE
  What failed:         <component>
  Why it failed:       <reason, with evidence>
  Why it hurt so much: <missing redundancy, alarm, test...>
  Proven or likely?    <say it honestly>

WHAT WENT WELL / WHAT WENT BADLY

FIX
  Short-term:          <what brought the service back>
  Long-term:           <what removes the cause>

ACTIONS
  <action>  |  owner  |  due date  |  status

EVIDENCE
  <links to logs, screenshots, events, support case>
```

## Example: ask "why" until it helps

| Question | Answer |
|---|---|
| Why did the VMs stop? | The datastore was full |
| Why was it full? | A snapshot had grown for three weeks |
| Why was it still there? | Nobody removed it after a change |
| Why did nobody notice? | There's no snapshot report and no alarm |
| **Actions** | Weekly [snapshot list](snapshot-cleanup.md), alarm on free space, "remove snapshot" in the change template |

## Verify

- [ ] Every statement about the cause has evidence, or is marked as *likely*
- [ ] Every action has **one** owner and a date
- [ ] The people involved have read it
- [ ] Someone checks later that the actions are done, and that they work

## See also

- [Incident Response](incident-response.md)
- [Evidence Collection](evidence-collection.md)
- [Runbooks](index.md)
