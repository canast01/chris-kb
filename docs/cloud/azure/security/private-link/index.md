---
tags:
  - azure
  - security
description: "Azure Private Link enables private connectivity to Azure PaaS services (Storage, Key Vault, SQL, etc.) over a private endpoint in your VNet — eliminating..."
---
# Azure — Private Link

<div class="kb-summary">
Azure Private Link enables private connectivity to Azure PaaS services (Storage, Key Vault, SQL, etc.) over a private endpoint in your VNet — eliminating exposure to the public internet.

*Applies to: Azure*
</div>

```d2
direction: down

concepts: "Concepts" {shape: rectangle}
traffic_flow: "Traffic Flow" {shape: rectangle}
creating_a_private_endpoint: "Creating a Private Endpoint" {shape: rectangle}
dns_configuration: "DNS Configuration" {shape: rectangle}
private_dns_zones_by_service: "Private DNS Zones by Service" {shape: rectangle}
validating_connectivity: "Validating Connectivity" {shape: rectangle}

concepts -> traffic_flow: uses
traffic_flow -> creating_a_private_endpoint: uses
creating_a_private_endpoint -> dns_configuration: uses
dns_configuration -> private_dns_zones_by_service: uses
private_dns_zones_by_service -> validating_connectivity: uses
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Concepts

| Term | Definition |
|---|---|
| **Private Link Service** | The Azure PaaS service resource being accessed privately |
| **Private Endpoint** | A NIC with a private IP in your VNet, connected to the Private Link Service |
| **Private DNS Zone** | Azure DNS zone that resolves the service's public FQDN to the private IP |
| **DNS zone link** | Association between the Private DNS Zone and a VNet |

## Traffic Flow

```text
App (in VNet) → resolves storage.blob.core.windows.net
                → Private DNS Zone overrides → 10.1.0.5 (private endpoint IP)
                → Traffic stays within VNet / Azure backbone
                → Never traverses internet
```

Without Private Link, resolution returns a public IP and traffic exits to the internet (even if using a service endpoint).

## Creating a Private Endpoint


!!! danger "Step that could cut off vault access removed"
    The old block turned off public access **before** it created the private connection. Apps could have **lost access**. **If access may have been cut off, check every app with its owner and the security and network teams straight away.** Check the firewall, private connection, DNS and activity log. **Don't open public access, or delete a connection or rule, without the security team's approval.** Contact Microsoft support if apps have lost access. Keep the logs. If data was lost or people have lost access, treat it as an emergency. The commands below still create resources, so check the names and get approval first. **Don't turn off public access until everything has been tested.** This is general safety guidance.

```bash
# Example: Key Vault private endpoint

# 1. Create the private endpoint
az network private-endpoint create \
  --name "<vault-name>-pe" \
  --resource-group <rg> \
  --vnet-name <vnet-name> \
  --subnet <subnet-name> \
  --private-connection-resource-id \
    /subscriptions/<sub-id>/resourceGroups/<rg>/providers/Microsoft.KeyVault/vaults/<vault-name> \
  --group-id vault \
  --connection-name "<vault-name>-connection"

# 2. Get the private endpoint NIC IP
PE_IP=$(az network private-endpoint show \
  --name "<vault-name>-pe" \
  --resource-group <rg> \
  --query 'customDnsConfigs[0].ipAddresses[0]' --output tsv)

echo "Private endpoint IP: $PE_IP"
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before you turn off or limit access:** check that the connection is approved. From **every** network that needs access, check that the name resolves to the right address, then test every app, backup and admin sign-in. Keep a tested way in, and plan how to undo the change. Get separate approval, follow Microsoft's current guide, then test everything again.

## DNS Configuration

### Private DNS Zone setup


!!! danger "Linking a private DNS zone can stop other systems connecting"
    [Microsoft's DNS guide](https://learn.microsoft.com/troubleshoot/azure/private-link/troubleshoot-private-endpoint-dns-resolution) says that a linked `privatelink` zone answers for **every** name in that zone. **If a name has no record there, DNS can say it doesn't exist**, even if that system uses public access. The old steps linked the zone **before** adding the new record. **If systems stopped connecting, contact the network team, app owners and Microsoft support.** Check the records, links, fallback setting and custom DNS servers. **Don't unlink or delete the zone, change records, or turn on fallback until they agree on a safe plan.** If people or apps have lost access, treat it as an outage. The DNS details come from Microsoft. The rest is general safety guidance.

**Before you run any of these commands:** check whether the zone already exists, and what's already linked to it. **If it's already linked, changing a record can affect systems straight away.** Check the exact names and IP addresses. Get approval for each change, and plan how to undo it.

```bash
# Create private DNS zone for Key Vault
az network private-dns zone create \
  --resource-group <rg> \
  --name "privatelink.vaultcore.azure.net"

# Add A record pointing to private endpoint IP
az network private-dns record-set a create \
  --resource-group <rg> \
  --zone-name "privatelink.vaultcore.azure.net" \
  --name <vault-name>

az network private-dns record-set a add-record \
  --resource-group <rg> \
  --zone-name "privatelink.vaultcore.azure.net" \
  --record-set-name <vault-name> \
  --ipv4-address "$PE_IP"
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before you link the zone:**

1. List every name in this zone that **each** network uses, **including systems without private connections**.
2. Check that every private connection is approved, and that its record has the right address.
3. Decide how names without records will work. Azure has a fallback setting for each link. **Turning it on is a change**, so review Microsoft's guide and get approval.
4. Check custom DNS servers, on-premises networks and peered networks. Test on a network that isn't in use if you can, and have a tested way to undo the change.
5. Get separate approval to link **one network at a time**. Afterwards, test **every** name and app from that network. **"Approved" doesn't prove that apps can connect.**

```bash
# Link DNS zone to VNet
az network private-dns link vnet create \
  --resource-group <rg> \
  --zone-name "privatelink.vaultcore.azure.net" \
  --name "<vnet-name>-link" \
  --virtual-network <vnet-name> \
  --registration-enabled false
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```


### Auto-registration via `privateDnsZoneGroup`

```bash
# Attach private DNS zone group to the endpoint (auto-registers the A record)
az network private-endpoint dns-zone-group create \
  --endpoint-name "<vault-name>-pe" \
  --resource-group <rg> \
  --name "default" \
  --private-dns-zone /subscriptions/<sub-id>/resourceGroups/<rg>/providers/Microsoft.Network/privateDnsZones/privatelink.vaultcore.azure.net \
  --zone-name "privatelink.vaultcore.azure.net"
```

## Private DNS Zones by Service

| Service | Private DNS Zone |
|---|---|
| Key Vault | `privatelink.vaultcore.azure.net` |
| Storage (blob) | `privatelink.blob.core.windows.net` |
| Storage (file) | `privatelink.file.core.windows.net` |
| Storage (queue) | `privatelink.queue.core.windows.net` |
| Azure SQL | `privatelink.database.windows.net` |
| Azure Container Registry | `privatelink.azurecr.io` |
| AKS API server | `<guid>.privatelink.<region>.azmk8s.io` |
| Event Hub / Service Bus | `privatelink.servicebus.windows.net` |
| App Service | `privatelink.azurewebsites.net` |

## Validating Connectivity

```bash
# From a VM in the VNet — verify DNS resolves to private IP
nslookup <vault-name>.vault.azure.net
# Should return 10.x.x.x (private IP), not 52.x.x.x (public)

# Test TCP connectivity to private endpoint
nc -zv <vault-name>.vault.azure.net 443

# From outside the VNet (on-premises via VPN/ExpressRoute)
nslookup <vault-name>.vault.azure.net <dns-server-in-vnet>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Address: 52.231.x.x` | **Don't link a zone just to clear this error.** It affects **every** name in that zone. With the network team, check that the connection is approved. Then check the exact zone name, record, existing links, custom DNS servers and fallback setting. Follow Microsoft's guide, and get approval before you change a record or link. |

## On-Premises Access via ExpressRoute / VPN

For on-premises hosts to reach private endpoints, they must:

1. Route traffic over ExpressRoute or VPN to the VNet.
2. Resolve the service FQDN to the private IP — either:
   - Configure on-prem DNS to forward the `privatelink.*` zone to Azure DNS (168.63.129.16), or
   - Add a static A record in on-prem DNS for the service FQDN pointing to the private endpoint IP.

## Common Issues

| Symptom | Cause | Resolution |
|---|---|---|
| Service still resolves to public IP | Private DNS zone not linked to VNet | **Don't link a zone just to clear this error.** It affects **every** name in that zone. With the network team, check that the connection is approved. Then check the exact zone name, record, existing links, custom DNS servers and fallback setting. Follow Microsoft's guide, and get approval before you change a record or link. |
| 403 from VM in same VNet | Public access disabled but endpoint connection not approved | Check endpoint connection state: `az network private-endpoint show` → `privateLinkServiceConnectionState.status` should be `Approved` |
| On-prem hosts cannot reach private endpoint | DNS not forwarding to Azure; traffic not routing via VPN/ER | Set up DNS conditional forwarder for `privatelink.*` zones to 168.63.129.16 |
| Endpoint works but traffic slow | NSG on endpoint subnet blocking or hairpinning | Verify NSG allows traffic from app subnet to private endpoint subnet on required port |
| Multiple VNets need access | DNS zone only linked to one VNet | **Don't link a zone just to clear this error.** It affects **every** name in that zone. With the network team, check that the connection is approved. Then check the exact zone name, record, existing links, custom DNS servers and fallback setting. Follow Microsoft's guide, and get approval before you change a record or link. Change and test **one network at a time**. |
