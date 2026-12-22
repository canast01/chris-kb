---
tags:
  - aws
  - architecture
description: "How AWS is built, in plain words: Regions and zones, accounts, shared responsibility, high availability, and the ways to recover in another Region."
---
# AWS: How It Works

<div class="kb-summary">
AWS consists of Regions, and each Region has several separate data center groups, the Availability Zones. If you put a system into two zones, it survives the failure of one. AWS doesn't do this for you in every service.

*Applies to: AWS*
</div>

```d2
direction: down

r: "Region, for example eu-west-1" {
  v: "VPC: your network" {
    a: "Zone a" {
      w1: "Web server"
      d1: "Database"
    }
    b: "Zone b" {
      w2: "Web server"
      d2: "Database copy"
    }
  }
  lb: "Load balancer"
  s: "S3: in all zones by itself"
  lb -> v.a.w1
  lb -> v.b.w2
  v.a.d1 -> v.b.d2: "copies each change"
}
u: "Users"
o: "Second Region\nbackup copies"
u -> r.lb
r.s -> o: "copy, if you set it up"
```

## Where does a resource live?

| Level | Examples | What happens if a zone fails? |
|---|---|---|
| One zone | EC2 server, EBS volume, subnet, NAT gateway (zonal) | It's gone until the zone is back |
| Region | S3, DynamoDB, load balancer, Lambda, VPC | Goes on |
| Worldwide | IAM, Route 53, CloudFront | Goes on |

A volume can't be attached to a server in another zone. To move it, make a [snapshot](../../storage/ebs-snapshots/index.md) first.

## Accounts

An account is the strongest wall in AWS. Use separate accounts for production, tests, logs and security, and manage them with Organizations. See [Account structure](../../governance/account-structure/index.md).

## Who is responsible?

| Service | AWS | You |
|---|---|---|
| EC2 | Building, hardware, virtualization | Operating system, patches, firewall, data, backups |
| RDS | Also the operating system and database patches | Rights, network, settings, data, when to update |
| S3, Lambda | Also the platform | Rights, encryption settings, your code and data |

You're **always** responsible for your data, for the rights and for the configuration.

## Every action is an API call

The console, the CLI and Terraform all call the same API. Each call is checked by [IAM](../../identity/iam-policies/index.md) and most are recorded in [CloudTrail](../../monitoring/cloudtrail/index.md). So you can always find out who changed something.

## High availability

- Servers: an [Auto Scaling group](../../compute/auto-scaling/index.md) over at least two zones, behind a load balancer
- Databases: RDS with *Multi-AZ*
- NAT gateways: a regional one, or one for each zone
- Files: EFS (Regional) or FSx Multi-AZ

Test it. Stop a server in one zone, and see whether users notice.

## Recover in another Region

| Way | How | Time to recover | Costs |
|---|---|---|---|
| Backup and restore | Only copies of the backups | Hours | Low |
| Pilot light | Database is copied all the time, servers are off | Tens of minutes | Medium |
| Warm standby | A small version is running | Minutes | High |
| Active in both | Both Regions work | Almost none | Highest |

Most systems need only the first way. High availability isn't a backup: a deletion is copied to the second zone at once. See [Recovery design](../../../../backup/dr-operations/dr-design/index.md).

## Move applications to AWS

| Way | Meaning |
|---|---|
| Retire | Turn it off |
| Retain | Leave it where it is |
| Rehost | Move the server as it is |
| Relocate | Move the VMware platform, for example to [Amazon EVS](../../evs/index.md) |
| Repurchase | Change to a SaaS product |
| Replatform | Small changes, such as a database in RDS |
| Refactor | Write it again for the cloud |

## Sources

- [Regions and zones](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html)
- [Shared responsibility](https://aws.amazon.com/compliance/shared-responsibility-model/)
- [Recovery in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)
- [Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html)

## See also

- [Design standards](../design-standards/index.md)
- [Ports](../ports.md)
