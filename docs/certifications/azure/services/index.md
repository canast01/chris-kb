---
tags:
  - azure
  - certifications
description: "Azure services for the exams: compute, network, identity, storage and monitoring, with the fact that exam questions ask about."
---
# Azure Services for the Exams

<div class="kb-summary">
One line for each service: what it is, and what the exam asks.

*Applies to: Azure certifications, checked on 2026-12-31*
</div>

## Pick a compute service

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "You want to manage\nthe system yourself?"
v: "Virtual Machines"
k: "You want\nKubernetes?"
a: "AKS"
c: "You have\ncontainers?"
p: "Container Apps"
w: "Web app: App Service\nSmall code: Functions"
q -> v: "yes"
q -> k: "no"
k -> a: "yes"
k -> c: "no"
c -> p: "yes"
c -> w: "no"
```

| Service | Remember |
|---|---|
| Virtual Machines | You patch the system |
| Scale Sets | The same VM many times, with autoscale |
| App Service | Web apps, Windows or Linux |
| AKS | Azure runs the control plane, you run the node pools |
| Container Apps | Containers that can scale to zero |
| Container Instances | One container, quickly, without a cluster |
| Functions | Starts on an event |

## Network

| Service | Remember |
|---|---|
| Virtual network | Stays in one region |
| NSG | Rules for a subnet or a network card |
| Azure Firewall | Central, with rules for names (FQDN) |
| VPN Gateway | Needs a subnet called `GatewaySubnet` |
| ExpressRoute | Private line. **Not encrypted by default** |
| Private endpoint | Gives a service a private address in your network |
| NAT Gateway | Way out to the internet for a subnet |
| Network Watcher | Tests connections, captures packets |

New networks made with the newest API have **private subnets**: a VM gets no way out to the internet until you add one, such as a NAT Gateway.

NSG flow logs end on September 30, 2027, and you can't create new ones. Use **virtual network flow logs**.

## Identity

| Service | Remember |
|---|---|
| Microsoft Entra ID | Sign-in, MFA, Conditional Access |
| Managed identity | A service signs in without a password. *System-assigned* goes away with the resource, *user-assigned* stays |
| PIM | Rights for a short time. Needs an Entra ID P2 or Governance licence |
| Entra Domain Services | Classic domain join, LDAP and Kerberos, run by Microsoft |
| Entra External ID | Partners and customers |

## Storage

| Tier | For data that you | Keep at least |
|---|---|---|
| Hot | Use often | |
| Cool | Use now and then | 30 days |
| Cold | Use rarely, but need at once | 90 days |
| Archive | Almost never need. **Getting it back takes hours** | 180 days |

If you delete earlier, you still pay for the missing days.

| Service | Remember |
|---|---|
| Azure Files | Shares with SMB or NFS |
| Azure File Sync | Keeps a Windows file server and a share the same |
| Azure NetApp Files | Fast NFS and SMB, on NetApp systems |
| Data Lake Storage | Blob storage with real folders |

## Monitoring

| Service | Remember |
|---|---|
| Azure Monitor | Metrics, logs and alerts |
| Log Analytics | Holds the logs. You ask with KQL |
| Application Insights | How your app behaves |
| Azure Advisor | Tips for cost, security, reliability |
| Service Health | Problems at Azure that touch you |

Sources: [blob tiers](https://learn.microsoft.com/en-us/azure/storage/blobs/access-tiers-overview), [private subnets](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access), [flow logs](https://learn.microsoft.com/en-us/azure/network-watcher/nsg-flow-logs-overview), [ExpressRoute encryption](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-about-encryption).
