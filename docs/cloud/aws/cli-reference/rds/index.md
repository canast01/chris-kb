---
tags:
  - aws
description: "AWS CLI for RDS and Aurora: status, events, parameter groups, read replicas, failover, logs, and monitoring."
---
# RDS with the AWS CLI

<div class="kb-summary">
Commands with `db-instance` are for RDS, and those with `db-cluster` for Aurora. Always look for changes that are waiting before you use `--apply-immediately`.

*Applies to: AWS CLI v2 · Amazon RDS · Amazon Aurora*
</div>

```d2
direction: right

w: "Primary database"
s: "Standby in another zone\nnot readable"
r: "Read replica\na bit behind"
b: "Snapshots"

w -> s: "Multi-AZ, immediately"
w -> r: "later"
w -> b: "every day"
s -> w: "takes over"
```

## Look

```bash
aws rds describe-db-instances --query 'DBInstances[].[DBInstanceIdentifier,DBInstanceStatus,Engine,EngineVersion,DBInstanceClass,MultiAZ]' --output table
aws rds describe-events --source-type db-instance --source-identifier <name> --duration 1440 --query 'Events[].[Date,Message]' --output table
aws rds describe-pending-maintenance-actions
```

`--duration` is in minutes. Events are kept for 14 days.

## Parameter groups

The default group can't be changed. Create your own one for the right version:

```bash
aws rds create-db-parameter-group --db-parameter-group-name shop-pg17 --db-parameter-group-family postgres17 --description "Shop"
aws rds modify-db-parameter-group --db-parameter-group-name shop-pg17 \
  --parameters ParameterName=log_min_duration_statement,ParameterValue=1000,ApplyMethod=immediate
aws rds describe-db-parameters --db-parameter-group-name shop-pg17 --source user --query 'Parameters[].[ParameterName,ParameterValue,ApplyType]' --output table

aws rds modify-db-instance --db-instance-identifier <name> --db-parameter-group-name shop-pg17
aws rds describe-db-instances --db-instance-identifier <name> --query 'DBInstances[].DBParameterGroups'
```

`static` parameters, and a **new group**, only work after a restart. Until then, the status is `pending-reboot`.

## Subnet group

```bash
aws rds create-db-subnet-group --db-subnet-group-name shop-db --db-subnet-group-description "Private subnets" --subnet-ids <subnet-a> <subnet-b>
```

It needs subnets in at least two zones.

## Read replica

```bash
aws rds create-db-instance-read-replica --db-instance-identifier shop-read --source-db-instance-identifier shop
```

For another Region, run it in the target Region, with the full ARN of the source and `--source-region`. `promote-read-replica` makes it an independent database. **You can't undo that.** Look at the metric `ReplicaLag` before.

## Failover

```bash
# RDS with Multi-AZ: a restart with failover, as a test
aws rds reboot-db-instance --db-instance-identifier <name> --force-failover

# Aurora: a reader takes over
aws rds failover-db-cluster --db-cluster-identifier <cluster> --target-db-instance-identifier <reader>
```

All connections are cut. Do it in a maintenance window.

## Logs

```bash
aws rds describe-db-log-files --db-instance-identifier <name> --query 'sort_by(DescribeDBLogFiles,&LastWritten)[-5:].[LogFileName,Size]' --output table
aws rds download-db-log-file-portion --db-instance-identifier <name> --log-file-name <file> --starting-token 0 --output text > db.log

# Send them to CloudWatch, so they aren't lost
aws rds modify-db-instance --db-instance-identifier <name> --cloudwatch-logs-export-configuration EnableLogTypes=postgresql
```

## Messages about events

```bash
aws rds create-event-subscription --subscription-name db-problems --sns-topic-arn <topic-arn> \
  --source-type db-instance --event-categories failure failover "low storage" --enabled
```

## Errors

| Message | Meaning |
|---|---|
| `InvalidDBInstanceState` | Another change is still running |
| `DBSubnetGroupDoesNotCoverEnoughAZs` | Subnets in only one zone |
| `StorageQuotaExceeded`, `InstanceQuotaExceeded` | Quota of the account |
| `InvalidParameterCombination` on a version | This upgrade isn't possible directly. See `describe-db-engine-versions` |

## Sources

- [aws rds](https://docs.aws.amazon.com/cli/latest/reference/rds/)
- [Parameter groups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithParamGroups.html)

## See also

- [Restore a database](../../operations/backup-restore/index.md#database)
- [Upgrades](../../operations/install-upgrade/index.md#rds-and-aurora)
