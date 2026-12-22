---
tags:
  - azure
  - networking
description: "A Private Endpoint is a network interface that uses a private IP from your VNet to connect to an Azure PaaS service (e.g., Storage Account, Key Vault, SQL..."
---
# Private Endpoints

<div class="kb-summary">
A Private Endpoint is a network interface that uses a private IP from your VNet to connect to an Azure PaaS service (e.g., Storage Account, Key Vault, SQL Database) over Azure Private Link. Traffic stays on the Microsoft backbone and never crosses the public internet.

*Applies to: Azure*
</div>

## Private Endpoint Architecture

```d2
direction: down

v: "VM in the VNet" {shape: rectangle}
dn: "Private DNS zone\nprivatelink.vaultcore.azure.net" {shape: rectangle}
pe: "Private endpoint\nprivate IP address in your subnet" {shape: rectangle}
s: "Azure service\nfor example Key Vault" {shape: rectangle}

v -> dn: "1. looks up the name"
dn -> v: "2. returns the private IP"
v -> pe: "3. connects"
pe -> s: "Private Link"
```

## Creating a Private Endpoint

```bash
# Disable network policy on the subnet (required before creating a private endpoint)
az network vnet subnet update \
  --resource-group myRG \
  --vnet-name myVNet \
  --name mySubnet \
  --disable-private-endpoint-network-policies true

# Create a private endpoint for a Key Vault
az network private-endpoint create \
  --name pe-keyvault \
  --resource-group myRG \
  --vnet-name myVNet \
  --subnet mySubnet \
  --private-connection-resource-id /subscriptions/<sub-id>/resourceGroups/myRG/providers/Microsoft.KeyVault/vaults/myKeyVault \
  --group-id vault \
  --connection-name pe-kv-connection \
  --location eastus

# Create a private endpoint for a Storage Account (blob)
az network private-endpoint create \
  --name pe-storage-blob \
  --resource-group myRG \
  --vnet-name myVNet \
  --subnet mySubnet \
  --private-connection-resource-id /subscriptions/<sub-id>/resourceGroups/myRG/providers/Microsoft.Storage/storageAccounts/myStorageAccount \
  --group-id blob \
  --connection-name pe-storage-connection \
  --location eastus
```

## Supported Group IDs (subresources)

| Service           | Group ID(s)                              |
|-------------------|------------------------------------------|
| Key Vault         | vault                                    |
| Storage Account   | blob, file, table, queue, dfs            |
| SQL Database      | sqlServer                                |
| Cosmos DB         | Sql, MongoDB, Cassandra, Gremlin, Table  |
| Service Bus       | namespace                                |
| Event Hub         | namespace                                |
| ACR               | registry                                 |
| App Service       | sites                                    |

## DNS Configuration

Private endpoints require DNS to resolve the service FQDN to the private IP. A DNS zone group can create and manage the record for this connection. **Linking the zone to a network is a separate change, and it affects every name in that zone.**


!!! danger "Linking a private DNS zone can stop other systems connecting"
    [Microsoft's DNS guide](https://learn.microsoft.com/troubleshoot/azure/private-link/troubleshoot-private-endpoint-dns-resolution) says that a linked `privatelink` zone answers for **every** name in that zone. **If a name has no record there, DNS can say it doesn't exist**, even if that system uses public access. The old steps linked the zone **before** adding the new record. **If systems stopped connecting, contact the network team, app owners and Microsoft support.** Check the records, links, fallback setting and custom DNS servers. **Don't unlink or delete the zone, change records, or turn on fallback until they agree on a safe plan.** If people or apps have lost access, treat it as an outage. The DNS details come from Microsoft. The rest is general safety guidance.

**Before you run any of these commands:** check whether the zone already exists, and what's already linked to it. **If it's already linked, changing a record can affect systems straight away.** Check the exact names and IP addresses. Get approval for each change, and plan how to undo it.

```bash
# Create a private DNS zone for Key Vault
az network private-dns zone create \
  --resource-group myRG \
  --name "privatelink.vaultcore.azure.net"

# Create a DNS zone group on the private endpoint (auto-registers DNS record)
az network private-endpoint dns-zone-group create \
  --resource-group myRG \
  --endpoint-name pe-keyvault \
  --name default \
  --private-dns-zone /subscriptions/<sub-id>/resourceGroups/myRG/providers/Microsoft.Network/privateDnsZones/privatelink.vaultcore.azure.net \
  --zone-name privatelink.vaultcore.azure.net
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
# Link the private DNS zone to the VNet
az network private-dns link vnet create \
  --resource-group myRG \
  --zone-name "privatelink.vaultcore.azure.net" \
  --name myVNetLink \
  --virtual-network myVNet \
  --registration-enabled false
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

## Approving a Private Endpoint Connection

For services with manual approval, the connection must be approved by the resource owner.

```bash
# List pending private endpoint connections on a Key Vault
az network private-endpoint-connection list \
  --resource-group myRG \
  --name myKeyVault \
  --type Microsoft.KeyVault/vaults \
  --output table

# Approve a pending connection
az network private-endpoint-connection approve \
  --resource-group myRG \
  --resource-name myKeyVault \
  --name <connection-name> \
  --type Microsoft.KeyVault/vaults \
  --description "Approved by infra team"

# Reject a connection
az network private-endpoint-connection reject \
  --resource-group myRG \
  --resource-name myKeyVault \
  --name <connection-name> \
  --type Microsoft.KeyVault/vaults \
  --description "Rejected - not approved"
```

## Network Policy for Private Endpoints

```bash
# Verify network policies are disabled on the subnet
az network vnet subnet show \
  --resource-group myRG \
  --vnet-name myVNet \
  --name mySubnet \
  --query privateEndpointNetworkPolicies \
  --output tsv

# List all private endpoints in a resource group
az network private-endpoint list \
  --resource-group myRG \
  --output table

# Show private endpoint NIC and IP
az network private-endpoint show \
  --resource-group myRG \
  --name pe-keyvault \
  --query "customDnsConfigs" \
  --output json
```

## Verification

```bash
# From a VM in the VNet, verify DNS resolves to private IP
# ssh into VM, then:
nslookup myKeyVault.vault.azure.net
# The address must match this private connection. Looking private isn't enough
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `** server can't find myKeyVault.vault.azure.net: NXDOMAIN` | **Don't link a zone just to clear this error.** It affects **every** name in that zone. With the network team, check that the connection is approved. Then check the exact zone name, record, existing links, custom DNS servers and fallback setting. Follow Microsoft's guide, and get approval before you change a record or link. For Azure Key Vault, Microsoft says the zone must be called exactly `privatelink.vaultcore.azure.net`. |
    | `Non-authoritative answer: Name: myKeyVault.vault.azure.net Address: 52.xxx.xxx.xxx` | **Don't link a zone just to clear this error.** It affects **every** name in that zone. With the network team, check that the connection is approved. Then check the exact zone name, record, existing links, custom DNS servers and fallback setting. Follow Microsoft's guide, and get approval before you change a record or link. For Azure Key Vault, Microsoft says the zone must be called exactly `privatelink.vaultcore.azure.net`. |