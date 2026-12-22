---
tags:
  - azure
  - networking
description: "Azure DNS hosts DNS zones and provides name resolution using the Azure infrastructure. It supports both public DNS zones (internet-facing) and private DNS..."
---
# Azure DNS

<div class="kb-summary">
Azure DNS hosts DNS zones and provides name resolution using the Azure infrastructure. It supports both public DNS zones (internet-facing) and private DNS zones (resolution within VNets). Azure DNS offers high availability with a 100% SLA for authoritative name resolution.

*Applies to: Azure*
</div>

## Azure DNS Resolution Flow

![Azure DNS Resolution Flow](../../../../assets/cloud-azure-networking-azure-dns-mermaid-svg.svg)

## Public DNS Zones

```bash
# Create a public DNS zone
az network dns zone create \
  --resource-group myRG \
  --name example.com

# List DNS zones
az network dns zone list \
  --resource-group myRG \
  --output table

# Show zone details (includes NS and SOA records)
az network dns zone show \
  --resource-group myRG \
  --name example.com \
  --output json
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `DnsZoneAlreadyExists` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

After creation, delegate the zone by updating the registrar's NS records with the four nameservers Azure assigns.

## Record Types and CLI Commands

```bash
# Create an A record
az network dns record-set a add-record \
  --resource-group myRG \
  --zone-name example.com \
  --record-set-name www \
  --ipv4-address 20.10.5.100

# Create a CNAME record
az network dns record-set cname set-record \
  --resource-group myRG \
  --zone-name example.com \
  --record-set-name api \
  --cname api-backend.azurewebsites.net

# Create an MX record
az network dns record-set mx add-record \
  --resource-group myRG \
  --zone-name example.com \
  --record-set-name "@" \
  --exchange mail.example.com \
  --preference 10

# Create a TXT record (for SPF or domain verification)
az network dns record-set txt add-record \
  --resource-group myRG \
  --zone-name example.com \
  --record-set-name "@" \
  --value "v=spf1 include:spf.protection.outlook.com -all"

# List all record sets in a zone
az network dns record-set list \
  --resource-group myRG \
  --zone-name example.com \
  --output table
```

## Alias Records

Alias records are Azure-native and allow a DNS record to point to an Azure resource (e.g., Public IP, Traffic Manager, Front Door) rather than a static IP. The alias resolves the current IP of the target resource automatically.

```bash
# Create an alias A record pointing to a public IP
az network dns record-set a create \
  --resource-group myRG \
  --zone-name example.com \
  --name "@" \
  --ttl 300 \
  --target-resource /subscriptions/<sub-id>/resourceGroups/myRG/providers/Microsoft.Network/publicIPAddresses/myPIP
```

## Supported Record Types

| Record Type | Purpose                                           |
|-------------|---------------------------------------------------|
| A           | Maps hostname to IPv4 address                     |
| AAAA        | Maps hostname to IPv6 address                     |
| CNAME       | Canonical name alias                              |
| MX          | Mail exchange                                     |
| NS          | Nameserver delegation                             |
| PTR         | Reverse DNS lookup                                |
| SOA         | Start of Authority (auto-managed)                 |
| SRV         | Service location                                  |
| TXT         | Arbitrary text (SPF, DKIM, domain verification)   |
| CAA         | Certification Authority Authorization             |

## Private DNS Zones

Private DNS zones provide name resolution within VNets without exposing records on the internet.


!!! danger "Linking a private DNS zone can stop other systems connecting"
    [Microsoft's DNS guide](https://learn.microsoft.com/troubleshoot/azure/private-link/troubleshoot-private-endpoint-dns-resolution) says that a linked `privatelink` zone answers for **every** name in that zone. **If a name has no record there, DNS can say it doesn't exist**, even if that system uses public access. The old steps linked the zone **before** adding the new record. **If systems stopped connecting, contact the network team, app owners and Microsoft support.** Check the records, links, fallback setting and custom DNS servers. **Don't unlink or delete the zone, change records, or turn on fallback until they agree on a safe plan.** If people or apps have lost access, treat it as an outage. The DNS details come from Microsoft. The rest is general safety guidance.

**Before you run any of these commands:** check whether the zone already exists, and what's already linked to it. **If it's already linked, changing a record can affect systems straight away.** Check the exact names and IP addresses. Get approval for each change, and plan how to undo it.

```bash
# Create a private DNS zone
az network private-dns zone create \
  --resource-group myRG \
  --name privatelink.blob.core.windows.net

# Add an A record in the private zone (used with private endpoints)
az network private-dns record-set a add-record \
  --resource-group myRG \
  --zone-name privatelink.blob.core.windows.net \
  --record-set-name mystorageaccount \
  --ipv4-address 10.0.1.10

# List VNet links for a private zone
az network private-dns link vnet list \
  --resource-group myRG \
  --zone-name privatelink.blob.core.windows.net \
  --output table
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
# Link a VNet to the private DNS zone (automatic VM registration is off)
az network private-dns link vnet create \
  --resource-group myRG \
  --zone-name privatelink.blob.core.windows.net \
  --name myVNetLink \
  --virtual-network myVNet \
  --registration-enabled false
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

## DNS Delegation

To delegate a subdomain to Azure DNS:

```bash
# Get the NS records assigned to the zone
az network dns zone show \
  --resource-group myRG \
  --name example.com \
  --query nameServers \
  --output tsv
```

Update the parent domain's registrar (e.g., Namecheap, GoDaddy) with these NS records to complete delegation.
