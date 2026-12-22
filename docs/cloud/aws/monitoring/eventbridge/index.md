---
tags:
  - aws
description: "Amazon EventBridge: rules and schedules, write and test an event pattern, catch lost events with a dead-letter queue, and find why a rule doesn't run."
---
# AWS EventBridge

<div class="kb-summary">
EventBridge reacts when something happens in AWS: it starts a function, sends a message or opens a ticket. If a target can't be reached for 24 hours, the event is lost, unless you have a queue for lost events.

*Applies to: Amazon EventBridge · EventBridge Scheduler · AWS CLI v2*
</div>

```d2
direction: right

s: "Event\nserver stopped, login,\nbackup failed"
b: "Event bus"
r: "Rule\npattern matches?"
t: "Target\nLambda, SNS, SQS,\nSystems Manager"
d: "Dead-letter queue"

s -> b -> r -> t
r -> d: "after 185 tries\nor 24 hours"
```

## Example: login of the root user

```json
{
  "detail-type": ["AWS Console Sign In via CloudTrail"],
  "detail": { "userIdentity": { "type": ["Root"] } }
}
```

```bash
aws events put-rule --name root-login --event-pattern file://pattern.json --region us-east-1
aws events put-targets --rule root-login --region us-east-1 \
  --targets 'Id=mail,Arn=<sns-topic-arn>,DeadLetterConfig={Arn=<sqs-queue-arn>}'
```

The login of the root user is recorded in `us-east-1`, `us-east-2` or `us-west-2`. So create this rule in all three Regions. Events with "via CloudTrail" need a [trail](../cloudtrail/index.md).

## Other useful patterns

| Event | Pattern |
|---|---|
| Server changes its state | `{"source":["aws.ec2"],"detail-type":["EC2 Instance State-change Notification"]}` |
| Backup failed | `{"source":["aws.backup"],"detail-type":["Backup Job State Change"],"detail":{"state":["FAILED","EXPIRED","ABORTED"]}}` |
| Serious GuardDuty finding | `{"source":["aws.guardduty"],"detail-type":["GuardDuty Finding"],"detail":{"severity":[{"numeric":[">=",7]}]}}` |
| Maintenance by AWS | `{"source":["aws.health"],"detail":{"eventTypeCategory":["scheduledChange"]}}` |

## Test a pattern

```bash
aws events test-event-pattern --event-pattern file://pattern.json --event file://event.json
```

Values are always in square brackets. Upper and lower case matter. The console has examples of real events for each service.

## A rule doesn't run

Look at the metrics of the rule in the namespace `AWS/Events`:

| `MatchedEvents` | `Invocations` | `FailedInvocations` | Meaning |
|---|---|---|---|
| None | None | None | The pattern doesn't match, the rule is off, or it's the wrong Region or bus |
| Yes | Yes | Yes | EventBridge can't use the target. Usually rights are missing |
| Yes | Yes | None | The target was called. Look for the error there, for example in the Lambda log |

**Rights**: Lambda, SNS and SQS need a resource policy that allows `events.amazonaws.com`. Other targets need a role. The console creates this by itself, but the CLI and Terraform don't.

An SNS topic or SQS queue that's encrypted with KMS also needs a key policy that allows `events.amazonaws.com`.

## Lost events

EventBridge tries for 24 hours and up to 185 times. Then the event is gone. If rights are missing, it doesn't even try again. So give important targets a dead-letter queue, and set an alarm for `InvocationsSentToDlq`.

## Schedules

Use **EventBridge Scheduler** for new tasks. It knows time zones and one-time tasks:

```bash
aws scheduler create-schedule --name stop-test --schedule-expression "cron(0 19 ? * MON-FRI *)" \
  --schedule-expression-timezone "Europe/Berlin" --flexible-time-window Mode=OFF \
  --target 'Arn=arn:aws:scheduler:::aws-sdk:ec2:stopInstances,RoleArn=<role-arn>,Input="{\"InstanceIds\":[\"<instance-id>\"]}"'
```

Old *scheduled rules* always run in UTC, so they're an hour off after the change to summer time.

An event can arrive **twice**. Write the target so that this does no harm.

## Sources

- [Event patterns](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-event-patterns.html)
- [Retries](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-rule-retry-policy.html)
- [Troubleshoot rules](https://repost.aws/knowledge-center/eventbridge-rules-troubleshoot)

## See also

- [AWS Health](../aws-health/index.md)
- [Lambda](../../compute/lambda/index.md)
