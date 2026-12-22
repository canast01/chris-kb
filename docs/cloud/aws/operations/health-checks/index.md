---
tags:
  - aws
  - operations
  - health-check
description: "A daily health check for AWS that takes five minutes: events, alarms, servers, targets, databases, backups, and security findings."
---
# AWS: Health Checks

<div class="kb-summary">
A check of five minutes for the start of the day. Each command shows **only problems**. An empty answer is good, an error message isn't.

*Applies to: AWS CLI v2*
</div>

```d2
direction: right

a: "AWS itself\nHealth events"
b: "Alarms"
c: "Servers, targets,\ndatabases"
d: "Backups"
e: "Security"
o: "Good, or a ticket"

a -> b -> c -> d -> e -> o
```

## Before you begin

- Check account and Region with `aws sts get-caller-identity`.
- Run it for each Region that you use. The [scripts page](../scripts/index.md) does all this in one step.

## Run This Routine

**1. Events at AWS.** The API needs Business Support+ or higher. Without it, look at the Health Dashboard in the console:

```bash
aws health describe-events --region us-east-1 --filter eventStatusCodes=open,upcoming \
  --query 'events[].[service,region,eventTypeCode,startTime]' --output table
```

**2. Red alarms:**

```bash
aws cloudwatch describe-alarms --state-value ALARM --query 'MetricAlarms[].[AlarmName,StateUpdatedTimestamp,StateReason]' --output table
```

**3. Servers with a failed check:**

```bash
aws ec2 describe-instance-status --query 'InstanceStatuses[?InstanceStatus.Status==`impaired`||SystemStatus.Status==`impaired`||AttachedEbsStatus.Status==`impaired`].[InstanceId,SystemStatus.Status,InstanceStatus.Status,AttachedEbsStatus.Status]' --output table
```

**4. Targets that aren't healthy, in all groups:**

```bash
aws elbv2 describe-target-groups --query 'TargetGroups[].TargetGroupArn' --output text | tr '\t' '\n' | while read T; do
  aws elbv2 describe-target-health --target-group-arn "$T" \
    --query "TargetHealthDescriptions[?TargetHealth.State!='healthy'].['$T',Target.Id,TargetHealth.State,TargetHealth.Reason]" --output text
done
```

`unused` means that the group isn't connected to a load balancer.

**5. Databases that aren't available:**

```bash
aws rds describe-db-instances --query 'DBInstances[?DBInstanceStatus!=`available`].[DBInstanceIdentifier,DBInstanceStatus]' --output table
```

**6. Failed backups since yesterday:**

```bash
# Linux: SINCE=$(date -u -d yesterday +%FT%TZ)     macOS: SINCE=$(date -u -v-1d +%FT%TZ)
aws backup list-backup-jobs --by-created-after "$SINCE" \
  --query 'BackupJobs[?State!=`COMPLETED`&&State!=`RUNNING`&&State!=`CREATED`].[ResourceType,ResourceArn,State,StatusMessage]' --output table
```

**7. Serious security findings:** see [GuardDuty](../../security/guardduty/index.md#severity) and [Security Hub](../../security/security-hub/index.md#the-most-important-findings).

## What to do

| Result | Next step |
|---|---|
| System check `impaired` | Hardware at AWS. Stop and start the server, if it's allowed |
| Instance check `impaired` | Console output, see [EC2](../../compute/ec2/index.md) |
| EBS check `impaired` | Volume or connection to it. Look at AWS Health, and restore from a snapshot if necessary |
| Targets `unhealthy` | [Load balancer](../../networking/elastic-load-balancer/index.md) |
| Database `storage-full` | Make the storage larger at once |
| Backup failed | [Backup jobs](../../backup/backup-jobs/index.md) |

## Once a week

```bash
# Certificates that end within 30 days, for each load balancer Region
aws acm list-certificates --includes keyTypes=RSA_2048,RSA_3072,RSA_4096,EC_prime256v1,EC_secp384r1 \
  --query 'sort_by(CertificateSummaryList,&NotAfter)[:10].[DomainName,NotAfter,Type,InUse]' --output table

# VPN tunnels: both should be UP
aws ec2 describe-vpn-connections --query 'VpnConnections[].[VpnConnectionId,VgwTelemetry[].Status]' --output text

# Maintenance that AWS plans for databases
aws rds describe-pending-maintenance-actions --query 'PendingMaintenanceActions[].[ResourceIdentifier,PendingMaintenanceActionDetails[].[Action,CurrentApplyDate]]'
```

Also look at the [costs](../../cost/cost-anomaly-detection/index.md) and at [old access keys](../scripts/index.md#old-access-keys).

## Better: let AWS tell you

Everything that you find here twice should become an [alarm](../../monitoring/cloudwatch-alarms/index.md) or an [EventBridge rule](../../monitoring/eventbridge/index.md). Then this check only confirms that the alarms work.

## Verify

- All commands were really executed. No `AccessDenied`, no expired session.
- Each problem has a ticket with an owner.

## Sources

- [Status checks](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html)
- [Target health](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
- [AWS Health API](https://docs.aws.amazon.com/health/latest/ug/health-api.html)

## See also

- [Scripts](../scripts/index.md)
- [Common problems](../../troubleshooting/common-issues/index.md)
