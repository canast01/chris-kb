---
tags:
  - aws
description: "AWS CLI for EC2 instances: find servers, start and stop, change the type, read the console output, and get data from inside the server."
---
# EC2 Instances with the AWS CLI

<div class="kb-summary">
Find the right server by its name or address first, and then work with its ID. Stopping a server deletes the data on instance store disks and changes an automatic public address.

*Applies to: AWS CLI v2 · Amazon EC2*
</div>

```d2
direction: right

r: "running"
s: "stopped\nno costs for the server,\nbut for the disks"
t: "terminated\ngone"

r -> s: "stop"
s -> r: "start\noften on other hardware"
r -> r: "reboot\nsame hardware"
r -> t: "terminate"
s -> t: "terminate"
```

## Find servers

```bash
# By name
aws ec2 describe-instances --filters 'Name=tag:Name,Values=web-*' \
  --query 'Reservations[].Instances[].[InstanceId,State.Name,InstanceType,PrivateIpAddress,Tags[?Key==`Name`]|[0].Value]' --output table

# By address
aws ec2 describe-instances --filters Name=private-ip-address,Values=10.20.16.10 --query 'Reservations[].Instances[].InstanceId' --output text

# All Regions
for R in $(aws ec2 describe-regions --query 'Regions[].RegionName' --output text); do
  echo "$R: $(aws ec2 describe-instances --region "$R" --query 'length(Reservations[].Instances[])')"
done
```

## Health

```bash
aws ec2 describe-instance-status --instance-ids <instance-id> --include-all-instances \
  --query 'InstanceStatuses[].[InstanceState.Name,SystemStatus.Status,InstanceStatus.Status,Events]'
aws ec2 get-console-output --instance-id <instance-id> --latest --output text | tail -50
```

A failed **system** check is a problem at AWS: stop and start. A failed **instance** check is inside the server: read the console output.

## Start and stop

```bash
aws ec2 stop-instances --instance-ids <instance-id>
aws ec2 wait instance-stopped --instance-ids <instance-id>
aws ec2 start-instances --instance-ids <instance-id>
aws ec2 wait instance-status-ok --instance-ids <instance-id>
```

If the server belongs to an Auto Scaling group, put it into standby first. Otherwise the group replaces it.

## Change the type

```bash
aws ec2 stop-instances --instance-ids <instance-id> && aws ec2 wait instance-stopped --instance-ids <instance-id>
aws ec2 modify-instance-attribute --instance-id <instance-id> --instance-type Value=m7i.xlarge
aws ec2 start-instances --instance-ids <instance-id>
```

Check before: same processor kind (x86 or ARM), and the drivers ENA and NVMe in the operating system. Is the type available in this zone?

```bash
aws ec2 describe-instance-type-offerings --location-type availability-zone --filters Name=instance-type,Values=m7i.xlarge --query 'InstanceTypeOfferings[].Location'
```

## Protect against deletion

```bash
aws ec2 modify-instance-attribute --instance-id <instance-id> --disable-api-termination
```

## From inside the server

```bash
TOKEN=$(curl -sX PUT http://169.254.169.254/latest/api/token -H 'X-aws-ec2-metadata-token-ttl-seconds: 300')
curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/instance-id
```

## Errors

| Message | Meaning |
|---|---|
| `InsufficientInstanceCapacity` | AWS has no free hardware of this type in the zone. Try again later, or another type or zone |
| `VcpuLimitExceeded` | Limit of your account. Ask for more in Service Quotas |
| `IncorrectInstanceState` | The server isn't stopped yet |
| `Unsupported` | The type doesn't exist in this zone, or doesn't fit the image |

## Sources

- [EC2 commands](https://docs.aws.amazon.com/cli/latest/reference/ec2/)
- [Change the type](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-resize.html)

## See also

- [EC2](../../compute/ec2/index.md)
- [EC2 storage](../ec2-storage/index.md)
