---
tags:
  - aws
  - deployment
search:
  boost: 1.5
---

```d2
direction: right

plan: "Plan" {shape: oval}
prerequisites: "Prerequisites" {shape: rectangle}
create_aws_organization_and_enable_a: "Create AWS Organization and Enable IAM Identity Center" {shape: rectangle}
create_accounts_and_ous: "Create Accounts and OUs" {shape: rectangle}
configure_cloudtrail_all_regions: "Configure CloudTrail (All Regions)" {shape: rectangle}
configure_aws_config: "Configure AWS Config" {shape: rectangle}
set_up_vpc_and_networking: "Set Up VPC and Networking" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> prerequisites
prerequisites -> create_aws_organization_and_enable_a
create_aws_organization_and_enable_a -> create_accounts_and_ous
create_accounts_and_ous -> configure_cloudtrail_all_regions
configure_cloudtrail_all_regions -> configure_aws_config
configure_aws_config -> set_up_vpc_and_networking
set_up_vpc_and_networking -> validate
```

## Before you begin

- **Access:** admin credentials for the target system and any upstream dependencies (DNS, NTP, vCenter, directory services)
- **Timing:** safe to run during a scheduled maintenance window; allow 1-2 hours for initial deployment
- **Dependencies:** network connectivity verified; DNS resolvable; NTP configured; any licence keys available
- **Logging:** record every IP address, hostname, and credential set assigned during this deployment

---

# AWS — Account and Landing Zone Setup

This guide covers building a multi-account AWS Landing Zone from scratch: AWS Organizations, IAM Identity Center, CloudTrail, AWS Config, VPC networking, IAM roles, GuardDuty, and Security Hub.

---

## Prerequisites

| Requirement | Notes |
|-------------|-------|
| AWS management account | Root account; used only for org-level administration |
| MFA on root | Enable before any other step |
| Identity Provider | Azure AD, Okta, or another SAML 2.0 IdP for SSO (optional but recommended) |
| Logging S3 bucket | Pre-create in a dedicated Log Archive account |
| AWS CLI | Installed and configured with management account credentials |

Before creating any accounts, define your OU structure on paper:

![AWS — Account and Landing Zone Setup — Diagram](../../../assets/cloud-aws-deploy-diagram.svg)

---

## Create AWS Organization and Enable IAM Identity Center

**Create the organization from the management account:**

```bash
aws organizations create-organization --feature-set ALL
```

**Enable all features** (required for SCPs):

```bash
aws organizations enable-all-features
```

**Enable IAM Identity Center (renamed from AWS SSO on July 26, 2022):**

1. Console → IAM Identity Center → Enable.
2. Choose your identity source:
   - **Identity Center directory** — built-in, suitable for small environments.
   - **External IdP (SAML 2.0)** — recommended for enterprise; connect Azure AD or Okta.
3. Configure attribute mappings and provision groups from your IdP.

Verify the organization:

```bash
aws organizations describe-organization
aws organizations list-accounts
```

---

## Create Accounts and OUs

**Create OUs:**

```bash
# Get the Root ID
ROOT_ID=$(aws organizations list-roots --query 'Roots[0].Id' --output text)

# Create top-level OUs
aws organizations create-organizational-unit --parent-id $ROOT_ID --name Infrastructure
aws organizations create-organizational-unit --parent-id $ROOT_ID --name Workloads
aws organizations create-organizational-unit --parent-id $ROOT_ID --name Sandbox
```

**Create member accounts:**

```bash
aws organizations create-account \
    --email log-archive@corp.com \
    --account-name "Log Archive"

aws organizations create-account \
    --email security-tooling@corp.com \
    --account-name "Security Tooling"

aws organizations create-account \
    --email dev@corp.com \
    --account-name "Development"

aws organizations create-account \
    --email prod@corp.com \
    --account-name "Production"
```

**Move accounts into OUs:**

```bash
# Get account ID and OU ID, then move
aws organizations move-account \
    --account-id <account-id> \
    --source-parent-id $ROOT_ID \
    --destination-parent-id <ou-id>
```

---

## Configure CloudTrail (All Regions)

Create an organisation-wide, multi-region trail that logs to the Log Archive account S3 bucket.

**Create the S3 bucket in the Log Archive account (run as Log Archive account):**

```bash
aws s3 mb s3://org-cloudtrail-logs-<account-id> --region us-east-1
```

Apply a bucket policy that allows CloudTrail to write from the management account:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AWSCloudTrailAclCheck",
      "Effect": "Allow",
      "Principal": {"Service": "cloudtrail.amazonaws.com"},
      "Action": "s3:GetBucketAcl",
      "Resource": "arn:aws:s3:::org-cloudtrail-logs-<account-id>"
    },
    {
      "Sid": "AWSCloudTrailWrite",
      "Effect": "Allow",
      "Principal": {"Service": "cloudtrail.amazonaws.com"},
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::org-cloudtrail-logs-<account-id>/AWSLogs/*"
    }
  ]
}
```

**Create the organisation trail (run as management account):**

```bash
aws cloudtrail create-trail \
    --name org-trail \
    --s3-bucket-name org-cloudtrail-logs-<account-id> \
    --is-multi-region-trail \
    --is-organization-trail \
    --enable-log-file-validation

aws cloudtrail start-logging --name org-trail
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (TrailAlreadyExists) when calling the CreateTrail operation: Trail already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

Verify:

```bash
aws cloudtrail get-trail-status --name org-trail
```

`IsLogging` should be `true`.

---

## Configure AWS Config

Enable AWS Config in each account and region to record configuration changes and evaluate compliance rules.

```bash
# Create Config delivery channel and recorder (per account, per region)
aws configservice put-configuration-recorder \
    --configuration-recorder name=default,roleARN=arn:aws:iam::<account-id>:role/AWSConfigRole

aws configservice put-delivery-channel \
    --delivery-channel name=default,s3BucketName=org-config-logs-<account-id>

aws configservice start-configuration-recorder --configuration-recorder-name default
```

**Enable CIS benchmark conformance pack:**

```bash
aws configservice put-conformance-pack \
    --conformance-pack-name CIS-AWS-Foundations \
    --template-s3-uri s3://aws-configurules-us-east-1/packages/CIS_Top_20.yaml
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (ConformancePackAlreadyExistsException) when calling the PutConformancePack operation: Conformance pack with name CIS-AWS-Foundations already exists.` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

Verify compliance status:

```bash
aws configservice describe-conformance-pack-compliance \
    --conformance-pack-name CIS-AWS-Foundations
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `NoSuchConformancePackException` from `DescribeConformancePackCompliance` | Verify the conformance pack name matches exactly using `aws configservice describe-conformance-packs` and check the correct AWS region is configured. |
    | Not-authorized error on `DescribeConformancePackCompliance` | Ensure your IAM user or role has the `config:DescribeConformancePackCompliance` permission attached via an appropriate policy. |

---

## Set Up VPC and Networking

Create a standard VPC with public and private subnets across two Availability Zones.

```bash
# Create VPC
VPC_ID=$(aws ec2 create-vpc --cidr-block 10.0.0.0/16 \
    --query 'Vpc.VpcId' --output text)
aws ec2 modify-vpc-attribute --vpc-id $VPC_ID --enable-dns-hostnames

# Create subnets
aws ec2 create-subnet --vpc-id $VPC_ID --cidr-block 10.0.1.0/24 \
    --availability-zone us-east-1a --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=Public-1a}]'

aws ec2 create-subnet --vpc-id $VPC_ID --cidr-block 10.0.2.0/24 \
    --availability-zone us-east-1b --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=Public-1b}]'

aws ec2 create-subnet --vpc-id $VPC_ID --cidr-block 10.0.11.0/24 \
    --availability-zone us-east-1a --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=Private-1a}]'

aws ec2 create-subnet --vpc-id $VPC_ID --cidr-block 10.0.12.0/24 \
    --availability-zone us-east-1b --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=Private-1b}]'

# Internet Gateway
IGW_ID=$(aws ec2 create-internet-gateway --query 'InternetGateway.InternetGatewayId' --output text)
aws ec2 attach-internet-gateway --vpc-id $VPC_ID --internet-gateway-id $IGW_ID

# NAT Gateway (requires Elastic IP)
EIP_ALLOC=$(aws ec2 allocate-address --domain vpc --query 'AllocationId' --output text)
aws ec2 create-nat-gateway --subnet-id <public-subnet-1a-id> --allocation-id $EIP_ALLOC
```

---

## Configure IAM Roles and SCPs

**Create job-function IAM roles:**

```bash
aws iam create-role --role-name InfraAdmin \
    --assume-role-policy-document file://trust-policy.json

aws iam attach-role-policy --role-name InfraAdmin \
    --policy-arn arn:aws:iam::aws:policy/AdministratorAccess
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (EntityAlreadyExists) when calling the CreateRole operation: Role with name InfraAdmin already exists.` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

**Apply a Deny-region SCP to restrict to approved regions only:**

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyNonApprovedRegions",
      "Effect": "Deny",
      "NotAction": [
        "iam:*", "organizations:*", "support:*", "cloudfront:*"
      ],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": {
          "aws:RequestedRegion": ["us-east-1", "eu-west-1"]
        }
      }
    }
  ]
}
```

```bash
aws organizations create-policy \
    --name DenyNonApprovedRegions \
    --type SERVICE_CONTROL_POLICY \
    --content file://deny-regions-scp.json

aws organizations attach-policy \
    --policy-id <policy-id> \
    --target-id <workloads-ou-id>
```

---

## Enable GuardDuty

Enable GuardDuty as an organisation-level service so all member accounts are automatically enrolled.

```bash
# Enable in management account (designate Security Tooling as delegated admin first)
aws guardduty create-detector --enable --finding-publishing-frequency FIFTEEN_MINUTES

# Designate delegated admin
aws guardduty enable-organization-admin-account --admin-account-id <security-tooling-account-id>
```

Configure findings export to S3:

```bash
aws guardduty update-detector \
    --detector-id <detector-id> \
    --finding-publishing-frequency FIFTEEN_MINUTES
```

Verify:

```bash
aws guardduty list-detectors
aws guardduty get-detector --detector-id <detector-id>
```

`Status` should be `ENABLED`.

---

## Configure Security Hub

Security Hub aggregates findings from GuardDuty, Config, Inspector, and third-party tools.

```bash
# Enable Security Hub
aws securityhub enable-security-hub \
    --enable-default-standards \
    --control-finding-generator SECURITY_CONTROL

# Verify enabled standards
aws securityhub get-enabled-standards
```


```text title="Expected output"
enable-security-hub returns an empty body on success (https://docs.aws.amazon.com/securityhub/1.0/APIReference/API_EnableSecurityHub.html).
get-enabled-standards output varies; see https://awscli.amazonaws.com/v2/documentation/api/latest/reference/securityhub/get-enabled-standards.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (ResourceConflictException) when calling the EnableSecurityHub operation: Security Hub is already enabled in this account.` | Security Hub is already active; remove the enable command or use `get-enabled-standards` alone to verify current state. |

Enable the CIS AWS Foundations standard explicitly if not auto-enabled:

```bash
aws securityhub batch-enable-standards \
    --standards-subscription-requests \
    StandardsArn=arn:aws:securityhub:::ruleset/cis-aws-foundations-benchmark/v/1.4.0
```

Review initial findings:

```bash
aws securityhub get-findings \
    --filters '{"SeverityLabel":[{"Value":"CRITICAL","Comparison":"EQUALS"}]}' \
    --query 'Findings[].{Title:Title,Severity:Severity.Label,AccountId:AwsAccountId}' \
    --output table
```

Address all `CRITICAL` findings before workloads are deployed into the accounts.

---

## Verify

- Confirm the service or component is running and reachable
- Check management UI for any errors or warnings
- Run a basic functional test (login, read, write) to confirm end-to-end operation

---

## See also

- [Aws — Procedures](../operations/procedures/)
- [Aws — Common Issues](../troubleshooting/common-issues/)
- [Aws — How It Works](../architecture/how-it-works/)
