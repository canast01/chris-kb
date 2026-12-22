---
tags:
  - aws
description: "AWS compliance review: a monthly routine, where the evidence comes from, how to handle exceptions, and what AWS doesn't do for you."
---
# AWS Compliance Review

<div class="kb-summary">
A compliance review compares the rules with reality. Tools find the gaps. People have to decide who corrects them, by when, and which exceptions are allowed.

*Applies to: AWS Security Hub · AWS Config · AWS Artifact*
</div>

```d2
direction: right

f: "Findings\nSecurity Hub, Config"
s: "Sort by risk"
o: "Owner gets a ticket"
d: "Decision"
c: "Corrected"
e: "Exception\nwith an end date"
p: "Evidence saved"

f -> s -> o -> d
d -> c -> p
d -> e -> p
```

## Who is responsible?

| AWS | You |
|---|---|
| Buildings, hardware, basic services | Your settings, data, users, patches in your servers |

A certificate of AWS doesn't cover your application. You find the reports of AWS, such as SOC 2 and ISO 27001, in **AWS Artifact**.

## Every month

1. **Security Hub**: which critical and high findings are new, and which are older than 30 days?

    ```bash
    aws securityhub get-findings --filters '{"SeverityLabel":[{"Value":"CRITICAL","Comparison":"EQUALS"}],"RecordState":[{"Value":"ACTIVE","Comparison":"EQUALS"}],"WorkflowStatus":[{"Value":"NEW","Comparison":"EQUALS"}]}' \
      --query 'Findings[].[AwsAccountId,Title,Resources[0].Id]' --output table
    ```

2. **AWS Config**: [rules that are broken](../aws-config/index.md#what-broke-the-rules).
3. **Coverage**: are Config, CloudTrail, GuardDuty and Security Hub on in **every** account and Region? A missing account doesn't produce findings, and so it looks good.
4. **Access**: [permission review](../../identity/permission-review/index.md), every three months.
5. **Backups**: [report and restore tests](../../backup/backup-compliance/index.md).
6. **Patches**: [servers with missing updates](../../compute/patch-manager/index.md#results).
7. **Exceptions**: which ones end this month?

## Evidence

| Question of the auditor | Evidence |
|---|---|
| Is everything logged? | Trail of the organization, with validation of the log files |
| Can logs be changed? | Object Lock of the bucket in the log account |
| Who has administrator rights? | List with owner, reason and date of the last review |
| Is data encrypted? | Results of the Config rules |
| Are gaps closed? | Tickets with dates |
| Can you restore? | Record of the last test |

Save the evidence with a date, in a bucket that nobody can change. A screenshot is weak evidence, because it doesn't show when and from where. Use exports.

**AWS Audit Manager** has been [closed to new customers](https://docs.aws.amazon.com/audit-manager/latest/userguide/audit-manager-availability-change.html) since April 30, 2026. AWS recommends conformance packs in [AWS Config](../aws-config/index.md) instead. Existing customers can continue to use it.

## Exceptions

| Field | Example |
|---|---|
| Rule | No public buckets |
| Resource | Bucket `website-public` |
| Reason | Public website |
| Protection instead | Only read, no personal data, change alarm |
| Approved by | Name and date |
| Ends on | At most 12 months later |

In Security Hub, set the finding to `SUPPRESSED` with a note that contains the ticket number. Don't turn off the whole check for one exception.

## Numbers that help

- Critical findings older than 30 days
- Time from the finding to the correction
- Share of accounts with all services turned on
- Exceptions without an end date (should be 0)

A score of 100 % isn't the goal. A known and accepted risk is better than a check that was turned off.

## Sources

- [Shared responsibility](https://aws.amazon.com/compliance/shared-responsibility-model/)
- [AWS Artifact](https://docs.aws.amazon.com/artifact/latest/ug/what-is-aws-artifact.html)
- [Security Hub findings](https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-findings.html)

## See also

- [AWS Config](../aws-config/index.md)
- [Security Hub](../../security/security-hub/index.md)
