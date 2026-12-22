---
tags:
  - troubleshooting
  - aws
  - cloud
  - known-issues
description: "What AWS error messages mean and what to do: access, credentials, quotas, throttling, EC2, networks and deleting resources."
---
# AWS: Error Messages

<div class="kb-summary">
AWS messages are often short. These tables explain the most common ones. A message with `NotFound` usually means that you're in the wrong Region.

*Applies to: AWS · AWS CLI v2*
</div>

```d2
direction: right

m: "Message"
a: "AccessDenied,\nUnauthorizedOperation"
c: "ExpiredToken,\nInvalidClientTokenId"
q: "LimitExceeded,\nThrottling"
n: "…NotFound"
d: "DependencyViolation,\n…InUse"

m -> a: "rights"
m -> c: "sign-in"
m -> q: "quota"
m -> n: "Region or account"
m -> d: "still used"
```

## Before you begin

- Read the **whole** message. It often names the policy or the resource.
- Write down the `RequestId`. AWS Support can find the call with it.

## Access and sign-in

| Problem | Cause | Solution |
|---|---|---|
| `with an explicit deny in a service control policy` | A central rule | Ask the platform team. More rights in IAM don't help |
| `because no identity-based policy allows` | The right is missing | Add it to the role |
| `not authorized to perform: sts:AssumeRole` | Trust policy of the target, or your own right | Both sides have to allow it |
| `InvalidClientTokenId` | The key doesn't exist or is off. Or a new Region that isn't turned on in this account | Check the key, and turn on the Region |
| `ExpiredToken` | The session is over | Sign in again. In programs, let the library renew the keys |
| `SignatureDoesNotMatch` | Wrong secret, or a wrong clock | Check the time with `date -u` |
| `Encoded authorization failure message` | EC2 hides the details | `aws sts decode-authorization-message --encoded-message <text> --query DecodedMessage --output text` |

---

## Quotas and speed

| Problem | Cause | Solution |
|---|---|---|
| `VcpuLimitExceeded` | Too many vCPUs of this family | Ask for more in Service Quotas. That can take days |
| `VpcLimitExceeded` | 5 VPCs per Region is the default | The same |
| `AddressLimitExceeded` | 5 Elastic IP addresses is the default | Release unused ones, or ask for more |
| `RequestLimitExceeded`, `Throttling` | Too many API calls | Fewer calls, with growing pauses. Often it's a script or a monitoring tool |
| `InsufficientInstanceCapacity` | **Not** your quota. AWS has no free hardware | Other zone or type. For fixed needs, a Capacity Reservation |

```bash
aws service-quotas get-service-quota --service-code ec2 --quota-code L-1216C47A --query 'Quota.[QuotaName,Value]'
aws service-quotas list-requested-service-quota-change-history --query 'RequestedQuotas[].[QuotaName,DesiredValue,Status]' --output table
```

The code in the example is for standard servers on demand (A, C, D, H, I, M, R, T, Z).

---

## EC2 and network

| Problem | Cause | Solution |
|---|---|---|
| `Client.InternalError` at the start | Usually no right for the KMS key of the volume | [KMS](../security/kms/index.md#accessdenied) |
| `Server.InternalError` | A problem at AWS | Start again, or in another zone |
| `InsufficientFreeAddressesInSubnet` | The subnet is full | Other subnet, or remove old network interfaces |
| `AttachmentLimitExceeded` | Too many network cards or volumes for this type | Larger type |
| A changed security group doesn't cut a connection | Existing connections can stay open | Close it on the server, or use a network ACL |

---

## Deleting

| Problem | Cause | Solution |
|---|---|---|
| `DependencyViolation` | Something still uses it | `aws ec2 describe-network-interfaces --filters Name=vpc-id,Values=<vpc-id>` shows what |
| `ResourceInUseException` | The same, in other services | Remove the use first |
| `BucketNotEmpty` | Files or **old versions** are still there | Do you still need them? If not, empty it with a lifecycle rule |
| `OperationNotPermitted` with `disableApiTermination` | Protection against deletion | Find out why somebody turned it on |

## Sources

- [EC2 error codes](https://docs.aws.amazon.com/AWSEC2/latest/APIReference/errors-overview.html)
- [Access denied messages](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)
- [EC2 start problems](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/troubleshooting-launch.html)
- [Service Quotas](https://docs.aws.amazon.com/servicequotas/latest/userguide/intro.html)

## See also

- [Common problems](common-issues/index.md)
- [Amazon EVS error messages](../evs/troubleshooting/known-issues.md)
