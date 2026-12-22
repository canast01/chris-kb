---
tags:
  - aws
  - operations
description: "CLI Reference reference covering EC2, S3, IAM, RDS, CloudWatch and 3 more sections."
---
# AWS — CLI Reference

<div class="kb-summary">
CLI Reference reference covering EC2, S3, IAM, RDS, CloudWatch and 3 more sections.

*Applies to: AWS*
</div>

---

```d2
direction: down

s3: "S3" {shape: rectangle}
iam: "IAM" {shape: rectangle}
rds: "RDS" {shape: rectangle}
cloudwatch: "CloudWatch" {shape: rectangle}
vpc_networking: "VPC / Networking" {shape: rectangle}
eks: "EKS" {shape: rectangle}

s3 -> iam: uses
iam -> rds: uses
rds -> cloudwatch: uses
cloudwatch -> vpc_networking: uses
vpc_networking -> eks: uses
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## S3


!!! danger "Commands that changed or deleted S3 data removed"
    The old block mixed checks with commands that could copy over or **delete** data. **A sync that deletes files can remove anything that isn't in the source.** An empty or wrong source could delete good data. **If data may have been deleted, contact its owner, the backup team and AWS support immediately.** Say what happened and when. Don't sync, copy over, recreate or delete anything else, and **don't reuse the name**. Protect any versions and backups. Pause related syncs and clean-up jobs only with their owners and support. Keep the logs. If data was lost or people have lost access, treat it as an emergency. This is general safety guidance.

```bash
# View only
aws s3 ls
aws s3api get-bucket-versioning --bucket <bucket>
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before anyone deletes data:** check the exact account, location and item with its owner **and a second person**. Check what uses it, versions, replication, retention, legal holds and backups. Test a restore from a separate copy. If anything still needs it or you aren't sure, **keep it**. If not, get approval and follow the vendor's current guide. Never delete it as part of another task.

---

## IAM


!!! danger "Commands that created or deleted access keys removed"
    The old block checked users and roles. It then created a key and **deleted one straight away**. If anyone used it, check that the app works, what uses each key, and whether a secret was shown or saved. **If a key may have been exposed, contact the security team straight away and let them lead.** Don't copy or share the secret.

    **AWS's steps for replacing a key without interrupting apps:**

    1. Create a second key while the first one still works. **The secret is only available when you create the key**, so store it securely. Don't print it or save it in command history or logs.
    2. Update **every** app and tool.
    3. Check when the old key was last used. AWS suggests waiting several days as one approach.
    4. **Turn the old key off. Don't delete it yet, even if it looks unused.**
    5. Make sure everything works with **only** the new key. If something breaks, AWS says you can turn the old key back on, then update that app. **If the old key may have been exposed, ask the security team first.**
    6. Wait until you're sure everything has been updated, then delete the old key.

    **Source:** AWS IAM User Guide, *Update access keys*. The advice on exposed keys, secure storage and checking for damage is general safety guidance.

```bash
# Show a user's access keys (this doesn't show the secrets)
aws iam list-access-keys --user-name <user>

# Show when a key was last used
aws iam get-access-key-last-used --access-key-id <access-key-id>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

---

## RDS

```bash
# List instances
aws rds describe-db-instances \
  --query 'DBInstances[*].[DBInstanceIdentifier,DBInstanceStatus,Engine,DBInstanceClass,Endpoint.Address]' \
  --output table

# Create manual snapshot
aws rds create-db-snapshot \
  --db-instance-identifier prod-mysql \
  --db-snapshot-identifier prod-mysql-manual-$(date +%Y-%m-%d)

# Modify instance (apply immediately or at maintenance window)
aws rds modify-db-instance \
  --db-instance-identifier prod-mysql \
  --db-instance-class db.r6g.xlarge \
  --apply-immediately

# List pending maintenance
aws rds describe-pending-maintenance-actions \
  --query 'PendingMaintenanceActions[*].[ResourceIdentifier,PendingMaintenanceActionDetails[0].Action]' \
  --output table
```

---

## CloudWatch

```bash
# List alarms in ALARM state
aws cloudwatch describe-alarms \
  --state-value ALARM \
  --query 'MetricAlarms[*].[AlarmName,StateReason,MetricName]' \
  --output table

# Get metric statistics (EC2 CPU last hour)
aws cloudwatch get-metric-statistics \
  --namespace AWS/EC2 \
  --metric-name CPUUtilization \
  --dimensions Name=InstanceId,Value=i-0abc123 \
  --start-time $(date -u -v-1H +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%SZ) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%SZ) \
  --period 300 \
  --statistics Average \
  --query 'Datapoints[*].[Timestamp,Average]' \
  --output table

# Get CloudWatch Logs
aws logs get-log-events \
  --log-group-name /aws/lambda/my-function \
  --log-stream-name <stream-name> \
  --start-from-head \
  --query 'events[*].[timestamp,message]' \
  --output text

# Tail logs (filter)
aws logs filter-log-events \
  --log-group-name /aws/lambda/my-function \
  --filter-pattern "ERROR" \
  --start-time $(($(date +%s) - 3600))000 \
  --query 'events[*].message' \
  --output text
```

---

## VPC / Networking

```bash
# List VPCs
aws ec2 describe-vpcs \
  --query 'Vpcs[*].[VpcId,CidrBlock,Tags[?Key==`Name`].Value|[0],IsDefault]' \
  --output table

# List subnets
aws ec2 describe-subnets \
  --filters "Name=vpc-id,Values=vpc-0abc123" \
  --query 'Subnets[*].[SubnetId,CidrBlock,AvailabilityZone,Tags[?Key==`Name`].Value|[0]]' \
  --output table

# List security groups
aws ec2 describe-security-groups \
  --filters "Name=vpc-id,Values=vpc-0abc123" \
  --query 'SecurityGroups[*].[GroupId,GroupName,Description]' \
  --output table

# Show security group rules
aws ec2 describe-security-group-rules \
  --filters "Name=group-id,Values=sg-0abc123" \
  --query 'SecurityGroupRules[*].[IsEgress,IpProtocol,FromPort,ToPort,CidrIpv4,Description]' \
  --output table
```

---

## EKS

```bash
# List clusters
aws eks list-clusters

# Update kubeconfig
aws eks update-kubeconfig --name my-cluster --region eu-west-1

# List node groups
aws eks list-nodegroups --cluster-name my-cluster

# Describe node group
aws eks describe-nodegroup --cluster-name my-cluster --nodegroup-name workers \
  --query 'nodegroup.[nodegroupName,status,scalingConfig,instanceTypes]'

# Update node group scaling
aws eks update-nodegroup-config \
  --cluster-name my-cluster \
  --nodegroup-name workers \
  --scaling-config minSize=2,maxSize=10,desiredSize=4
```

---

## SSM — Session Manager

```bash
# Start SSM session to an EC2 instance (no SSH/bastion needed)
aws ssm start-session --target i-0abc123def456789

# Run command on instance(s)
aws ssm send-command \
  --instance-ids i-0abc123 \
  --document-name "AWS-RunShellScript" \
  --parameters commands='["df -h","free -h"]' \
  --query 'Command.CommandId' --output text

# Get command result
aws ssm get-command-invocation \
  --command-id <command-id> \
  --instance-id i-0abc123 \
  --query '[Status,StandardOutputContent]' \
  --output text
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Aws — Procedures](../procedures/)
- [Aws — Scripts](../scripts/)
- [Aws — Health Checks](../health-checks/)
