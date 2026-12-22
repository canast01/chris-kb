---
tags:
  - aws
description: "EC2 instance recovery: the difference between system and instance checks, automatic recovery, an alarm, and how to repair a server that doesn't start."
---
# AWS Instance Recovery

<div class="kb-summary">
If the hardware under an instance fails, AWS can move it to another host by itself. If the operating system fails, nobody repairs it for you. The status check tells you which case it is.

*Applies to: Amazon EC2 · AWS CLI v2*
</div>

```d2
direction: down

f: "Status check failed"
s: "System check\nhardware or network at AWS"
i: "Instance check\nyour operating system"
r: "Automatic recovery,\nor stop and start"
l: "Read the console output"
d: "Repair the disk\non another server"
b: "Restore from backup"

f -> s
f -> i
s -> r
i -> l -> d
d -> b: "doesn't work"
```

## Which check failed?

```bash
aws ec2 describe-instance-status --instance-ids <instance-id> --include-all-instances \
  --query 'InstanceStatuses[].[InstanceState.Name,SystemStatus.Status,InstanceStatus.Status,AttachedEbsStatus.Status]' --output table
```

| Check | Problem | Who solves it |
|---|---|---|
| System | Power, network or hardware of the host | AWS, or you by stop and start |
| Instance | Operating system: full disk, kernel, network settings, no memory | You |
| Attached EBS | A volume can't be reached | Look at AWS Health, then stop and start |

## Automatic recovery

**Simplified automatic recovery** is turned on by default for supported types. After a failed *system* check, the instance moves to another host and keeps its ID, addresses and EBS volumes. The memory is lost, and the server restarts.

```bash
aws ec2 describe-instances --instance-ids <instance-id> --query 'Reservations[].Instances[].MaintenanceOptions'
```

An **alarm** reacts faster and also sends a message:

```bash
aws cloudwatch put-metric-alarm --alarm-name recover-<instance-id> \
  --namespace AWS/EC2 --metric-name StatusCheckFailed_System --dimensions Name=InstanceId,Value=<instance-id> \
  --statistic Maximum --period 60 --evaluation-periods 2 --threshold 1 \
  --comparison-operator GreaterThanOrEqualToThreshold \
  --alarm-actions arn:aws:automate:<region>:ec2:recover <sns-topic-arn>
```

Add a second alarm for `StatusCheckFailed_Instance`. It can restart the server with the action `arn:aws:automate:<region>:ec2:reboot`.

Recovery doesn't help if a whole zone fails, or if there's no free capacity. For this, use an [Auto Scaling group](../auto-scaling/index.md) over several zones. Even with one server, a group with minimum and maximum 1 replaces it in another zone.

## System check failed

1. Look for an event in [AWS Health](../../monitoring/aws-health/index.md).
2. Stop and start the instance. A **reboot** isn't enough, because it stays on the same host.

!!! warning "Before you stop it"
    Data on instance store volumes is lost, and the public address changes without an Elastic IP.

3. If it hangs in `stopping`: `aws ec2 stop-instances --instance-ids <instance-id> --force`

## Instance check failed

1. Read the messages, or look at the screen:

    ```bash
    aws ec2 get-console-output --instance-id <instance-id> --latest --output text | tail -80
    aws ec2 get-console-screenshot --instance-id <instance-id> --query ImageData --output text | base64 -d > screen.jpg
    ```

2. Restart it once.
3. Try the **EC2 Serial Console**. It works without a network, but has to be turned on for the account, and you need a user with a password.
4. Repair the disk on another server, as described below.

| Message | Cause |
|---|---|
| `Give root password for maintenance` | Error in `/etc/fstab`. Use the option `nofail` for data disks |
| `No space left on device` | The disk is full. [Make the volume larger](../../storage/ebs/index.md) |
| `Kernel panic`, `VFS: Unable to mount root fs` | Broken kernel or initramfs. Start the previous kernel |
| `Out of memory: Killed process` | Not enough memory. Use a larger type |

## Repair the disk on another server

1. Make a snapshot of the root volume.
2. Stop the broken instance and note the device name of the root volume, for example `/dev/xvda`.
3. Detach the volume, and attach it to a helper server in the **same zone** as `/dev/sdf`.
4. Mount it there. XFS needs `-o nouuid` if the helper comes from the same image:

    ```bash
    lsblk
    sudo mount -o nouuid /dev/nvme1n1p1 /mnt
    ```

5. Correct the file, unmount, and detach.
6. Attach it to the original again with the **same device name**, and start.

The automation `AWSSupport-ExecuteEC2Rescue` does these steps for common errors.

## Sources

- [Automatic instance recovery](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-recover.html)
- [Recovery with a CloudWatch alarm](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/cloudwatch-recovery.html)
- [Status checks](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html)

## See also

- [EC2](../ec2/index.md)
- [AWS Backup](../../backup/aws-backup/index.md)
