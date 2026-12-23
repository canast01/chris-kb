---
tags:
  - azure
  - ports
  - nsg
description: "Azure firewall requirements: portal and CLI, VMs, Bastion, Application Gateway, VPN, SQL, Kubernetes, Azure Files, monitoring, backup and Arc, with test commands."
---
# Microsoft Azure — Ports and Network Requirements

<div class="kb-summary">
Which connections must be open so that Azure works? Mostly only HTTPS going out. Where possible, use *service tags* instead of addresses.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

w: "Admins and servers"
f: "Your firewall"
a: "Azure services\n443"
g: "VPN gateway\nUDP 500, 4500"

w -> f
f -> a
f -> g
```

## Before you begin

- Security groups remember connections. You need a rule only for the direction in which a connection **starts**.
- **Service tags** such as `Storage.WestEurope` or `AzureMonitor` stand for all addresses of a service, and Microsoft keeps them up to date. For your own firewall there's a [weekly file](https://www.microsoft.com/download/details.aspx?id=56519).
- Never open SSH, RDP or databases for `Internet`.

## Admins and tools (outgoing, TCP 443)

| Destination | For |
|---|---|
| `portal.azure.com`, `*.portal.azure.com`, `*.portal.azure.net` | Portal |
| `management.azure.com` | All commands, Terraform |
| `login.microsoftonline.com`, `*.msauth.net`, `*.msftauth.net` | Sign-in |
| `graph.microsoft.com` | Users and groups |
| `*.vault.azure.net` | Key Vault |
| `*.blob.core.windows.net` | Storage, also deployment files |

TLS inspection by a proxy often breaks these. Exclude the sign-in addresses.

## Always inside Azure

| Address | Port | For |
|---|---|---|
| `168.63.129.16` | TCP 80, 32526, UDP/TCP 53 | VM agent, DNS, health probes |
| `169.254.169.254` | TCP 80 | Metadata and managed identity |

Don't block these two **in the operating system** of the VM either. Otherwise extensions and backup stop working.

## Bastion

At the subnet `AzureBastionSubnet`:

| Direction | From → to | Port |
|---|---|---|
| In | `Internet` or your addresses → `*` | 443 |
| In | `GatewayManager` → `*` | 443 |
| In | `AzureLoadBalancer` → `*` | 443 |
| In and out | `VirtualNetwork` → `VirtualNetwork` | 8080, 5701 |
| Out | `*` → `VirtualNetwork` | 22, 3389 |
| Out | `*` → `AzureCloud` | 443 |
| Out | `*` → `Internet` | 80 |

At the VMs: 22 or 3389 **from the Bastion subnet**.

## Load balancers

| Service | Direction | Port |
|---|---|---|
| Load Balancer | `AzureLoadBalancer` → VM | Port of the health probe |
| Application Gateway v2 | `GatewayManager` → subnet | **TCP 65200–65535**, don't block |
| Application Gateway | Clients → subnet | 80, 443 |

## VPN and ExpressRoute

| Port | For |
|---|---|
| UDP 500, UDP 4500 | IPsec |
| Protocol 50 (ESP) | IPsec without address translation |
| TCP 179 | BGP, inside the tunnel |
| TCP 443, UDP 1194 | Point-to-site (SSTP, OpenVPN) |

## Data

| Service | Port |
|---|---|
| SQL Database | TCP 1433. From inside Azure also **11000–11999** (*Redirect*) |
| Azure Files, SMB | TCP 445. Many internet providers block it; use VPN |
| Azure Files, NFS | TCP 2049, only through a private network |
| PostgreSQL, MySQL | TCP 5432, 3306 |
| Azure Cache for Redis | TCP 6380 (TLS) |

## Kubernetes (AKS)

| Destination | Port |
|---|---|
| API server | TCP 443, UDP 1194 and TCP 9000 for clusters with a public API |
| `mcr.microsoft.com`, `*.data.mcr.microsoft.com` | TCP 443 |
| `management.azure.com`, `login.microsoftonline.com` | TCP 443 |
| Time server | UDP 123 |

In Azure Firewall, there's a ready tag `AzureKubernetesService` for it.

## Monitoring, backup, Arc (outgoing, TCP 443)

| Service | Destination |
|---|---|
| Azure Monitor Agent | `global.handler.control.monitor.azure.com`, `<region>.handler.control.monitor.azure.com`, `<workspace-id>.ods.opinsights.azure.com` |
| Backup in the VM (SQL, files) | Service tags `AzureBackup`, `Storage`, `AzureActiveDirectory` |
| Site Recovery | Service tags `Storage`, `AzureActiveDirectory`, `EventHub`, `AzureSiteRecovery` |
| Azure Arc | `*.his.arc.azure.com`, `*.guestconfiguration.azure.com`, `management.azure.com`, `login.microsoftonline.com` |

## Verify

```bash
# From outside of Azure. Any number such as 400 or 401 is good: it was reached
curl -sS -o /dev/null -w '%{http_code}\n' https://management.azure.com/
curl -sS -o /dev/null -w '%{http_code}\n' https://login.microsoftonline.com/
nc -vz <server>.database.windows.net 1433

# Which rules really apply at a VM?
az network nic list-effective-nsg --resource-group <rg> --name <nic> --output json
```

## Sources

- [Service tags](https://learn.microsoft.com/azure/virtual-network/service-tags-overview)
- [Addresses for the portal](https://learn.microsoft.com/azure/azure-portal/azure-portal-safelist-urls)
- [Bastion](https://learn.microsoft.com/azure/bastion/bastion-nsg)
- [Kubernetes](https://learn.microsoft.com/azure/aks/outbound-rules-control-egress)
- [SQL](https://learn.microsoft.com/azure/azure-sql/database/connectivity-architecture)
- [168.63.129.16](https://learn.microsoft.com/azure/virtual-network/what-is-ip-address-168-63-129-16)

## See also

- [Network Security Groups](../networking/network-security-groups/index.md)
- [Azure — Common Issues](../troubleshooting/common-issues/index.md)
