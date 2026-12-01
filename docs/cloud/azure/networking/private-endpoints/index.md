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
direction: right

appVM: "Application VM\nin VNet" {shape: rectangle}
privDNS: "Private DNS Zone\nprivatelink.vaultcore.azure.net" {shape: rectangle}
pe: "Private Endpoint\nprivate IP from VNet" {shape: rectangle}
subnet: "VNet Subnet\nprivate-endpoint-network-policies = disabled" {shape: rectangle}
paasService: "Azure PaaS Service\nKey Vault · Storage · SQL" {shape: rectangle}

appVM -> privDNS
privDNS -> pe
appVM -> subnet
subnet -> pe
pe -> paasService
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


```text title="Expected output"
{
  "etag": "W/\"8f4c2a1b-9e3d-4f7a-b2c1-5d8e9a0f3c2b\"",
  "id": "/subscriptions/12345678-1234-1234-1234-123456789012/resourceGroups/myRG/providers/Microsoft.Network/virtualNetworks/myVNet/subnets/mySubnet",
  "name": "mySubnet",
  "privateEndpointNetworkPolicies": "Disabled",
  "privateLinkServiceNetworkPolicies": "Enabled",
  "provisioningState": "Succeeded"
}
{
  "id": "/subscriptions/12345678-1234-1234-1234-123456789012/resourceGroups/myRG/providers/Microsoft.Network/privateEndpoints/pe-keyvault",
  "location": "eastus",
  "name": "pe-keyvault",
  "networkInterfaces": [
    {
      "id": "/subscriptions/12345678-1234-1234-1234-123456789012/resourceGroups/myRG/providers/Microsoft.Network/networkInterfaces/pe-keyvault.nic.a1b2c3d4",
      "resourceGroup": "myRG"
    }
  ],
  "privateLinkServiceConnections": [
    {
      "groupIds": ["vault"],
      "name": "pe-kv-connection",
      "privateLinkServiceConnectionState": {
        "actionsRequired": "None",
        "description": "Auto-approved",
        "status": "Approved"
      },
      "provisioningState": "Succeeded"
    }
  ],
  "provisioningState": "Succeeded",
  "subnet": {
    "id": "/subscriptions/12345678-1234-1234-1234-123456789012/resourceGroups/myRG/providers/Microsoft.Network/virtualNetworks/myVNet/subnets/mySubnet"
  }
}
{
  "id": "/subscriptions/12345678-1234-1234-1234-123456789012/resourceGroups/myRG/providers/Microsoft.Network/privateEndpoints/pe-storage-blob",
  "location": "eastus",
  "name": "pe-storage-blob",
  "networkInterfaces": [
    {
      "id": "/subscriptions/12345678-1234-1234-1234-123456789012/resourceGroups/myRG/providers/Microsoft.Network/networkInterfaces/pe-storage-blob.nic.e5f6g7h8",
      "resourceGroup": "myRG"
    }
  ],
  "privateLinkServiceConnections": [
    {
      "groupIds": ["blob"],
      "name": "pe-storage-connection",
      "privateLinkServiceConnectionState": {
        "actionsRequired": "None",
        "description": "Auto-approved",
        "status": "Approved"
      },
      "provisioningState": "Succeeded"
    }
  ],
  "provisioningState": "Succeeded",
  "subnet": {
    "id": "/subscriptions/12345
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


!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFound: The Resource 'Microsoft.Network/privateEndpoints/pe-keyvault' under resource group 'myRG' was not found.` | Create the private endpoint `pe-keyvault` before creating the DNS zone group, or verify the endpoint name matches exactly. |
    | `InvalidResourceId: Provided resource id is invalid.` | Replace `<sub-id>` with your actual subscription ID from `az account show --query id -o tsv`. |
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


```text title="Expected output"
Name                                          Provisioning State    Connection State
--------------------------------------------  --------------------  ------------------
pe-conn-prod-eastus-20240115                  Succeeded             Pending
pe-conn-staging-westus-20240114               Succeeded             Pending
pe-conn-dev-eastus-20240110                   Succeeded             Approved

PrivateEndpointConnectionProperties:
  id: /subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourceGroups/myRG/providers/Microsoft.KeyVault/vaults/myKeyVault/privateEndpointConnections/pe-conn-prod-eastus-20240115
  name: pe-conn-prod-eastus-20240115
  type: Microsoft.Network/privateEndpointConnections
  provisioningState: Succeeded
  privateEndpoint:
    id: /subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourceGroups/myRG/providers/Microsoft.Network/privateEndpoints/pe-prod-eastus
  privateLinkServiceConnectionState:
    status: Approved
    description: Approved by infra team
    actionsRequired: None

PrivateEndpointConnectionProperties:
  id: /subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourceGroups/myRG/providers/Microsoft.KeyVault/vaults/myKeyVault/privateEndpointConnections/pe-conn-staging-westus-20240114
  name: pe-conn-staging-westus-20240114
  type: Microsoft.Network/privateEndpointConnections
  provisioningState: Succeeded
  privateLinkServiceConnectionState:
    status: Rejected
    description: Rejected - not approved
    actionsRequired: None
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFound: The Resource 'Microsoft.KeyVault/vaults/myKeyVault' under resource group 'myRG' was not found.` | Verify the Key Vault name and resource group name are correct using `az keyvault list --resource-group myRG`. |
    | `InvalidResourceName: The resource name '<connection-name>' is invalid or does not exist.` | Replace `<connection-name>` with the actual connection name from the list output (e.g., `pe-conn-prod-eastus-20240115`). |
    | `AuthorizationFailed: The client 'user@contoso.com' with object id 'a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d' does not have permission to perform action 'Microsoft.Network/privateEndpointConnections/write' over scope '/subscriptions/...'.` | Ensure your user account has the Network Contributor or Owner role on the Key Vault's resource group. |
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


```text title="Expected output"
Disabled
Name                ResourceGroup    PrivateLinkServiceId                                                                    PrivateEndpointId
------------------  ---------------  --------------------------------------------------------------------------------------  ------------------------------------
pe-keyvault         myRG             /subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourceGroups/myRG/providers/Micr...  /subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourceGroups/myRG/providers/Micr...
pe-storage          myRG             /subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourceGroups/myRG/providers/Micr...  /subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourceGroups/myRG/providers/Micr...
pe-sqldb            myRG             /subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourceGroups/myRG/providers/Micr...  /subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourceGroups/myRG/providers/Micr...
[
  {
    "fqdn": "keyvault.privatelink.vaultcore.azure.net",
    "ipAddresses": [
      "10.0.1.42"
    ]
  }
]
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `(ResourceNotFound) No registered resource provider found for location 'eastus' and API version '2021-02-01' for type 'subnets'.` | Verify the resource group name and VNet name are correct, and the subnet exists in the specified region. |
    | `(AuthorizationFailed) The client 'user@contoso.com' with object id 'a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d' does not have authorization to perform action 'Microsoft.Network/virtualNetworks/subnets/read'.` | Ensure your Azure account has Network Contributor or higher role assigned to the resource group. |
    | `(InvalidResourceName) The name 'pe-keyvault' is invalid. It must begin with a letter or underscore, contain only letters, numbers, underscores, and hyphens, and end with a letter or number.` | Rename the private endpoint to follow Azure naming conventions (alphanumeric, hyphens, and underscores only). |
## Verification

```bash
# From a VM in the VNet, verify DNS resolves to private IP
# ssh into VM, then:
nslookup myKeyVault.vault.azure.net
# The address must match this private connection. Looking private isn't enough
```


```text title="Expected output"
Server:         168.63.129.16
Address:        168.63.129.16#53

Non-authoritative answer:
Name:   myKeyVault.vault.azure.net
Address: 10.42.1.15
Address: 10.42.1.16
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `** server can't find myKeyVault.vault.azure.net: NXDOMAIN` | **Don't link a zone just to clear this error.** It affects **every** name in that zone. With the network team, check that the connection is approved. Then check the exact zone name, record, existing links, custom DNS servers and fallback setting. Follow Microsoft's guide, and get approval before you change a record or link. For Azure Key Vault, Microsoft says the zone must be called exactly `privatelink.vaultcore.azure.net`. |
    | `Non-authoritative answer: Name: myKeyVault.vault.azure.net Address: 52.xxx.xxx.xxx` | **Don't link a zone just to clear this error.** It affects **every** name in that zone. With the network team, check that the connection is approved. Then check the exact zone name, record, existing links, custom DNS servers and fallback setting. Follow Microsoft's guide, and get approval before you change a record or link. For Azure Key Vault, Microsoft says the zone must be called exactly `privatelink.vaultcore.azure.net`. |