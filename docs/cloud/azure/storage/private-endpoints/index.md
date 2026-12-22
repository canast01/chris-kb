---
tags:
  - azure
  - storage
description: "Private endpoints for Azure Storage: which ones you need, set up DNS, test from every network, close public access in the right order, and solve problems."
---
# Azure Storage Private Endpoints

<div class="kb-summary">
A private endpoint gives the storage account an address in your own network. Then you can close the door to the internet.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

vm: "VM or office"
dns: "Private DNS zone\nprivatelink.blob..."
pe: "Private endpoint\n10.0.5.4"
sa: "Storage account"
net: "Internet"

vm -> dns: "1. which address?"
vm -> pe: "2. connect"
pe -> sa
net -> sa: "closed"
```

## Which ones do you need?

One for **each service** that you use:

| Service | `--group-id` | DNS zone |
|---|---|---|
| Blob | `blob` | `privatelink.blob.core.windows.net` |
| Data Lake | `dfs` | `privatelink.dfs.core.windows.net` |
| Files | `file` | `privatelink.file.core.windows.net` |
| Queue | `queue` | `privatelink.queue.core.windows.net` |
| Table | `table` | `privatelink.table.core.windows.net` |

For Data Lake you need `dfs` **and** `blob`. Each endpoint costs money by the hour and by the amount of data.

## Set it up

```bash
ACCOUNT=$(az storage account show --resource-group <rg> --name <account> --query id --output tsv)

az network private-endpoint create --resource-group <rg> --name pe-<account>-blob \
  --vnet-name <vnet> --subnet <subnet> --private-connection-resource-id "$ACCOUNT" \
  --group-id blob --connection-name <account>-blob

az network private-dns zone create --resource-group <dns-rg> --name privatelink.blob.core.windows.net
az network private-dns link vnet create --resource-group <dns-rg> --zone-name privatelink.blob.core.windows.net \
  --name link-<vnet> --virtual-network <vnet-id> --registration-enabled false

az network private-endpoint dns-zone-group create --resource-group <rg> --endpoint-name pe-<account>-blob \
  --name default --zone-name blob --private-dns-zone <dns-zone-id>
```

Have **one** zone of each kind for the whole company, linked to all networks. Several zones with the same name are the most frequent reason for problems. The last command writes the address into the zone, and removes it again if you delete the endpoint.

## Test

Do this from **every** network that needs access: each VNet, the office, the VPN.

```bash
nslookup <account>.blob.core.windows.net      # must show a private address
curl -sS -o /dev/null -w '%{http_code} %{remote_ip}\n' https://<account>.blob.core.windows.net/
az storage blob list --auth-mode login --account-name <account> --container-name <container> --num-results 1 --output table
```

For `curl`, an error number such as 400 is fine: the service answered. Only the address counts. The last command shows that sign-in and rights work too.

Applications keep using the **normal name**, never `privatelink` and never the IP address. Otherwise the certificate doesn't match.

## Then close public access

1. Who still comes over the internet? Turn on resource logs, and look at `CallerIpAddress` for some weeks.
2. Think of backup, monitoring, build servers, partners and the portal on your PC.
3. Close it:

```bash
az storage account update --resource-group <rg> --name <account> --public-network-access Disabled
```

4. Test all applications. To go back, set it to `Enabled`.

The network rules of the account apply **only to the public address**, not to private endpoints. For those, use network security groups on the subnet.

## From the office

Your DNS server must ask Azure for these names. Send requests for `blob.core.windows.net` to an [Azure DNS Private Resolver](https://learn.microsoft.com/azure/dns/dns-private-resolver-overview) or a DNS server in Azure. The address 168.63.129.16 works **only inside** Azure.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Name shows a public address | Zone isn't linked, or another DNS server is used | Check link and DNS settings of the VNet |
| "Name doesn't exist" for an account **of another company** | Your zone doesn't know it, and doesn't ask further | Turn on "fallback to internet" for the link: `--resolution-policy NxDomainRedirect` |
| `403` although the address is private | Rights missing | Data role |
| Connection is "Pending" | The owner must agree | **Networking** → **Private endpoints** → **Approve** |
| Works from VNet A, not from B | No peering, or zone not linked to B | Check both |
| Data Lake: creating folders fails | Endpoint for `dfs` missing | Create it |

## Sources

- [Private endpoints for storage](https://learn.microsoft.com/azure/storage/common/storage-private-endpoints)
- [DNS zones](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)
- [Fallback to internet](https://learn.microsoft.com/azure/dns/private-dns-fallback)

## See also

- [Azure networking](../../networking/index.md)
- [Storage Accounts](../storage-accounts/index.md)
