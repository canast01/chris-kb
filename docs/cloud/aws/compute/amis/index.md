---
tags:
  - aws
description: "Amazon Machine Images: build them automatically, find the newest one, share and copy them, and remove old ones without breaking anything."
---
# AWS AMIs

<div class="kb-summary">
An AMI is the template for new servers. Build your own regularly from a patched base, give them a version, and remove old ones, because their snapshots cost money.

*Applies to: Amazon EC2 · EC2 Image Builder · AWS CLI v2*
</div>

```d2
direction: right

b: "AWS image\nnewest version"
p: "Pipeline\npatches, agents, settings"
t: "Test"
n: "Your AMI\nversion and date"
s: "Share with\nother accounts"
o: "Deprecate,\nthen deregister"

b -> p -> t -> n -> s
n -> o: "after 90 days"
```

## Find the newest image from AWS

Don't write AMI IDs into scripts. They're different in every Region and get old. Ask for the current one:

```bash
aws ssm get-parameter --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 \
  --query Parameter.Value --output text
```

If you search by name, always set `--owners`. Anybody can publish an image with a similar name:

```bash
aws ec2 describe-images --owners amazon --filters 'Name=name,Values=al2023-ami-2023.*-x86_64' \
  --query 'sort_by(Images,&CreationDate)[-1].[ImageId,Name]' --output text
```

## Build your own

**EC2 Image Builder** does it on a schedule: start from a base, install, test, and distribute. HashiCorp Packer is a common alternative.

By hand, for a single case:

```bash
aws ec2 create-image --instance-id <instance-id> --name "web-2026-12-22" --description "nginx, patched"
aws ec2 wait image-available --image-ids <ami-id>
```

This restarts the instance, so that the data on the disk is consistent. `--no-reboot` avoids it, but files may be incomplete.

!!! warning "Remove secrets first"
    An image contains everything on the disk: SSH keys, passwords, logs, history. Remove them, and on Windows run EC2Launch with Sysprep.

## Share and copy

```bash
aws ec2 modify-image-attribute --image-id <ami-id> --launch-permission 'Add=[{UserId=<account-id>}]'
aws ec2 copy-image --source-region eu-west-1 --region eu-central-1 --source-image-id <ami-id> --name "web-2026-12-22"
```

- With encryption, the other account also needs the KMS key. The key `aws/ebs` can't be shared, so use your own.
- Block public images for the account in each Region: `aws ec2 enable-image-block-public-access --image-block-public-access-state block-new-sharing`
- **Allowed AMIs** limits which owners your account accepts. Try its audit mode first.

## Remove old ones

First find out what's still using an image. Launch templates and Auto Scaling groups are easily forgotten:

```bash
aws ec2 describe-instances --filters Name=image-id,Values=<ami-id> --query 'Reservations[].Instances[].InstanceId' --output text
aws ec2 describe-images --owners self --query 'sort_by(Images,&CreationDate)[].[CreationDate,ImageId,Name]' --output table
```

| Step | Effect |
|---|---|
| `enable-image-deprecation --deprecate-at <date>` | Others don't see it in lists any more. It still works |
| `disable-image` | Nobody can start it. Can be undone |
| `deregister-image` | Gone. Running servers continue |

```bash
aws ec2 deregister-image --image-id <ami-id> --delete-associated-snapshots
```

Without `--delete-associated-snapshots`, the snapshots stay and cost money. With a rule in the **Recycle Bin**, you can get deleted images back for a certain time. Set this up before you clean up, because it doesn't work afterwards.

Images made by AWS Backup have to be [deleted in the vault](../../backup/backup-jobs/index.md#delete-a-backup).

## Problems

| Message | Solution |
|---|---|
| `InvalidAMIID.NotFound` | Wrong Region, deleted, or not shared with you |
| Snapshot is currently in use by an AMI | Deregister the AMI first |
| The new server doesn't start | Wrong architecture, missing drivers, or an old entry in `/etc/fstab` |

## Sources

- [Amazon Machine Images](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html)
- [Deregister an AMI](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/deregister-ami.html)
- [EC2 Image Builder](https://docs.aws.amazon.com/imagebuilder/latest/userguide/what-is-image-builder.html)

## See also

- [Auto Scaling](../auto-scaling/index.md)
- [EBS snapshots](../../storage/ebs-snapshots/index.md)
