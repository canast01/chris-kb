---
tags:
  - aws
description: "Amazon EC2: read instance type names, choose a way to pay, daily checks with the CLI, safe changes, and what to do if an instance can't be reached."
---
# AWS EC2

<div class="kb-summary">
EC2 instances are virtual machines. Most problems come from three things: network rules, a full disk, or an instance type that doesn't fit.

*Applies to: Amazon EC2 · AWS CLI v2*
</div>

```d2
direction: right

ami: "AMI\nimage"
i: "Instance\nm7g.large"
sg: "Security group\nallowed traffic"
ebs: "EBS volume\nstays after a stop"
st: "Instance store\nlost after a stop"
role: "Instance role\nrights without keys"

ami -> i: "launch"
sg -> i
role -> i
i -> ebs
i -> st: "some types only"
```

## Read an instance type

`m7gd.2xlarge` means: family **m**, generation **7**, Graviton processor (**g**), local disk (**d**), size **2xlarge**.

| Family | For |
|---|---|
| `t` | Small and mostly idle servers. They collect credits and may slow down or cost more under constant load |
| `m` | General use. A good start |
| `c` | A lot of processor |
| `r`, `x` | A lot of memory, such as databases |
| `i` | Fast local disks |
| `g`, `p` | Graphics processors |

Letters after the number: `g` Graviton (ARM), `i` Intel, `a` AMD, `d` local disk, `n` more network. Graviton is often cheaper for the same work, but the software has to support ARM.

Compare real types instead of guessing:

```bash
aws ec2 describe-instance-types --instance-types m7g.large m7i.large \
  --query 'InstanceTypes[].[InstanceType,VCpuInfo.DefaultVCpus,MemoryInfo.SizeInMiB,NetworkInfo.NetworkPerformance]' --output table
```

## Ways to pay

| Way | For | Remember |
|---|---|---|
| On-Demand | Short or unknown use | Highest price, no commitment |
| [Savings Plan](../../cost/savings-plans/index.md) | Constant use | Commitment for 1 or 3 years |
| [Reserved Instance](../../cost/reserved-instances/index.md) | The same, for a certain type | Less flexible |
| Spot | Work that can be interrupted | AWS can take it back with two minutes of warning |
| Capacity Reservation | Capacity has to be there in an emergency | You also pay when it isn't used |

## Daily check

```bash
# Instances with a failed status check
aws ec2 describe-instance-status --include-all-instances \
  --query 'InstanceStatuses[?InstanceStatus.Status==`impaired` || SystemStatus.Status==`impaired`].[InstanceId,SystemStatus.Status,InstanceStatus.Status]' --output table

# Planned maintenance by AWS
aws ec2 describe-instance-status --query 'InstanceStatuses[?Events].[InstanceId,Events[0].Code,Events[0].NotBefore]' --output table

# Instances that still allow the old metadata service (IMDSv1)
aws ec2 describe-instances --filters Name=metadata-options.http-tokens,Values=optional \
  --query 'Reservations[].Instances[].InstanceId' --output text
```

CloudWatch doesn't know the memory or the disk space of an instance. Install the [CloudWatch agent](../../monitoring/cloudwatch/index.md) for that.

## Reboot, stop, terminate

| Action | Public address | EBS | Instance store |
|---|---|---|---|
| Reboot | Stays | Stays | Stays |
| Stop and start | **Changes**, unless it's an Elastic IP | Stays | **Lost** |
| Terminate | Gone | The root volume is normally **deleted** | Lost |

A stop and start usually moves the instance to other hardware. That often solves a failed *system* check.

```bash
aws ec2 modify-instance-attribute --instance-id <instance-id> --disable-api-termination     # protect it
```

## Change the type

1. Make a snapshot or AMI, and plan a short outage.
2. Check that the new type has the same architecture (ARM or x86). Old images may be missing the NVMe and ENA drivers.
3. Stop, change, start:

```bash
aws ec2 stop-instances --instance-ids <instance-id>
aws ec2 wait instance-stopped --instance-ids <instance-id>
aws ec2 modify-instance-attribute --instance-id <instance-id> --instance-type Value=m7i.large
aws ec2 start-instances --instance-ids <instance-id>
```

## Can't be reached

1. **Status checks**: *system* failed means the hardware, so stop and start it. *Instance* failed means the operating system. See [Instance recovery](../instance-recovery/index.md).
2. **Security group**: is the port open for your address?
3. **Route and address**: a public subnet needs a route to an internet gateway, and the instance a public address.
4. **Network ACL**: it needs rules for both directions, including the return ports 1024-65535.
5. **In the server**: look at the console output. Is the disk full, or is there an error in `/etc/fstab`?

```bash
aws ec2 get-console-output --instance-id <instance-id> --latest --output text | tail -50
```

[Reachability Analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html) shows the exact rule that blocks a connection. Each analysis costs a small amount.

## Launch errors

| Error | Solution |
|---|---|
| `InsufficientInstanceCapacity` | AWS has no free capacity. Try another zone, size or family, or wait |
| `VcpuLimitExceeded` | Your limit is reached. Ask for more in Service Quotas |
| Stops right after the launch | Often a missing right to the KMS key of the volume. Look at `StateReason` in `describe-instances` |

## Basic rules

- No SSH from the internet. Use [Session Manager](../systems-manager/index.md).
- No access keys on the server. Use an instance role.
- Only IMDSv2: `aws ec2 modify-instance-metadata-options --instance-id <instance-id> --http-tokens required`. First check for old software that uses version 1 (metric `MetadataNoToken`).
- Encrypt volumes: `aws ec2 enable-ebs-encryption-by-default` for each Region.

## Sources

- [Instance type names](https://docs.aws.amazon.com/ec2/latest/instancetypes/instance-type-names.html)
- [Instance lifecycle](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html)
- [Troubleshoot EC2 instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-troubleshoot.html)

## See also

- [Auto Scaling](../auto-scaling/index.md)
- [EBS](../../storage/ebs/index.md)
- [Security groups](../../networking/security-groups/index.md)
