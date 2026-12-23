---
tags:
  - azure
  - security
description: "Azure Private Link: create a private endpoint, the DNS part that causes most errors, access from your own network, close public access, and find problems."
---
# Azure — Private Link

<div class="kb-summary">
A private endpoint gives a service such as storage or a database an address in your own network. Then you can close the door to the internet.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

vm: "VM or office"
dns: "Private DNS zone:\nname -> 10.1.4.5"
pe: "Private endpoint\n10.1.4.5"
s: "Storage, SQL,\nKey Vault"
net: "Internet"

vm -> dns: "1. name?"
vm -> pe: "2. connect"
pe -> s
net -> s: "blocked" {style.stroke-dash: 4}
```

## Before you begin

- **Network Contributor** for the subnet and the DNS zone, and rights on the service itself.
- Decide where the DNS zones are: **once** for the whole company, best in the hub. Several zones with the same name are the most common reason for problems.
- Each service part needs its own endpoint: for one storage account, for example, one for `blob` and one for `file`.

## Create

```bash
az network private-endpoint create --resource-group <rg> --name pe-<account>-blob --location <region> \
  --subnet <subnet-id> --private-connection-resource-id <storage-id> --group-id blob --connection-name <account>-blob

az network private-endpoint dns-zone-group create --resource-group <rg> --endpoint-name pe-<account>-blob --name default \
  --private-dns-zone <zone-id> --zone-name blob
```

The second command connects the endpoint with the DNS zone. Then Azure writes the entry itself and also removes it. **Don't write entries by hand.**

The zone must exist, and must be linked to each network that uses it:

```bash
az network private-dns zone create --resource-group <dns-rg> --name privatelink.blob.core.windows.net
az network private-dns link vnet create --resource-group <dns-rg> --zone-name privatelink.blob.core.windows.net \
  --name hub --virtual-network <vnet-id> --registration-enabled false
```

## Names of the zones

| Service | `group-id` | Zone |
|---|---|---|
| Storage, blob | `blob` | `privatelink.blob.core.windows.net` |
| Storage, files | `file` | `privatelink.file.core.windows.net` |
| Data Lake | `dfs` and `blob` | `privatelink.dfs.core.windows.net` |
| SQL Database | `sqlServer` | `privatelink.database.windows.net` |
| Key Vault | `vault` | `privatelink.vaultcore.azure.net` |
| App Service | `sites` | `privatelink.azurewebsites.net` |
| Container Registry | `registry` | `privatelink.azurecr.io` |

What a service offers: `az network private-link-resource list --id <resource-id> --output table`.

## From your own network

Servers in the office ask your own DNS. It doesn't know the private zone. So:

1. In Azure, a **DNS Private Resolver** with an incoming endpoint in the hub.
2. In your own DNS, a forwarding rule for `blob.core.windows.net` (**without** `privatelink`) to its address.

`168.63.129.16` works only from inside Azure. Entering it in your own DNS doesn't help. More: [Azure DNS](../../networking/azure-dns/index.md).

## Close the door

An endpoint alone **doesn't close anything**. The service can still be reached from the internet. First test, then under **Networking** choose **Disable public access**. After that, look whether something came from outside in the last days: portals, pipelines, backups, colleagues at home.

## Test

```bash
nslookup <account>.blob.core.windows.net
curl -sS -o /dev/null -w '%{remote_ip} %{http_code}\n' https://<account>.blob.core.windows.net/
```

The address must be from your network. `400` or `403` as the answer is fine here: it was reached. A `ping` never works.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Name gives a public address | Zone isn't linked to this network, or own DNS | Link; forwarding |
| Name isn't found at all | Zone exists and is linked, but has no entry for this account | Create the zone group |
| It works in one network, but not in another | Second zone with the same name | Use only one zone |
| Address is right, no connection | Security group, route through a firewall, no peering | [Network Watcher](../../networking/network-watcher/index.md) |
| State is *Pending* | Owner of the service must agree | **Networking** → **Private endpoint connections** → **Approve** |
| Security group has no effect | *Network policies* are off for the subnet | `az network vnet subnet update ... --private-endpoint-network-policies Enabled` |
| Another company's storage can't be reached any more | They also have an endpoint, and your empty zone answers | In the link, `--resolution-policy NxDomainRedirect` |

## Private endpoint or service endpoint?

| | Private endpoint | Service endpoint |
|---|---|---|
| Address in your network | Yes | No |
| From the office through VPN | Yes | No |
| Only **this** account reachable | Yes | Only with extra policies |
| Costs | Per hour and GB | None |

## Sources

- [Private endpoints](https://learn.microsoft.com/azure/private-link/private-endpoint-overview)
- [All DNS zones](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)
- [Find problems](https://learn.microsoft.com/azure/private-link/troubleshoot-private-link-connectivity)

## See also

- [Azure DNS](../../networking/azure-dns/index.md)
- [Private Endpoints for Storage](../../storage/private-endpoints/index.md)
