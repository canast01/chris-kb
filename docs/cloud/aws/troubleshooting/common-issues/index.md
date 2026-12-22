---
tags:
  - aws
  - troubleshooting
search:
  boost: 1.5
description: "Common AWS problems with their causes and solutions: servers, network, load balancer, databases, Lambda, storage and deployments."
---
# AWS: Common Problems

<div class="kb-summary">
The problems that happen most often, sorted by service, with links to the detailed steps.

*Applies to: AWS*
</div>

```d2
direction: right

p: "Problem"
s: "Server"
n: "Network"
d: "Database"
l: "Lambda"
f: "Storage"
c: "Deployment"

p -> s
p -> n
p -> d
p -> l
p -> f
p -> c
```

## Before you begin

- `aws sts get-caller-identity`: right account? And right Region?
- Look at [AWS Health](../../monitoring/aws-health/index.md).
- Look for [changes in CloudTrail](../../monitoring/cloudtrail/index.md#who-was-it).

## Server

| Problem | Cause | Solution |
|---|---|---|
| Can't log in | Port, route or key | [Session Manager](../../compute/systems-manager/index.md#log-in) works without an open port |
| System check failed | Hardware at AWS | Stop and start, not restart |
| Instance check failed | Full disk, wrong `fstab`, kernel | Read the console output. See [EC2](../../compute/ec2/index.md) |
| Slow, but the CPU looks low | CPU credits of T types used up, or limit of the volume reached | Look at `CPUCreditBalance` and the [EBS](../../storage/ebs/index.md) metrics |
| Stops right after the start | No right for the KMS key of the volume | [KMS](../../security/kms/index.md#accessdenied) |
| `InsufficientInstanceCapacity` | No free hardware in this zone | Another zone or type |

## Network

| Problem | Cause | Solution |
|---|---|---|
| Timeout | Security group, network ACL or route | [A connection fails](../../networking/index.md#a-connection-fails) |
| `Connection refused` | The program isn't running, or listens on another port | Check on the server with `ss -tlnp` |
| No internet from a private subnet | Route to the NAT gateway is missing | [NAT gateway](../../networking/nat-gateway/index.md) |
| 502, 503 or 504 | Servers behind the load balancer | [Load balancer](../../networking/elastic-load-balancer/index.md#error-numbers-alb) |
| Name isn't found | Private zone or DNS setting of the VPC | [Two DNS settings](../../networking/vpc/index.md#two-dns-settings) |

## Database (RDS)

| Problem | Cause | Solution |
|---|---|---|
| Timeout when connecting | The security group of the database doesn't allow the application | Allow the **security group** of the application |
| `Too many connections` | Connections aren't closed, or there are too many Lambda functions | RDS Proxy or a connection pool |
| Status `storage-full` | No space left | Make the storage larger. Turn on storage autoscaling |
| Short interruption at night | Failover or maintenance | `aws rds describe-events --source-type db-instance --source-identifier <name> --duration 1440` |
| Slow | Missing index, or I/O | CloudWatch Database Insights shows the slowest queries |
| Application can't connect after a failover | It keeps the old address | Use the name and not the address. Set a short DNS cache (Java: `networkaddress.cache.ttl`) |

## Lambda

| Problem | Cause | Solution |
|---|---|---|
| `Task timed out` | Waits for something it can't reach | Function in a VPC without NAT or endpoint. See [Lambda](../../compute/lambda/index.md) |
| `Runtime exited` with `signal: killed` | Too little memory | More memory. This also gives more CPU |
| `TooManyRequestsException` | Limit for functions at the same time | Raise the quota, or reserve capacity |

## Storage

| Problem | Cause | Solution |
|---|---|---|
| S3 `Access Denied` | Bucket policy, KMS key, or owner | [S3](../../storage/s3/index.md) |
| Volume is larger, but the disk isn't | Partition and file system | [Make a volume larger](../../cli-reference/ec2-storage/index.md#make-a-volume-larger) |
| EFS can't be mounted | Port 2049, or no mount target in this zone | [EFS](../../storage/efs/index.md) |

## Deployment

| Problem | Cause | Solution |
|---|---|---|
| CloudFormation is stuck | The first error in the events | [Stuck stacks](../../cli-reference/cloudformation/index.md#stuck) |
| Terraform `Error acquiring the state lock` | Another run, or one that was cancelled | First make sure that nobody is working. Then `terraform force-unlock <id>` |
| Terraform wants to replace something | A setting that can't be changed later | Read the line with `forces replacement` before you say yes |

## Verify resolution

- The action works for a **user**, not only for you.
- The alarm is green again for 15 minutes.
- The cause is written into the ticket, and the change is also in Terraform or CloudFormation.

## Sources

- [AWS re:Post Knowledge Center](https://repost.aws/knowledge-center)
- [RDS troubleshooting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Troubleshooting.html)
- [Lambda troubleshooting](https://docs.aws.amazon.com/lambda/latest/dg/lambda-troubleshooting.html)

## See also

- [Diagnostics](../diagnostics/index.md)
- [Error messages](../known-issues.md)
