---
tags:
  - aws
description: "AWS Patch Manager: baselines, patch policies, scan and install by hand, compliance reports, and why a patched server still shows missing updates."
---
# AWS Patch Manager

<div class="kb-summary">
Patch Manager looks for missing updates and installs them on a schedule. A baseline decides which updates are approved. Scan daily, install weekly, and test servers go first.

*Applies to: AWS Systems Manager Patch Manager · AWS CLI v2*
</div>

```d2
direction: right

b: "Patch baseline\nwhat is approved"
p: "Patch policy\nwhen and where"
s: "Scan\nevery day"
t: "Install on test\nSunday"
r: "Install on production\na week later"
c: "Compliance report"

b -> p
p -> s -> c
p -> t -> r -> c
```

## Before you begin

Each server has to be [connected to Systems Manager](../systems-manager/index.md), and must reach its update source: Windows Update or WSUS, or the package repositories. Patch Manager doesn't deliver the packages itself.

## Baseline

The baselines from AWS are different for each system. Many approve security updates **7 days** after their release. Look at yours:

```bash
aws ssm describe-patch-baselines --filters Key=OWNER,Values=Self --output table
aws ssm get-default-patch-baseline --operating-system AMAZON_LINUX_2023
```

With your own baseline, you choose the types of updates, the waiting time, and exceptions. For urgent updates, add the name to the approved patches, so nobody has to wait.

## Schedule

| Way | For |
|---|---|
| **Patch policy** (Quick Setup) | Recommended. One setting for many accounts and Regions |
| Maintenance window | A fixed time with more steps before and after |
| **Patch now** | One time, urgent |

The defaults of a patch policy are a scan every day at 01:00 UTC, and an installation on Sunday at 02:00 UTC. Without **Reboot if needed**, new kernels only become active after the next restart.

Don't use several ways for the same servers. The last scan overwrites the result of the others, and with different baselines the report changes for no visible reason.

## By hand

```bash
# Only look
aws ssm send-command --document-name AWS-RunPatchBaseline --targets Key=tag:environment,Values=test \
  --parameters Operation=Scan

# Install, restart if needed, and stop at the first error
aws ssm send-command --document-name AWS-RunPatchBaseline --targets Key=tag:environment,Values=test \
  --parameters Operation=Install,RebootOption=RebootIfNeeded --max-concurrency 25% --max-errors 1
```

!!! warning "This can restart servers"
    Members of a cluster must not restart at the same time. Give them different tags or times. Make a snapshot before large updates.

`AWS-RunPatchBaselineWithHooks` can run your own scripts before and after, for example to take a server out of the load balancer.

## Results

```bash
aws ssm describe-instance-patch-states --instance-ids <instance-id> \
  --query 'InstancePatchStates[].[InstanceId,OperationEndTime,InstalledCount,MissingCount,FailedCount,InstalledPendingRebootCount]' --output table

aws ssm describe-instance-patches --instance-id <instance-id> --filters Key=State,Values=Missing,Failed \
  --query 'Patches[].[Title,Severity,State]' --output table
```

A server that isn't connected **doesn't appear as missing patches**. So also compare the number of servers in the report with the number in EC2.

## Problems

| What you see | Cause |
|---|---|
| Installed, but still not compliant | A restart is pending |
| Updates missing in the report | Not approved yet, or outside the baseline |
| Failed on Linux | Repository can't be reached, disk full, or another package process is running |
| Failed on Windows | Look at the output of the command, and the Windows Update log |
| Nothing happens | The server isn't connected, or the tag is wrong |

The log on Linux is in `/var/log/amazon/ssm/`.

For Auto Scaling groups, don't patch the running servers. Build a [new image](../amis/index.md) and replace them.

## Sources

- [Patch policies](https://docs.aws.amazon.com/systems-manager/latest/userguide/patch-manager-policies.html)
- [Set up a patch policy](https://docs.aws.amazon.com/systems-manager/latest/userguide/quick-setup-patch-manager.html)
- [AWS-RunPatchBaseline](https://docs.aws.amazon.com/systems-manager/latest/userguide/patch-manager-aws-runpatchbaseline.html)

## See also

- [Systems Manager](../systems-manager/index.md)
- [Inspector](../../security/inspector/index.md)
