---
tags:
  - aws
description: "AWS Health: check if the problem is at AWS, get messages about maintenance and end of support, and see all accounts in one place."
---
# AWS Health

<div class="kb-summary">
AWS Health shows problems and planned work at AWS that affect your own resources. The emails go to the address of the account, which often nobody reads. So send the messages to your team.

*Applies to: AWS Health · AWS CLI v2*
</div>

```d2
direction: right

a: "AWS Health"
p: "Problems now"
m: "Planned changes\nmaintenance, end of support"
n: "Notices\nfor example security"
e: "EventBridge or\nUser Notifications"
t: "Chat, email, ticket"

a -> p -> e
a -> m -> e
a -> n -> e
e -> t
```

## Is it AWS or is it us?

1. Look at **your** Health Dashboard in the console. It shows events that affect your account.
2. Then look at the [public page](https://health.aws.amazon.com/health/status). It shows large outages, often a little later.
3. Is only one zone affected? Compare your servers in different zones. Use the zone **ID**, because [names differ between accounts](../../networking/subnets/index.md#zones-have-different-names).
4. Did you change something just before? See [CloudTrail](../cloudtrail/index.md).

If nothing is shown, open a case. New problems aren't always on the page yet.

## Get the messages

The simplest way is **AWS User Notifications** in the console: choose *Health*, and then email, chat or the app.

With [EventBridge](../eventbridge/index.md), you can also open tickets:

```json
{
  "source": ["aws.health"],
  "detail-type": ["AWS Health Event"],
  "detail": { "eventTypeCategory": ["issue", "scheduledChange"] }
}
```

Create the rule in each Region that you use. Worldwide events such as IAM come in `us-east-1`.

## Planned changes

| Example | What to do |
|---|---|
| `AWS_EC2_INSTANCE_RETIREMENT_SCHEDULED` | Stop and start the server before the date. It moves to other hardware. A restart isn't enough |
| `AWS_EC2_INSTANCE_REBOOT_MAINTENANCE_SCHEDULED` | Restart it yourself at a good time, or move the date |
| Old version of RDS, EKS or Lambda | Plan the upgrade. After the end of support, some versions cost more, or are upgraded by AWS |
| Certificates of RDS | Install the new CA certificate on the clients **first**, then change it on the server |

AWS tries to announce large changes 180 days before, and small ones 90 days before.

```bash
aws ec2 describe-instance-status --filters Name=event.code,Values=instance-retirement,instance-stop,system-reboot,instance-reboot,system-maintenance \
  --query 'InstanceStatuses[].[InstanceId,Events[0].Code,Events[0].NotBefore]' --output table
```

This command works in every account. The commands of `aws health` need a paid support plan (Business Support+ or higher):

```bash
aws health describe-events --region us-east-1 --filter eventStatusCodes=open,upcoming \
  --query 'events[].[service,eventTypeCode,region,startTime]' --output table
```

`SubscriptionRequiredException` means that this plan is missing.

## All accounts together

Turn on the *organizational view* in AWS Health, and choose another account than the management account as the administrator. Then all events of the organization come together there, also in EventBridge.

## Every week

- Who takes care of the planned changes in the next 30 days?
- Is there an owner for each affected resource? See [tags](../../governance/tagging-standards/index.md).
- Are the contacts for operations and security in every account right?

## Sources

- [AWS Health](https://docs.aws.amazon.com/health/latest/ug/what-is-aws-health.html)
- [All accounts](https://docs.aws.amazon.com/health/latest/ug/enable-organizational-view.html)
- [Planned changes](https://aws.amazon.com/blogs/aws/new-manage-planned-lifecycle-events-on-aws-health/)

## See also

- [EventBridge](../eventbridge/index.md)
- [Instance recovery](../../compute/instance-recovery/index.md)
