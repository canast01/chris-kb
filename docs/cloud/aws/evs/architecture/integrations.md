---
tags:
  - aws
  - architecture
  - vmware
  - networking
description: "Connect Amazon EVS to a data center, other VPCs, HCX, Amazon S3, FSx, CloudWatch and AWS Health. What works and what does not."
---
# Amazon EVS: Integrations

<div class="kb-summary">
How EVS connects to your data center, to other VPCs and to AWS services. Everything outside the VPC goes through a transit gateway or Cloud WAN.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

dc: "Data center"
dx: "Direct Connect\ngateway"
vpn: "Site-to-Site VPN"
tgw: "Transit gateway"
evs: "EVS VPC"
other: "Other VPCs"

dc -> dx: "main line"
dc -> vpn: "backup line"
dx -> tgw: "transit VIF"
vpn -> tgw
tgw -> evs: "static routes for\nthe VM networks"
tgw -> other
```

## What works and what doesn't

| Connection | Works? |
|---|---|
| Transit gateway or Cloud WAN | Yes, and needed for your data center |
| Direct Connect through a transit gateway | Yes |
| Direct Connect with a private VIF to the EVS VPC | **No** |
| VPN that ends directly in the EVS VPC | **No** |
| VPN that ends on the NSX Tier-0 or Tier-1 gateway | Yes |
| VPC peering | **No** |
| Gateway endpoint for S3 | **No**. Use an interface endpoint |
| IPv6 | **No** |

## Connect the data center

1. Attach the EVS VPC to the transit gateway.
2. In the VPC route tables, send the ranges of the data center to the transit gateway.
3. In the transit gateway route table, add a **static route for each VM network** to the EVS attachment.
4. In Direct Connect, add the VPC range and the VM networks to the **allowed prefixes** of the gateway.
5. Allow the traffic in the network ACLs, in both directions.
6. Test from both sides.

Steps 3 and 4 are easy to forget each time you add a new NSX segment. One large range for all VM networks saves this work: one route, and every new segment is inside it.

```bash
aws ec2 search-transit-gateway-routes --transit-gateway-route-table-id <table-id> \
  --filters Name=type,Values=static \
  --query 'Routes[].[DestinationCidrBlock,State]' --output table
```

## HCX

HCX moves VMs from your data center and can stretch networks, so that VMs keep their addresses. EVS only prepares the `hcx` subnet. **You install HCX yourself.**

| Way | Needs | Decide |
|---|---|---|
| Private | Direct Connect or VPN through the transit gateway | Any time |
| Internet | A public /28 range from Amazon VPC IPAM for the `hcx` subnet, and Elastic IP addresses | **Before** you create the environment |

| Migration type | Downtime | Good for |
|---|---|---|
| Bulk | One restart | Most VMs, many at once |
| vMotion | None | A few important VMs, one after the other |
| Replication Assisted vMotion | None | Many or large VMs |
| Cold | The VM is off | VMs that are off anyway |

A stretched network sends traffic between your sites for every packet to the gateway. Use it for the move, and remove it when the last VM has arrived.

## External storage

| Storage | Use |
|---|---|
| FSx for NetApp ONTAP | NFS or iSCSI, main storage for hosts without disks, extra space for other hosts |
| FSx for OpenZFS | NFS |

- Put it in the **same zone** as the hosts.
- The rules of its security group have to allow the `vmkManagement` subnet.
- Storage in two zones doesn't keep EVS alive if the zone fails. The hosts are still in one zone.

## Amazon S3

VMs and backup servers reach S3 through the NAT gateway or an interface endpoint. The endpoint keeps the traffic private and avoids NAT costs for large backups.

```bash
aws ec2 create-vpc-endpoint --vpc-id <vpc-id> \
  --vpc-endpoint-type Interface \
  --service-name com.amazonaws.<region>.s3 \
  --subnet-ids <service-access-subnet-id> \
  --security-group-ids <security-group-id>
```

The VMs then need the DNS name of the endpoint, for example in the settings of the backup software.

## Monitoring

| What | Where |
|---|---|
| Server hardware | CloudWatch, `AWS/EC2`, `StatusCheckFailed` |
| Planned maintenance | AWS Health and email |
| vSAN 70% full, lost connector | AWS Health |
| Who changed what in EVS | CloudTrail, source `evs.amazonaws.com` |
| vCenter, NSX, VMs | VCF Operations or your own tool |

EVS has **no own CloudWatch metrics** for hosts or VMs. How to set up the alerts: [Health checks](../operations/health-checks.md#alert-planned-maintenance).

## Sources

- [Supported network configurations](https://docs.aws.amazon.com/evs/latest/userguide/plan-network-supported.html)
- [Plan HCX connectivity](https://docs.aws.amazon.com/evs/latest/userguide/plan-hcx-connectivity.html)
- [Monitor hosts and VCF](https://docs.aws.amazon.com/evs/latest/userguide/monitor-observability.html)
- [Data protection](https://docs.aws.amazon.com/evs/latest/userguide/data-protection.html)

## See also

- [Ports](ports.md)
- [AWS networking](../../networking/index.md)
