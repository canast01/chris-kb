---
tags:
  - architecture
  - aws
description: "AWS integration patterns: Active Directory Connector, VPC peering and PrivateLink, API Gateway service mesh, EventBridge routing, and on-premises Direct..."
---
# AWS — Integrations

<div class="kb-summary">
AWS integration patterns: Active Directory Connector, VPC peering and PrivateLink, API Gateway service mesh, EventBridge routing, and on-premises Direct Connect.

*Applies to: AWS*
</div>

---

## S3 Object Lifecycle

```d2
direction: down

a: "S3 Standard" {shape: rectangle}
b: "S3 Standard-IA" {shape: rectangle}
c: "S3 Glacier Instant Retrieval" {shape: rectangle}
e: "S3 Glacier Deep Archive" {shape: rectangle}
x: "Deleted\nonly if you add an expiration rule" {shape: rectangle}

a -> b: "after 30 days"
b -> c: "after 90 days"
c -> e: "after 180 days"
e -> x: "after your retention period"
```

**AD Connector** (proxy authentication to on-premises AD without replication):
```bash
aws ds connect-directory --name corp.local --short-name CORP --size Small \
    --password <svc-account-pwd> \
    --connect-settings VpcId=<vpc>,SubnetIds=<sub1>,<sub2>,CustomerDnsIps=<dc1-ip>,<dc2-ip>,CustomerUserName=svc_aws_connector
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (InvalidParameterException) when calling the ConnectDirectory operation: The password does not meet complexity requirements` | Ensure the service account password meets AWS AD Connector requirements (minimum 8 characters, uppercase, lowercase, number, and special character). |
    | `An error occurred (InvalidParameterException) when calling the ConnectDirectory operation: The specified subnet is not available in the VPC` | Verify both subnets exist in the specified VPC and are in different availability zones. |
    | `An error occurred (InvalidParameterException) when calling the ConnectDirectory operation: The specified DNS IP is not reachable` | Confirm the customer DNS IPs are reachable from the specified subnets and that security groups allow DNS traffic (port 53). |

## IAM Identity Center (SSO)

```bash
# List permission sets
aws sso-admin list-permission-sets --instance-arn <sso-instance-arn>

# List account assignments for a permission set
aws sso-admin list-account-assignments --instance-arn <sso-arn> \
    --account-id <account-id> --permission-set-arn <permission-set-arn>
```

## CloudTrail to SIEM

Centralise CloudTrail logs to the log-archive account:

```bash
# Verify CloudTrail is enabled in all regions
aws cloudtrail describe-trails --include-shadow-trails

# Verify log delivery is healthy
aws cloudtrail get-trail-status --name <trail-name> | jq '{LatestDeliveryTime, LatestDeliveryError}'
```

Stream to Splunk/Elastic via Kinesis Firehose:
1. Create Kinesis Data Firehose delivery stream to SIEM endpoint
2. Configure CloudWatch Logs subscription filter → Kinesis Firehose
3. Or use EventBridge → Lambda → SIEM API for enriched forwarding

## AWS Backup

```bash
# List backup plans
aws backup list-backup-plans

# Create backup plan for EC2 and RDS
aws backup create-backup-plan --backup-plan '{
  "BackupPlanName": "prod-daily",
  "Rules": [{
    "RuleName": "Daily",
    "TargetBackupVaultName": "prod-vault",
    "ScheduleExpression": "cron(0 2 * * ? *)",
    "DeleteAfterDays": 30
  }]
}'

# Enable cross-account backup (to log-archive account)
aws backup put-backup-vault-access-policy --backup-vault-name prod-vault --policy file://vault-policy.json
```

## CloudFormation Stack Lifecycle

```d2
direction: down

t: "Validate the template" {shape: rectangle}
c: "CREATE_IN_PROGRESS" {shape: rectangle}
cc: "CREATE_COMPLETE" {shape: rectangle}
r: "ROLLBACK_COMPLETE\nDelete it before trying again" {shape: rectangle}
u: "UPDATE_IN_PROGRESS\nReview the change set first" {shape: rectangle}
uc: "UPDATE_COMPLETE" {shape: rectangle}
ur: "UPDATE_ROLLBACK_COMPLETE\nBack to the last working version" {shape: rectangle}

t -> c
c -> cc: "worked"
c -> r: "failed"
cc -> u: "change"
u -> uc: "worked"
u -> ur: "failed"
```

## GitHub Actions + OIDC

No static access keys — use OIDC federation:

```yaml
# .github/workflows/deploy.yml
- uses: aws-actions/configure-aws-credentials@v4
  with:
    role-to-assume: arn:aws:iam::<account-id>:role/github-actions-deploy
    aws-region: eu-west-1
```

IAM trust policy for the role:
```json
{
  "Condition": {
    "StringEquals": {
      "token.actions.githubusercontent.com:sub": "repo:org/repo:ref:refs/heads/main"
    }
  }
}
```

## Terraform Remote State

```hcl
# backend.tf
terraform {
  backend "s3" {
    bucket         = "corp-terraform-state-prod"
    key            = "prod/vpc/terraform.tfstate"
    region         = "eu-west-1"
    dynamodb_table = "corp-terraform-locks"
    encrypt        = true
  }
}
```

One state bucket per environment; versioning and MFA-delete enabled on state bucket.

---

## See also

- [Aws — Design Standards](../design-standards/)
