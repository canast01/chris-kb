---
tags:
  - aws
  - operations
description: "AWS procedures step by step: start a server, add a disk, create a bucket, open a port, connect two networks, create alarms and images, change a server type."
---
# AWS: Procedures

<div class="kb-summary">
The most common tasks with the AWS CLI. For systems that will stay, write the same settings in Terraform or CloudFormation. Commands are good for tests and for repairs.

*Applies to: AWS CLI v2*
</div>

```d2
direction: right

b: "Check the account,\nmake a backup"
d: "Do it"
v: "Verify"
t: "Update Terraform\nand the ticket"

b -> d -> v -> t
```

## Before you begin

- `aws sts get-caller-identity` shows the right account, and the Region is right.
- Tags that your [standard](../../governance/tagging-standards/index.md) needs are ready.
- Most EC2 commands can be tested with `--dry-run`.

## Start a new server

Take the newest image from the public list of AWS, or your [own image](../../compute/amis/index.md):

```bash
AMI=$(aws ssm get-parameter --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 --query Parameter.Value --output text)

aws ec2 run-instances --image-id "$AMI" --instance-type t3.medium \
  --subnet-id <private-subnet-id> --security-group-ids <group-id> \
  --iam-instance-profile Name=<profile-with-ssm> --metadata-options HttpTokens=required \
  --block-device-mappings 'DeviceName=/dev/xvda,Ebs={VolumeSize=30,VolumeType=gp3,Encrypted=true}' \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=web-01},{Key=owner,Value=team-shop}]' \
  --query 'Instances[0].InstanceId' --output text

aws ec2 wait instance-status-ok --instance-ids <instance-id>
aws ssm start-session --target <instance-id>
```

You don't need a key pair, because the login works with Session Manager.

## Add a disk

1. Create it **in the zone of the server**, and attach it:

```bash
AZ=$(aws ec2 describe-instances --instance-ids <instance-id> --query 'Reservations[0].Instances[0].Placement.AvailabilityZone' --output text)
VOL=$(aws ec2 create-volume --availability-zone "$AZ" --size 100 --volume-type gp3 --encrypted --query VolumeId --output text)
aws ec2 wait volume-available --volume-ids "$VOL"
aws ec2 attach-volume --volume-id "$VOL" --instance-id <instance-id> --device /dev/sdf
```

2. On the server, find the new disk. The serial number is the ID of the volume without the hyphen:

```bash
lsblk -o NAME,SIZE,SERIAL,FSTYPE,MOUNTPOINT
sudo file -s /dev/nvme1n1
```

3. Only if the answer is `data`, the disk is empty. Then create the file system:

```bash
sudo mkfs.xfs /dev/nvme1n1
sudo mkdir -p /data
echo "UUID=$(sudo blkid -s UUID -o value /dev/nvme1n1) /data xfs defaults,nofail 0 2" | sudo tee -a /etc/fstab
sudo systemctl daemon-reload && sudo mount -a && df -h /data
```

!!! danger "`mkfs` deletes everything on the disk"
    Check size and serial number first. `nofail` in `fstab` is important. Without it, the server doesn't start if the disk is missing.

## Create a bucket

```bash
aws s3 mb s3://<bucket> --region eu-west-1
aws s3api put-bucket-versioning --bucket <bucket> --versioning-configuration Status=Enabled
aws s3api get-public-access-block --bucket <bucket>       # all four values should be true
```

Encryption and the block for public access are on by default. Then add a [lifecycle rule](../../storage/s3-lifecycle/index.md#a-good-start-for-every-bucket), so old versions don't collect forever.

## Open a port

Allow a **group** and not an address, wherever possible:

```bash
aws ec2 authorize-security-group-ingress --group-id <group-of-the-database> \
  --ip-permissions 'IpProtocol=tcp,FromPort=5432,ToPort=5432,UserIdGroupPairs=[{GroupId=<group-of-the-app>,Description=shop-app}]'

# Remove it again
aws ec2 describe-security-group-rules --filters Name=group-id,Values=<group-id> --query 'SecurityGroupRules[].[SecurityGroupRuleId,FromPort,CidrIpv4,Description]' --output table
aws ec2 revoke-security-group-ingress --group-id <group-id> --security-group-rule-ids <rule-id>
```

## Connect two VPCs

For two networks, use peering. For three or more, use a Transit Gateway. The address ranges can't overlap.

```bash
# In the first account
PCX=$(aws ec2 create-vpc-peering-connection --vpc-id <vpc-1> --peer-vpc-id <vpc-2> --peer-owner-id <account-2> --peer-region eu-central-1 \
  --query VpcPeeringConnection.VpcPeeringConnectionId --output text)

# In the second account and Region
aws ec2 accept-vpc-peering-connection --vpc-peering-connection-id <pcx-id> --region eu-central-1

# On BOTH sides, in every route table that needs it
aws ec2 create-route --route-table-id <route-table> --destination-cidr-block <range-of-the-other-side> --vpc-peering-connection-id <pcx-id>
```

After that, allow the other range in the security groups on both sides. Peering doesn't pass anything on: if A is connected with B, and B with C, A still can't reach C.

## Give a server a role

See [Role for an EC2 server](../../identity/iam-roles/index.md#role-for-an-ec2-server).

## Create an alarm

```bash
TOPIC=$(aws sns create-topic --name ops-alerts --query TopicArn --output text)
aws sns subscribe --topic-arn "$TOPIC" --protocol email --notification-endpoint ops@example.com   # confirm the mail!

aws cloudwatch put-metric-alarm --alarm-name shop-db-storage-low \
  --namespace AWS/RDS --metric-name FreeStorageSpace --dimensions Name=DBInstanceIdentifier,Value=<database> \
  --statistic Minimum --period 300 --evaluation-periods 2 --threshold 10737418240 --comparison-operator LessThanThreshold \
  --treat-missing-data breaching --alarm-actions "$TOPIC" --ok-actions "$TOPIC"

aws cloudwatch set-alarm-state --alarm-name shop-db-storage-low --state-value ALARM --state-reason "Test"
```

The threshold is 10 GiB in bytes. The last command tests whether the message arrives. More on [CloudWatch alarms](../../monitoring/cloudwatch-alarms/index.md).

## Create an image

```bash
aws ec2 create-image --instance-id <instance-id> --name "web-$(date +%Y%m%d-%H%M)" --query ImageId --output text
aws ec2 wait image-available --image-ids <image-id>
```

**This restarts the server.** With `--no-reboot`, it goes on running, but files that are open may be incomplete in the image.

## Change the type of a server

See [Change the type](../../cli-reference/ec2-instances/index.md#change-the-type). It needs a stop, so an automatic public address changes.

## Turn on flow logs

```bash
aws ec2 create-flow-logs --resource-type VPC --resource-ids <vpc-id> --traffic-type ALL \
  --log-destination-type s3 --log-destination arn:aws:s3:::<log-bucket>/flow-logs/ \
  --query '[FlowLogIds,Unsuccessful]'
```

The command can report an error inside `Unsuccessful` and still end normally. See [VPC Flow Logs](../../networking/vpc-flow-logs/index.md).

## Work on a database

```bash
aws rds create-db-snapshot --db-instance-identifier <database> --db-snapshot-identifier <database>-before-change
aws rds wait db-snapshot-available --db-snapshot-identifier <database>-before-change

aws rds modify-db-instance --db-instance-identifier <database> --db-instance-class db.m7g.large --no-apply-immediately
aws rds describe-db-instances --db-instance-identifier <database> --query 'DBInstances[].[PendingModifiedValues,PreferredMaintenanceWindow]'
```

With `--no-apply-immediately`, the change waits for the maintenance window. With `--apply-immediately`, **all** waiting changes are done now, also those that somebody else has planned. A new class means an interruption, which is short with Multi-AZ.

## Verify

- The status is right, and no alarm is red.
- A user or another system has tested it.
- `terraform plan` shows no difference.

## Sources

- [EC2 commands](https://docs.aws.amazon.com/cli/latest/reference/ec2/)
- [Use a new volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-using-volumes.html)
- [VPC peering](https://docs.aws.amazon.com/vpc/latest/peering/what-is-vpc-peering.html)
- [Change an RDS database](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.DBInstance.Modifying.html)

## See also

- [Backup and restore](../backup-restore/index.md)
- [CLI reference](../../cli-reference/index.md)
