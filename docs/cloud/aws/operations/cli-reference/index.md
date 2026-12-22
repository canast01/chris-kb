---
tags:
  - aws
  - operations
description: "The AWS commands you need most often in daily work, on one page, with links to the detailed pages."
---
# AWS: Daily Commands

<div class="kb-summary">
One page with the commands for a normal day. More commands for each service, with explanations, are in the [CLI reference](../../cli-reference/index.md).

*Applies to: AWS CLI v2*
</div>

```d2
direction: right

w: "Who and where?"
a: "Alarms"
s: "Servers"
d: "Databases"
l: "Logs"

w -> a
a -> s
a -> d
s -> l
d -> l
```

## Before you begin

Sign in, and check the account and the Region:

```bash
aws sso login --profile prod; export AWS_PROFILE=prod AWS_REGION=eu-west-1 AWS_PAGER=""
aws sts get-caller-identity
```

## Look

```bash
# Red alarms
aws cloudwatch describe-alarms --state-value ALARM --query 'MetricAlarms[].[AlarmName,StateReason]' --output table

# Servers with their names
aws ec2 describe-instances --query 'Reservations[].Instances[].[InstanceId,State.Name,InstanceType,PrivateIpAddress,Tags[?Key==`Name`]|[0].Value]' --output table

# Databases
aws rds describe-db-instances --query 'DBInstances[].[DBInstanceIdentifier,DBInstanceStatus,Engine,EngineVersion]' --output table

# Failed backups of the last day are on the page "Backup jobs"
# Targets of a load balancer
aws elbv2 describe-target-health --target-group-arn <arn> --query 'TargetHealthDescriptions[].[Target.Id,TargetHealth.State,TargetHealth.Description]' --output table

# Log
aws logs tail /app/shop --since 30m --follow
```

## Do

```bash
aws ssm start-session --target <instance-id>                         # log in without SSH
aws ec2 create-snapshots --instance-specification InstanceId=<instance-id> --description "before change"
aws rds create-db-snapshot --db-instance-identifier <name> --db-snapshot-identifier <name>-before-change
aws eks update-kubeconfig --name <cluster>                           # then kubectl works
aws autoscaling start-instance-refresh --auto-scaling-group-name <group>   # replace servers one after the other
```

## Verify

After each change, run the first command again. No new alarm for 15 minutes is a good sign.

## See also

- [CLI reference](../../cli-reference/index.md)
- [Health checks](../health-checks/index.md)
- [Backup jobs](../../backup/backup-jobs/index.md)
