---
tags:
  - azure
  - networking
description: "Azure private endpoints: create one with the right DNS zone, reach it from the office, turn off public access in the right order, and solve the DNS problems."
---
# Private Endpoints

<div class="kb-summary">
A private endpoint gives an Azure service, for example a storage account, an address in your own network. Then you can turn off its access from the internet.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

vm: "VM"
dns: "Private zone\nprivatelink.blob..."
pe: "Private endpoint\n10.100.10.4"
st: "Storage account"
net: "Internet"

vm -> dns: "1 which address?"
vm -> pe -> st: "2 connection"
net -> st: "blocked" {style.stroke-dash: 4}
```

## DNS is the difficult part

The program still uses the normal name `account.blob.core.windows.net`. The certificate is only valid for this one. So DNS must return the **private** address inside, and that's where most mistakes happen.

| Who asks | Should get |
|---|---|
| VM in your network | `10.100.10.4` |
| Somebody on the internet | Public address |

## Create

```bash
# 1. Endpoint
az network private-endpoint create --resource-group <rg> --name pe-<account> --vnet-name <vnet> --subnet endpoints \
  --private-connection-resource-id <storage-id> --group-id blob --connection-name <account>

# 2. Zone, once for the whole company
az network private-dns zone create --resource-group <rg-dns> --name privatelink.blob.core.windows.net

# 3. Link to every network that should use it
az network private-dns link vnet create --resource-group <rg-dns> --zone-name privatelink.blob.core.windows.net \
  --name link-<vnet> --virtual-network <vnet-id> --registration-enabled false

# 4. Azure writes the record and keeps it up to date
az network private-endpoint dns-zone-group create --resource-group <rg> --endpoint-name pe-<account> \
  --name default --zone-name blob --private-dns-zone <zone-id>
```

Don't enter the address by hand. With step 4 it's also removed when somebody deletes the endpoint.

**One zone only.** If each team makes its own zone with the same name, some servers find only some of the services. Create the zones once, in a central group, and link them to all networks.

## Which name?

| Service | `--group-id` | Zone |
|---|---|---|
| Blob storage | `blob` | `privatelink.blob.core.windows.net` |
| Data Lake | `dfs`, and also `blob` | `privatelink.dfs.core.windows.net` |
| Azure Files | `file` | `privatelink.file.core.windows.net` |
| Key Vault | `vault` | `privatelink.vaultcore.azure.net` |
| SQL Database | `sqlServer` | `privatelink.database.windows.net` |
| Container Registry | `registry` | `privatelink.azurecr.io` |
| App Service | `sites` | `privatelink.azurewebsites.net` |

Complete list: [DNS zones of all services](https://learn.microsoft.com/azure/private-link/private-endpoint-dns). A storage account needs **one endpoint for each kind** that you use.

## Turn off public access

Only in this order:

1. Endpoint and DNS are ready.
2. Test from **every** place that uses the service: servers, office, build pipelines, functions.
3. Read the logs of the service: does anybody still come from a public address?
4. Then turn off public access at the service, under **Networking**.
5. Watch for a day. To go back, turn it on again.

The endpoint alone **doesn't close** the public way.

## Test

```bash
nslookup <account>.blob.core.windows.net     # must show 10.x
nc -vz <account>.blob.core.windows.net 443   # must say "succeeded" or "open"
az network private-endpoint show --resource-group <rg> --name pe-<account> \
  --query "{state:privateLinkServiceConnections[0].privateLinkServiceConnectionState.status, dns:customDnsConfigs}"
```

The state must be `Approved`. If the service belongs to somebody else, they must first accept it.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Name shows a public address | Network has no link to the zone | Step 3 |
| The same, and you have your own DNS servers | They don't forward | Forward to `168.63.129.16`, or to the [Private Resolver](../azure-dns/index.md) |
| Office gets the public address | Office DNS doesn't ask Azure | Forward `blob.core.windows.net` to the inbound endpoint |
| `403` although the name is right | Missing role, not the network | Give the role |
| Name isn't found at all (`NXDOMAIN`) | Zone is linked, but the service of another company has an endpoint too | [Fallback to internet](https://learn.microsoft.com/azure/dns/private-dns-fallback) at the link |
| Certificate error | Somebody uses the address or the `privatelink` name | Use the normal name |

## Rules and routes

By default, network security groups and routes of the subnet **don't apply** to private endpoints. To turn them on:

```bash
az network vnet subnet update --resource-group <rg> --vnet-name <vnet> --name endpoints --private-endpoint-network-policies Enabled
```

You don't have to do anything there to create an endpoint. Older guides say something different.

## Sources

- [What is a private endpoint?](https://learn.microsoft.com/azure/private-link/private-endpoint-overview)
- [DNS zones](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)
- [DNS with office and hub](https://learn.microsoft.com/azure/private-link/private-endpoint-dns-integration)
- [Rules for private endpoints](https://learn.microsoft.com/azure/private-link/disable-private-endpoint-network-policy)

## See also

- [Azure DNS](../azure-dns/index.md)
- [Route Tables](../route-tables/index.md)
