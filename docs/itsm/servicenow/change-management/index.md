---
tags:
  - servicenow
description: "ServiceNow change management: normal, standard and emergency changes, who approves them, and the page for each step."
---
# ServiceNow — Change Management

<div class="kb-summary">
Plan, approve, make and close a change.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

## Which kind of change?

| Kind | When | Approval |
|---|---|---|
| **Standard** | Small, often done, always the same | Once, for the template |
| **Normal** | Everything else | Before every change |
| **Emergency** | Waiting does more damage than the change | Faster and by fewer people, but **still needed** |

"I forgot to plan it" isn't an emergency.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
w: "Write"
a: "Approve"
d: "Make the change"
t: "Test it"
b: "Go back"
c: "Close"
w -> a -> d -> t
t -> c: "works"
t -> b: "doesn't work"
b -> c
```

## Prepare

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="change-request/">
  <strong>Change Request</strong>
  <span>What belongs in the form.</span>
</a>

<a class="kb-card" href="risk/">
  <strong>Risk Assessment</strong>
  <span>How dangerous is it?</span>
</a>

<a class="kb-card" href="backout-plan/">
  <strong>Backout Plan</strong>
  <span>The way back, and when to take it.</span>
</a>

<a class="kb-card" href="change-approval/">
  <strong>Change Approval</strong>
  <span>Who decides.</span>
</a>

<a class="kb-card" href="change-communication/">
  <strong>Change Communication</strong>
  <span>Who needs to know, and when.</span>
</a>

<a class="kb-card" href="release-management/">
  <strong>Release Management</strong>
  <span>Several changes that belong together.</span>
</a>

</div>

## Do it and finish

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="deployment-procedure/">
  <strong>Deployment Procedure</strong>
  <span>Step by step, with points to stop.</span>
</a>

<a class="kb-card" href="change-validation/">
  <strong>Change Validation</strong>
  <span>Does it really work?</span>
</a>

<a class="kb-card" href="closeout/">
  <strong>Change Closeout</strong>
  <span>Write down the result.</span>
</a>

<a class="kb-card" href="procedures/">
  <strong>Procedures</strong>
  <span>Every task in ServiceNow.</span>
</a>

</div>

## Special kinds

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="standard-changes/">
  <strong>Standard Changes</strong>
  <span>Approved once, used often.</span>
</a>

<a class="kb-card" href="emergency-changes/">
  <strong>Emergency Changes</strong>
  <span>What counts as an emergency.</span>
</a>

<a class="kb-card" href="emergency-change/">
  <strong>Emergency Change Procedure</strong>
  <span>The first 30 minutes.</span>
</a>

</div>
