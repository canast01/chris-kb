---
tags:
  - troubleshooting
  - aws-evs
  - aws
  - vmware
  - known-issues
description: "Catalog of known AWS EVS bugs and workarounds. EVS runs VMware vSphere, vSAN, and NSX on AWS bare-metal — issues may be at the AWS control plane layer or..."
---
# AWS Elastic VMware Service (EVS) — Known Issues and Error Codes

<div class="kb-summary">
Catalog of known AWS EVS bugs and workarounds. EVS runs VMware vSphere, vSAN, and NSX on AWS bare-metal — issues may be at the AWS control plane layer or within the VMware layer running on top.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>
![AWS Elastic VMware Service (EVS) — Known Issues and Error Codes](../../../../assets/cloud-aws-evs-troubleshooting-known-issues.svg)





```d2
direction: down

symptom: Identify Symptom {shape: diamond}
aws_control_plane: "AWS Control Plane" {shape: rectangle}
networking: "Networking" {shape: rectangle}
vmware_layer: "VMware Layer" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> aws_control_plane: investigate
symptom -> networking: investigate
symptom -> vmware_layer: investigate
aws_control_plane -> resolution
networking -> resolution
vmware_layer -> resolution
```

## Before you begin

- AWS EVS control plane issues: check AWS Health Dashboard and `evs.<region>.amazonaws.com` API.
- VMware layer issues (vCenter, vSAN, NSX errors): refer to respective VMware known-issues pages.
- Security groups don't apply to traffic on the ENIs in EVS VLAN subnets; control that traffic with network ACLs, which are stateless ([Create a network ACL for VLAN subnet traffic](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-nacl-cong.html)).

## AWS Control Plane

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| EVS cluster creation failing: `InsufficientCapacity` | EVS GA | EC2 bare-metal capacity for the chosen instance type unavailable in the AZ | Reserve capacity ahead with EC2 Capacity Reservations ([Reserve capacity for hosts](https://docs.aws.amazon.com/evs/latest/userguide/plan-capacity.html)); the environment's subnets fix the AZ, so changing AZ means a new environment | N/A |
| EVS API returning `ServiceUnavailableException` | EVS GA | Transient AWS EVS control plane issue | Retry with exponential backoff; check AWS Health Dashboard | N/A |

## Networking

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| Cannot reach vCenter after EVS deployment | EVS GA | Transit gateway / Direct Connect / VPN path not established, or a network ACL on the VLAN subnets blocking 443 | Verify the transit gateway attachment and its static routes (EVS requires a transit gateway for on-premises connectivity); check the network ACL on the VM management VLAN subnet allows TCP 443 and the return traffic ([Supported network configurations](https://docs.aws.amazon.com/evs/latest/userguide/plan-network-supported.html)) | N/A |
| vSAN traffic degraded in EVS | EVS GA | A custom network ACL on the vSan VLAN subnet blocking vSAN traffic between hosts (security groups don't apply to VLAN-subnet ENIs) | Allow the vSAN ports (see the Broadcom ports tool) in both directions in the network ACL associated with the VLAN subnets ([network ACL guidance](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-nacl-cong.html)) | N/A |

## VMware Layer

For VMware-specific issues within EVS, refer to:
- [VMware vCenter — Known Issues](../../../../../virtualization/vmware/products/vcenter/troubleshooting/known-issues/)
- [VMware vSAN — Known Issues](../../../../../virtualization/vmware/products/vsan/troubleshooting/known-issues/)
- [VMware NSX — Known Issues](../../../../../virtualization/vmware/products/nsx/troubleshooting/known-issues/)

## See also

- [AWS EVS — Common Issues](../common-issues/)
- [AWS — Known Issues](../../troubleshooting/known-issues.md)
