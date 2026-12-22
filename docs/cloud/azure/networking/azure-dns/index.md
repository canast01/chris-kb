---
tags:
  - azure
  - networking
description: "Azure DNS: host a public domain and move it without downtime, private zones for your networks, names between office and Azure, and protection from mistakes."
---
# Azure DNS

<div class="kb-summary">
Azure DNS keeps your names: public ones for the internet, and private ones that only your networks can see.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

o: "Server in\nthe office"
d: "Office DNS"
r: "DNS Private\nResolver"
z: "Private zone\ncorp.example.internal"
v: "VM in Azure"

o -> d -> r: "forwards"
r -> z
v -> z: "asks directly"
```

## Public domain

```bash
az network dns zone create --resource-group <rg> --name example.com
az network dns record-set a add-record --resource-group <rg> --zone-name example.com --record-set-name www --ipv4-address 203.0.113.10
az network dns record-set cname set-record --resource-group <rg> --zone-name example.com --record-set-name shop --cname shop.azurefd.net
az network dns record-set txt add-record --resource-group <rg> --zone-name example.com --record-set-name @ --value "v=spf1 -all"
```

Azure isn't a shop for domains here: you buy the name somewhere else, and point it to Azure.

### Move a domain without downtime

1. Create the zone in Azure and copy **all** records. Mail is often forgotten: MX, SPF, DKIM, DMARC. A zone file can be imported: `az network dns zone import`.
2. Test directly with a server of Azure, before anybody else uses it:

```bash
az network dns zone show --resource-group <rg> --name example.com --query nameServers --output tsv
dig @ns1-01.azure-dns.com www.example.com
```

3. Is DNSSEC on at the old provider? Turn it off first, and wait until the DS record has disappeared everywhere. Otherwise the domain fails.
4. Enter **all four** name servers at the company where you bought the domain.
5. Leave the old zone for at least two more days.

### Names without a target

If you delete a website but leave its CNAME, a stranger can take over the name in Azure and show their own page under your domain. **Always delete the DNS record first.** For Azure addresses, use alias records. They point to the resource and not to its address:

```bash
az network dns record-set a create --resource-group <rg> --zone-name example.com --name app --target-resource <public-ip-id>
```

## Private zone

```bash
az network private-dns zone create --resource-group <rg> --name corp.example.internal
az network private-dns link vnet create --resource-group <rg> --zone-name corp.example.internal --name link-app \
  --virtual-network <vnet-id> --registration-enabled true
az network private-dns record-set a add-record --resource-group <rg> --zone-name corp.example.internal --record-set-name db --ipv4-address 10.100.9.4
```

- Only networks with a **link** see the zone. A connection between networks (peering) isn't enough.
- With `--registration-enabled true`, VMs enter themselves. A network can do that in only one zone.
- Don't use names ending in `.local`; they make trouble with Mac and Linux.

## Office and Azure

Servers in the office can't ask `168.63.129.16`. You need an **Azure DNS Private Resolver**:

| Direction | Needs |
|---|---|
| Office asks for names in Azure | Inbound endpoint. The office DNS forwards to its address |
| Azure asks for names in the office | Outbound endpoint and a list of rules |

Each endpoint needs its own subnet, at least `/28`. In the office, forward the **public** name, for example `blob.core.windows.net`, and not `privatelink.blob.core.windows.net`.

## Protect it

- A lock prevents that somebody deletes the zone: `az lock create --name keep --lock-type CanNotDelete --resource <zone-id>`. With this lock, single records can't be deleted either.
- Give the role "DNS Zone Contributor" only for the zone, and not for the subscription.
- Keep a copy: `az network dns zone export --resource-group <rg> --name example.com --file-name example.com.zone`.

## A name doesn't work

```bash
dig www.example.com +short              # what do I get?
dig @ns1-01.azure-dns.com www.example.com   # what does Azure say?
dig NS example.com +short               # who is responsible?
nslookup db.corp.example.internal 168.63.129.16   # private: only inside a VM
```

| Problem | Cause | Solution |
|---|---|---|
| Azure is right, others not | Old answer is still stored | Wait until the TTL has passed. Set it to 300 the day before a change |
| Name servers are different | Domain points somewhere else | Correct it where you bought the domain |
| Private name isn't found | No link, or own DNS server doesn't forward | Link, or forward to `168.63.129.16` |
| Private zone exists, some public names no longer work | A zone with the same name hides the public one | Enter the missing names there too |

## Sources

- [Move a domain](https://learn.microsoft.com/azure/dns/dns-delegate-domain-azure-dns)
- [Private zones](https://learn.microsoft.com/azure/dns/private-dns-overview)
- [Private Resolver](https://learn.microsoft.com/azure/dns/dns-private-resolver-overview)
- [Prevent takeover of names](https://learn.microsoft.com/azure/security/fundamentals/subdomain-takeover)

## See also

- [Private Endpoints](../private-endpoints/index.md)
- [Virtual Network](../virtual-network/index.md)
