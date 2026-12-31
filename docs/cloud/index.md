---
tags:
  - cloud
  - aws
  - azure
description: "Cloud overview: AWS and Azure side by side, the differences that cause mistakes, and the end of Azure Blueprints in January 2027."
---
# Cloud

<div class="kb-summary">
AWS, Azure and AI services, and what is different between them.

*Applies to: AWS and Azure, checked on 2026-12-31*
</div>

!!! danger "Azure Blueprints ends on 31 January 2027"
    Export your blueprints **before that day**. What you didn't export is deleted, and the locks from blueprints **stop working**. The resources themselves stay. Since 31 December 2026, you can't change blueprints any more. Use Deployment Stacks and Template Specs. [Microsoft's plan](https://learn.microsoft.com/en-us/azure/governance/blueprints/blueprint-retirement).

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="aws/">
  <strong>AWS</strong>
  <span>Networks, servers, access and costs.</span>
</a>

<a class="kb-card" href="azure/">
  <strong>Azure</strong>
  <span>Networks, servers, access and costs.</span>
</a>

<a class="kb-card" href="ai/">
  <strong>Cloud AI</strong>
  <span>Bedrock, Azure OpenAI and the OpenAI API.</span>
</a>

</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
o: "Your data centre"
l: "Private line or VPN"
n: "Network: VPC or VNet"
w: "Servers and services"
i: "Identity: who may do what"
o -> l -> n -> w
i -> w: "controls"
```

## The same thing, two names

| | AWS | Azure |
|---|---|---|
| Servers | EC2 | Virtual Machines |
| Network | VPC | Virtual Network (VNet) |
| Firewall rules | Security group | Network security group (NSG) |
| Files as objects | S3 | Blob Storage |
| Disks | EBS | Managed Disks |
| Sign-in | IAM, IAM Identity Center | Microsoft Entra ID |
| Rights | IAM policies | Azure RBAC |
| Rules for the whole company | Organizations: SCPs | Management groups: Azure Policy |
| Private line | Direct Connect | ExpressRoute |
| Kubernetes | EKS | AKS |
| Who changed what? | CloudTrail | Activity log |
| VMware | Amazon EVS | Azure VMware Solution |

## Differences that cause mistakes

- **Subnets:** in AWS, a subnet is in **one** availability zone. In Azure, it covers all zones of the region
- **Firewall rules:** a security group can only **allow**. An NSG can also **deny**, and the lowest number wins
- **Way to the internet:** in new Azure networks, subnets are normally private. A VM there needs its own way out, such as a NAT gateway
- **Peering:** if A is connected to B, and B to C, then A still can't reach C. This is true for both
- **"Stopped" servers:** if you shut down an Azure VM from inside, you still pay for it. Stop it in Azure, until it says *deallocated*

Sources: [Azure for AWS experts](https://learn.microsoft.com/en-us/azure/architecture/aws-professional/), [AWS subnets](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html), [AWS security groups](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html), [Azure NSG](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview), [Azure outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access), [Azure VM states](https://learn.microsoft.com/en-us/azure/virtual-machines/states-billing).
