---
tags:
  - aws
description: "AWS Config: turn it on for all accounts, rules and conformance packs, see who changed what, correct findings, and keep the costs low."
---
# AWS Config

<div class="kb-summary">
AWS Config writes down every change of your resources and checks them against rules. It answers "what did this look like last week?" and "which buckets break our rules?". It reports, but doesn't prevent.

*Applies to: AWS Config · AWS CLI v2*
</div>

```d2
direction: right

r: "Resource changes"
c: "Recorder\nin each Region"
h: "History\nin S3"
u: "Rules"
f: "Compliant or\nnon-compliant"
a: "Aggregator\nall accounts"
s: "Correct it with\nSystems Manager"

r -> c -> h
c -> u -> f -> a
f -> s
```

## Does it work?

```bash
aws configservice describe-configuration-recorder-status \
  --query 'ConfigurationRecordersStatus[].[name,recording,lastStatus,lastErrorMessage]' --output table
aws configservice describe-delivery-channel-status --query 'DeliveryChannelsStatus[].configHistoryDeliveryInfo'
```

Config works per Region and account. Record worldwide resources such as IAM in **one** Region only, otherwise you pay several times.

Turn it on for all accounts through AWS Organizations, Control Tower or CloudFormation StackSets, and collect the results in an **aggregator** in the security account.

## What broke the rules?

```bash
aws configservice describe-compliance-by-config-rule --compliance-types NON_COMPLIANT \
  --query 'ComplianceByConfigRules[].[ConfigRuleName,Compliance.ComplianceContributorCount.CappedCount]' --output table

aws configservice get-compliance-details-by-config-rule --config-rule-name <rule> --compliance-types NON_COMPLIANT \
  --query 'EvaluationResults[].EvaluationResultIdentifier.EvaluationResultQualifier.[ResourceType,ResourceId]' --output table
```

## Good rules to start with

| Rule | Finds |
|---|---|
| `s3-bucket-public-read-prohibited` | Public buckets |
| `restricted-ssh` | SSH open to the world |
| `encrypted-volumes` | Volumes without encryption |
| `iam-user-mfa-enabled` | Users without MFA |
| `rds-storage-encrypted` | Databases without encryption |
| `required-tags` | Missing tags |
| `ec2-stopped-instance` | Servers that nobody uses |

If you use [Security Hub](../../security/security-hub/index.md), it brings many of these checks with it. Don't create them twice.

A **conformance pack** is a set of rules, for example for CIS. A *managed* pack is kept up to date by AWS.

## Who changed it?

```bash
aws configservice get-resource-config-history --resource-type AWS::EC2::SecurityGroup --resource-id <group-id> \
  --max-items 5 --query 'configurationItems[].[configurationItemCaptureTime,configurationItemStatus]' --output table
```

In the console, the **timeline** of a resource shows the difference and the CloudTrail event with the name of the person.

You can also ask with SQL about the current state:

```bash
aws configservice select-resource-config --expression \
  "SELECT resourceId, configuration.instanceType WHERE resourceType = 'AWS::EC2::Instance' AND configuration.instanceType LIKE 't2%'"
```

## Correct it automatically

A rule can start a Systems Manager automation, for example `AWS-DisablePublicAccessForSecurityGroup`.

!!! warning "Start by hand"
    An automatic correction can cut a connection that's needed. First let people start it with a click. Turn on *automatic* only for clear cases.

## Costs

You pay for each recorded change and for each check of a rule. Some things change all the time:

- Record **daily** instead of continuously, if you don't need every change at once. You can choose this per resource type. Firewall Manager needs *continuous*.
- Leave out types that change constantly and that nobody looks at, such as network interfaces with many containers.
- Find the reason in Cost Explorer by *usage type*.

## Problems

| Problem | Cause |
|---|---|
| Nothing is recorded | The recorder is stopped, or its role lacks rights |
| No files in S3 | Bucket policy or KMS key |
| A rule shows "no resources in scope" | The type isn't recorded |
| Old result | Start it: `aws configservice start-config-rules-evaluation --config-rule-names <rule>` |

## Sources

- [What is recorded?](https://docs.aws.amazon.com/config/latest/developerguide/select-resources.html)
- [Managed rules](https://docs.aws.amazon.com/config/latest/developerguide/managed-rules-by-aws-config.html)
- [Managed conformance packs](https://docs.aws.amazon.com/config/latest/developerguide/managed-conformance-packs-how-it-works.html)

## See also

- [CloudTrail](../../monitoring/cloudtrail/index.md)
- [Compliance review](../compliance-review/index.md)
