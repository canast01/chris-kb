---
tags:
  - aws
description: "AWS compute in plain words: when to use EC2, containers or Lambda, and how images, scaling, patching and recovery fit together."
---
# AWS Compute

<div class="kb-summary">
EC2 gives you virtual machines, Lambda runs short pieces of code, and ECS or EKS run containers. The pages here cover the daily work: images, scaling, access, patches and recovery.

*Applies to: AWS*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="ec2/"><strong>EC2</strong><span>Instance types, prices, access and problems.</span></a>
<a class="kb-card" href="auto-scaling/"><strong>Auto Scaling</strong><span>Replace broken servers and follow the load.</span></a>
<a class="kb-card" href="lambda/"><strong>Lambda</strong><span>Limits, errors, runtimes and concurrency.</span></a>
<a class="kb-card" href="systems-manager/"><strong>Systems Manager</strong><span>Access without SSH, and commands on many servers.</span></a>
<a class="kb-card" href="amis/"><strong>AMIs</strong><span>Build, share and retire images.</span></a>
<a class="kb-card" href="patch-manager/"><strong>Patch Manager</strong><span>Baselines, schedules and reports.</span></a>
<a class="kb-card" href="instance-recovery/"><strong>Instance recovery</strong><span>Failed status checks and what to do.</span></a>
</div>

## In one picture

```d2
direction: right

q: "What do you run?"
l: "Lambda\nup to 30 minutes per run"
c: "Containers\nECS or EKS, with Fargate or EC2"
e: "EC2"
a: "Auto Scaling\nseveral identical servers"
s: "Systems Manager\naccess, patches, commands"

q -> l: "short code\nstarted by events"
q -> c: "app in a container"
q -> e: "full operating system"
e -> a
e -> s
```

