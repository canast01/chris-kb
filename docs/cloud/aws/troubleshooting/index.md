---
tags:
  - aws
  - troubleshooting
search:
  boost: 1.5
description: "Find the cause of a problem in AWS: where to start, common problems, commands for each service, and how to open a support case."
---
# AWS Troubleshooting

<div class="kb-summary">
Begin with three questions: Is it a problem at AWS? What was changed? Does it affect one system or many?

*Applies to: AWS*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="common-issues/"><strong>Common problems</strong><span>What you see, the cause and the solution.</span></a>
<a class="kb-card" href="diagnostics/"><strong>Diagnostics</strong><span>Commands for each service, step by step.</span></a>
<a class="kb-card" href="known-issues/"><strong>Error messages</strong><span>What the messages of AWS mean.</span></a>
<a class="kb-card" href="escalation/"><strong>Support case</strong><span>Plans, severity and what to send.</span></a>
</div>

## In one picture

```d2
direction: down

h: "Does AWS Health show a problem?" {shape: diamond}
c: "Was something changed?" {shape: diamond}
n: "What's the message?" {shape: diamond}
w: "Follow the event,\nuse another zone"
u: "Undo the change"
t: "Timeout:\nnetwork"
a: "Access Denied:\nrights"
l: "Limit or throttling:\nquota"
e: "5xx or crash:\nlogs of the application"

h -> w: "yes"
h -> c: "no"
c -> u: "yes"
c -> n: "no"
n -> t
n -> a
n -> l
n -> e
```

