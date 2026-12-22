---
title: AWS
tags:
  - aws
description: "Amazon Web Services for administrators: networks, servers, storage, access, security, monitoring, costs and backups, with commands and help for problems."
---

# AWS

<div class="kb-summary">
How to run AWS day to day: build networks and servers, control access, find problems, keep data safe and costs low.

*Applies to: AWS · Amazon EVS*
</div>

```d2
direction: down

g: "Organization: accounts, limits, costs"
i: "Identity: who may do what?"
n: "Network" {
  c: "Compute\nEC2, Lambda"
  s: "Storage\nEBS, S3, EFS, FSx"
  c -> s
}
w: "Watch\nCloudWatch, CloudTrail, GuardDuty"
b: "Backup\nin another account"

g -> i -> n
n -> w: "metrics, logs"
n.s -> b: "copies"
```

## Something is wrong

| Problem | Start here |
|---|---|
| Can't reach a server | [Networking](networking/index.md#a-connection-fails) |
| "Access Denied" | [IAM policies](identity/iam-policies/index.md#access-denied) |
| Website shows 502, 503 or 504 | [Load balancer](networking/elastic-load-balancer/index.md#error-numbers-alb) |
| Who changed or deleted it? | [CloudTrail](monitoring/cloudtrail/index.md#who-was-it) |
| Is it a problem at AWS? | [AWS Health](monitoring/aws-health/index.md) |
| An access key was published | [Access keys](identity/access-keys/index.md#a-key-was-published) |
| The bill is much higher | [Cost Explorer](cost/cost-explorer/index.md#why-did-it-go-up) |

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="architecture/"><strong>Architecture</strong><span>How it works, ports and design.</span></a>
<a class="kb-card" href="deploy/"><strong>Deploy</strong><span>From a new account to the first system.</span></a>
<a class="kb-card" href="governance/"><strong>Governance</strong><span>Accounts, limits, rules and tags.</span></a>
<a class="kb-card" href="identity/"><strong>Identity</strong><span>Roles, policies and access keys.</span></a>
<a class="kb-card" href="networking/"><strong>Networking</strong><span>VPC, routes, firewalls, DNS and load balancers.</span></a>
<a class="kb-card" href="compute/"><strong>Compute</strong><span>EC2, Auto Scaling, Lambda and patches.</span></a>
<a class="kb-card" href="storage/"><strong>Storage</strong><span>S3, EBS, EFS and FSx.</span></a>
<a class="kb-card" href="backup/"><strong>Backup</strong><span>Plans, vaults and restore tests.</span></a>
<a class="kb-card" href="security/"><strong>Security</strong><span>Keys, certificates and finding attacks.</span></a>
<a class="kb-card" href="monitoring/"><strong>Monitoring</strong><span>Metrics, logs, alarms and events.</span></a>
<a class="kb-card" href="cost/"><strong>Cost</strong><span>See, assign and lower the costs.</span></a>
<a class="kb-card" href="operations/"><strong>Operations</strong><span>Daily checks and procedures.</span></a>
<a class="kb-card" href="cli-reference/"><strong>CLI reference</strong><span>Commands for each service.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Common problems and diagnostics.</span></a>
<a class="kb-card" href="evs/"><strong>Amazon EVS</strong><span>VMware Cloud Foundation in your own VPC.</span></a>
<a class="kb-card" href="../../certifications/aws/"><strong>Certifications</strong><span>Notes for AWS exams.</span></a>
</div>
