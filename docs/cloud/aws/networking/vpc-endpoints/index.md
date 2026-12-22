---
tags:
  - aws
  - networking
description: "AWS VPC endpoints: gateway or interface, which ones private servers need, DNS and security group checks, endpoint policies and costs."
---
# AWS VPC Endpoints

<div class="kb-summary">
With an endpoint, servers reach AWS services without the internet. The gateway endpoint for S3 is free, so every VPC should have one. For the other kind, check DNS and the security group first.

*Applies to: Amazon VPC · AWS PrivateLink · AWS CLI v2*
</div>

```d2
direction: right

s: "Server in a\nprivate subnet"
g: "Gateway endpoint\nroute table entry"
i: "Interface endpoint\nprivate address in the subnet"
s3: "S3, DynamoDB"
o: "Systems Manager, ECR,\nSecrets Manager, KMS …"

s -> g -> s3: "free"
s -> i -> o: "port 443\ncosts per hour and GB"
```

## Two kinds

| | Gateway | Interface (PrivateLink) |
|---|---|---|
| For | S3 and DynamoDB | Almost all services |
| Works through | Route table | Address in your subnet, and DNS |
| From the office or another VPC | No | Yes |
| Costs | None | Per zone and hour, and per GB |
| Security group | None | Yes. Has to allow port 443 |

## Create them

```bash
aws ec2 create-vpc-endpoint --vpc-id <vpc-id> --vpc-endpoint-type Gateway \
  --service-name com.amazonaws.<region>.s3 --route-table-ids <route-table-id-1> <route-table-id-2>

aws ec2 create-vpc-endpoint --vpc-id <vpc-id> --vpc-endpoint-type Interface \
  --service-name com.amazonaws.<region>.ssm --subnet-ids <subnet-a> <subnet-b> \
  --security-group-ids <group-id> --private-dns-enabled
```

!!! warning "The S3 gateway endpoint changes the source address"
    Open connections to S3 can break for a moment. Bucket policies that check your public address don't match any more. Check `aws:SourceVpce` or `aws:SourceVpc` instead.

## Which ones do I need without internet access?

| Task | Endpoints |
|---|---|
| Systems Manager | `ssm`, `ssmmessages`. Also `ec2messages` with an old agent |
| Load container images from ECR | `ecr.api`, `ecr.dkr`, and the **S3 gateway endpoint** |
| Logs | `logs` |
| Metrics | `monitoring` |
| Passwords and keys | `secretsmanager`, `kms` |
| Roles for pods or applications | `sts` |

## Doesn't work

1. State: `aws ec2 describe-vpc-endpoints --query 'VpcEndpoints[].[VpcEndpointId,ServiceName,VpcEndpointType,State]' --output table`
2. **DNS**: in the server, `dig +short ssm.<region>.amazonaws.com` has to return a **private** address. If not, private DNS is off for the endpoint, or the VPC doesn't have both [DNS settings](../vpc/index.md#two-dns-settings).
3. **Security group** of the endpoint: port 443 from the servers.
4. **Port**: `nc -zv ssm.<region>.amazonaws.com 443`
5. **Gateway**: is it in the route table of this subnet? S3 still shows public addresses in DNS. That's normal.
6. **Region**: does the program use the regional address? `sts.amazonaws.com` goes to the internet, but `sts.<region>.amazonaws.com` to the endpoint.
7. **AccessDenied**: the endpoint policy.

From the office, the names have to be sent to a Route 53 Resolver endpoint. See [Route 53](../route-53/index.md).

## Endpoint policy

At first, everything is allowed. This policy only allows buckets of your own organization, so nobody can send data to a foreign bucket:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": "*",
      "Condition": { "StringEquals": { "aws:ResourceOrgID": "<organization-id>" } }
    }
  ]
}
```

Test this first: it also blocks buckets of AWS that are needed for updates of Amazon Linux or for ECR. Allow those as well.

## Costs

Ten interface endpoints in three zones cost for 30 connections per hour, even without traffic. With many VPCs, put them into one central VPC and share them through a Transit Gateway.

## Sources

- [Gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)
- [Interface endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html)
- [Endpoints for ECR](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html)

## See also

- [NAT gateway](../nat-gateway/index.md)
- [Systems Manager](../../compute/systems-manager/index.md)
