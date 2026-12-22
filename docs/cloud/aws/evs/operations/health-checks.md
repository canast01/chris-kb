---
tags:
  - aws
  - operations
  - health-check
  - vmware
description: "A daily check routine for Amazon EVS with commands and expected results, plus alerts for failed hosts and planned maintenance."
---
# Amazon EVS: Health Checks

<div class="kb-summary">
EVS checks only a few things by itself: the connection, the number of hosts and the licence. You check vSAN, NSX, routes and backups.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

aws: "AWS side" {
  s: "EVS status"
  h: "Server checks\nand events"
  b: "BGP"
}
vm: "VMware side" {
  v: "vSAN"
  n: "NSX"
  a: "Alarms"
}
bk: "Backups"

aws -> vm -> bk
```

## Before you begin

- AWS CLI, signed in to the right account and Region: `aws sts get-caller-identity`
- Read access to vCenter and NSX
- The date of the last good backup, from your backup software

## Run This Routine

It takes about 10 minutes. Set the ID first:

```bash
export ENV_ID=<env-id>
```

**1. What does EVS say?**

```bash
aws evs get-environment --environment-id $ENV_ID \
  --query 'environment.[environmentState,environmentStatus,checks[?result!=`PASSED`]]'
```

Good: `CREATED`, `PASSED` and an empty list. A VCF 9.x environment **without a connector** shows `UNKNOWN`. That means: nobody is checking. [Create the connector](procedures.md#create-a-connector).

**2. Are all hosts there?**

```bash
aws evs list-environment-hosts --environment-id $ENV_ID \
  --query 'environmentHosts[].[hostName,hostState,instanceType,ec2InstanceId]' --output table
```

Good: every host is `CREATED`.

**3. Is the hardware fine, and is maintenance planned?**

```bash
IDS=$(aws evs list-environment-hosts --environment-id $ENV_ID --query 'environmentHosts[].ec2InstanceId' --output text)
aws ec2 describe-instance-status --include-all-instances --instance-ids ${=IDS} \
  --query 'InstanceStatuses[].[InstanceId,SystemStatus.Status,InstanceStatus.Status,Events[0].Code,Events[0].NotBefore]' --output table
```

`${=IDS}` is for zsh. In bash, write `$IDS`. Good: `ok`, `ok` and no event. With an event, [replace the host](procedures.md#replace-a-host) before that date.

**4. Are the routes there?**

```bash
aws ec2 describe-route-server-peers \
  --query 'RouteServerPeers[].[PeerAddress,State,BgpStatus.Status]' --output table
```

Good: all peers are `up`.

**5. In the vSphere Client**

| Look at | Good |
|---|---|
| Cluster → Monitor → vSAN → Skyline Health | Green, or only the [known harmless ones](../troubleshooting/known-issues.md) |
| Cluster → Monitor → vSAN → Capacity | Less than 70% used |
| Cluster → Monitor → vSAN → Resyncing Objects | Empty |
| Triggered alarms | None new |

**6. In NSX Manager**

System → Fabric → Hosts and Edge nodes: all `Success`. Networking → Tier-0: both BGP neighbors are established.

**7. Backups**

Did the backups of vCenter, NSX, SDDC Manager and the VMs finish last night?

## What to do with a bad result

| Result | Go to |
|---|---|
| A check is `FAILED` | [Failed status checks](../troubleshooting/common-issues.md#an-evs-status-check-failed) |
| Host `impaired` or with an event | [Replace a host](procedures.md#replace-a-host) |
| vSAN over 70% | [vSAN is getting full](../troubleshooting/common-issues.md#vsan-is-getting-full) |
| BGP `down` | [Routes](../troubleshooting/common-issues.md#vms-cant-be-reached-from-outside) |

## Alert: planned maintenance

AWS sends an email to the address of the account. Often nobody reads it. Send the event to your team:

```json
{
  "source": ["aws.health"],
  "detail-type": ["AWS Health Event"],
  "detail": {
    "service": ["EC2"],
    "eventTypeCategory": ["scheduledChange"]
  }
}
```

```bash
aws events put-rule --name evs-host-events --event-pattern file://evs-host-events.json
aws events put-targets --rule evs-host-events --targets 'Id=1,Arn=<sns-topic-arn>'
```

The topic needs a policy that allows EventBridge to send. The rule reports **all** EC2 servers in the account, not only EVS hosts.

Make a second rule for EVS itself, for example for the vSAN warning. Use the same pattern with `"service": ["EVS"]` and without `eventTypeCategory`, and check it with a sample event in the EventBridge console.

## Alert: a server fails

One alarm for each host:

```bash
aws cloudwatch put-metric-alarm --alarm-name evs-esx01-status \
  --namespace AWS/EC2 --metric-name StatusCheckFailed \
  --dimensions Name=InstanceId,Value=<instance-id> \
  --statistic Maximum --period 60 --evaluation-periods 3 --threshold 1 \
  --comparison-operator GreaterThanOrEqualToThreshold \
  --alarm-actions <sns-topic-arn>
```

**Don't add a recover, reboot or stop action.** It would delete the vSAN data of the host. After you replace a host, the alarm needs the new instance ID.

## Sources

- [Monitor environment status](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-status-check.html)
- [Get notified about host events](https://docs.aws.amazon.com/evs/latest/userguide/monitor-notifications.html)
- [Host maintenance and retirement events](https://docs.aws.amazon.com/evs/latest/userguide/evs-host-maintenance.html)

## See also

- [Scripts](scripts.md)
- [Common issues](../troubleshooting/common-issues.md)
