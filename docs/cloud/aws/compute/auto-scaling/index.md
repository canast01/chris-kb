---
tags:
  - aws
description: "EC2 Auto Scaling: launch templates, health checks, target tracking, instance refresh for updates, and why instances are replaced again and again."
---
# AWS Auto Scaling

<div class="kb-summary">
An Auto Scaling group keeps a certain number of identical servers running. It replaces broken ones and adds more under load. Nothing important may be stored on these servers.

*Applies to: Amazon EC2 Auto Scaling · AWS CLI v2*
</div>

```d2
direction: right

lt: "Launch template\nAMI, type, role"
asg: "Auto Scaling group\nmin 2, desired 3, max 6"
a: "Server in zone a"
b: "Server in zone b"
c: "Server in zone c"
lb: "Load balancer"
p: "Target: CPU 50 %"

lt -> asg
p -> asg: "changes desired"
asg -> a
asg -> b
asg -> c
lb -> a
lb -> b
lb -> c
```

## Look at a group

```bash
aws autoscaling describe-auto-scaling-groups --query 'AutoScalingGroups[].[AutoScalingGroupName,MinSize,DesiredCapacity,MaxSize,HealthCheckType,HealthCheckGracePeriod]' --output table

# What happened, and why? This is the most useful command
aws autoscaling describe-scaling-activities --auto-scaling-group-name <group> --max-items 10 \
  --query 'Activities[].[StartTime,StatusCode,Description,Cause]' --output table
```

If `DesiredCapacity` equals `MaxSize`, the group can't grow any more. Set an alarm for this.

## Health checks

| Type | Replaces a server if |
|---|---|
| `EC2` (always on) | The instance isn't running, or a status check fails |
| `ELB` | The load balancer can't reach the application either |

Behind a load balancer, turn on `ELB`. Otherwise a server with a crashed application stays.

The **grace period** gives a new server time to start. In the console, the default is 300 seconds, but with the CLI or an SDK it's **0**. So always set it:

```bash
aws autoscaling update-auto-scaling-group --auto-scaling-group-name <group> \
  --health-check-type ELB --health-check-grace-period 300
```

!!! warning "Don't stop a server in a group"
    A stopped instance counts as broken and is replaced, even in the grace period. For repairs, use standby: `aws autoscaling enter-standby --instance-ids <instance-id> --auto-scaling-group-name <group> --should-decrement-desired-capacity`.

## Follow the load

Target tracking works like a thermostat, and is enough for most applications:

```bash
aws autoscaling put-scaling-policy --auto-scaling-group-name <group> --policy-name cpu50 \
  --policy-type TargetTrackingScaling \
  --target-tracking-configuration '{"PredefinedMetricSpecification":{"PredefinedMetricType":"ASGAverageCPUUtilization"},"TargetValue":50}'
```

- For web servers, `ALBRequestCountPerTarget` is often better than the CPU.
- For known times, such as Monday at 8, add a scheduled action.
- Set the **default instance warmup**, so the load of servers that are still starting isn't counted.

## Roll out a new image

1. Create a new version of the launch template with the new AMI.
2. Start an instance refresh. It replaces the servers step by step:

```bash
aws autoscaling start-instance-refresh --auto-scaling-group-name <group> \
  --desired-configuration '{"LaunchTemplate":{"LaunchTemplateName":"<template>","Version":"<number>"}}' \
  --preferences '{"MinHealthyPercentage":90,"InstanceWarmup":300,"AutoRollback":true}'

aws autoscaling describe-instance-refreshes --auto-scaling-group-name <group> \
  --query 'InstanceRefreshes[0].[Status,PercentageComplete,StatusReason]' --output text
```

`AutoRollback` only works if the group uses a fixed version number of the template, not `$Latest` or `$Default`, and an AMI ID instead of a Systems Manager parameter. Stop and go back by hand with `rollback-instance-refresh`.

If the application needs a longer setup, use a **lifecycle hook**. The server only gets into service once your script reports that it's ready.

## Servers are replaced again and again

1. Look at `Cause` in the activities.
2. `failed ELB health checks`: open the health check address on a server. Does it answer with 200? Is the port open for the load balancer?
3. Is the start slower than the grace period?
4. To examine a server calmly, stop the replacement, and **turn it on again afterwards**:

```bash
aws autoscaling suspend-processes --auto-scaling-group-name <group> --scaling-processes ReplaceUnhealthy
aws autoscaling resume-processes  --auto-scaling-group-name <group> --scaling-processes ReplaceUnhealthy
```

## No new servers

| Cause | Solution |
|---|---|
| No capacity in the zone | More zones, and several types (mixed instances policy) |
| Limit reached | Service Quotas |
| AMI or key was deleted | New version of the launch template |
| No free addresses in the subnet | Larger or additional subnets |
| Key policy | The role `AWSServiceRoleForAutoScaling` needs rights to your own KMS key |

## Sources

- [Health check grace period](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-check-grace-period.html)
- [Instance refresh](https://docs.aws.amazon.com/autoscaling/ec2/userguide/asg-instance-refresh.html)
- [Target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html)

## See also

- [AMIs](../amis/index.md)
- [Load balancer](../../networking/elastic-load-balancer/index.md)
