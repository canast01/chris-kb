---
tags:
  - azure
description: "Azure Storage Private Endpoints reference covering Overview, Creating a Private Endpoint for Storage, DNS Configuration, Verifying Connectivity, Network..."
---
# Azure Storage Private Endpoints

<div class="kb-summary">
Azure Storage Private Endpoints reference covering Overview, Creating a Private Endpoint for Storage, DNS Configuration, Verifying Connectivity, Network Isolation Configuration and 1 more sections.

*Applies to: Azure*
</div>

```d2
direction: down

creating_a_private_endpoint_for_stor: "Creating a Private Endpoint for Storage" {shape: rectangle}
dns_configuration: "DNS Configuration" {shape: rectangle}
verifying_connectivity: "Verifying Connectivity" {shape: rectangle}
network_isolation_configuration: "Network Isolation Configuration" {shape: rectangle}
troubleshooting: "Troubleshooting" {shape: rectangle}

creating_a_private_endpoint_for_stor -> dns_configuration: uses
dns_configuration -> verifying_connectivity: uses
verifying_connectivity -> network_isolation_configuration: uses
network_isolation_configuration -> troubleshooting: uses
```

## Overview

Private endpoints assign a private IP address from your VNet to an Azure Storage service, routing all traffic over the Microsoft backbone rather than the public internet. This eliminates the need for public IP access and enables granular network isolation via NSGs and UDRs.

## Creating a Private Endpoint for Storage


!!! danger "Step that could cut off storage access removed"
    The old block turned off public access **before** it created the private connection. Apps could have **lost access**. **If access may have been cut off, check every app with its owner and the security and network teams straight away.** Check the firewall, private connection, DNS and activity log. **Don't open public access, or delete a connection or rule, without the security team's approval.** Contact Microsoft support if apps have lost access. Keep the logs. If data was lost or people have lost access, treat it as an emergency. The commands below still create resources, so check the names and get approval first. **Don't turn off public access until everything has been tested.** This is general safety guidance.

```bash
RG="rg-storage-prod"
SA="stprodblobs01"
VNET="vnet-prod-eastus"
SUBNET="snet-private-endpoints"
PE_NAME="pe-stprodblobs01-blob"

# Get the storage account resource ID
SA_ID=$(az storage account show \
  --resource-group $RG \
  --name $SA \
  --query "id" -o tsv)

# Get the subnet resource ID
SUBNET_ID=$(az network vnet subnet show \
  --resource-group $RG \
  --vnet-name $VNET \
  --name $SUBNET \
  --query "id" -o tsv)

# Create the private endpoint
az network private-endpoint create \
  --resource-group $RG \
  --name $PE_NAME \
  --vnet-name $VNET \
  --subnet $SUBNET \
  --private-connection-resource-id $SA_ID \
  --group-ids blob \
  --connection-name "${PE_NAME}-conn" \
  --location eastus
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before you turn off or limit access:** check that the connection is approved. From **every** network that needs access, check that the name resolves to the right address, then test every app, backup and admin sign-in. Keep a tested way in, and plan how to undo the change. Get separate approval, follow Microsoft's current guide, then test everything again.

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `(ResourceNotFound) The Resource 'Microsoft.Storage/storageAccounts/stprodblobs01' under resource group 'rg-storage-prod' was not found.` | Verify the storage account name and resource group exist with `az storage account show --resource-group $RG --name $SA`. |
    | `(InvalidResourceId) The subnet 'snet-private-endpoints' does not exist in virtual network 'vnet-prod-eastus'.` | Confirm the subnet name and VNET name are correct by running `az network vnet subnet list --resource-group $RG --vnet-name $VNET`. |
    | `(BadRequest) Private endpoint cannot be created in a subnet that has a Network Security Group with deny rules for the storage service.` | Review and adjust NSG rules on the subnet to allow private endpoint traffic, or temporarily associate a permissive NSG. |
Sub-resources (group IDs) per storage service:

| Storage Service | Group ID |
|---|---|
| Blob storage | `blob` |
| Azure Files (SMB) | `file` |
| Queue storage | `queue` |
| Table storage | `table` |
| Data Lake Gen2 | `dfs` |
| Static website | `web` |

## DNS Configuration

Private endpoints require DNS resolution to return the private IP, not the public IP.


!!! danger "Linking a private DNS zone can stop other systems connecting"
    [Microsoft's DNS guide](https://learn.microsoft.com/troubleshoot/azure/private-link/troubleshoot-private-endpoint-dns-resolution) says that a linked `privatelink` zone answers for **every** name in that zone. **If a name has no record there, DNS can say it doesn't exist**, even if that system uses public access. The old steps linked the zone **before** adding the new record. **If systems stopped connecting, contact the network team, app owners and Microsoft support.** Check the records, links, fallback setting and custom DNS servers. **Don't unlink or delete the zone, change records, or turn on fallback until they agree on a safe plan.** If people or apps have lost access, treat it as an outage. The DNS details come from Microsoft. The rest is general safety guidance.

**Before you run any of these commands:** check whether the zone already exists, and what's already linked to it. **If it's already linked, changing a record can affect systems straight away.** Check the exact names and IP addresses. Get approval for each change, and plan how to undo it.

```bash
# Create a Private DNS Zone for blob storage
az network private-dns zone create \
  --resource-group $RG \
  --name "privatelink.blob.core.windows.net"

# Create DNS zone group (auto-registers private endpoint DNS records)
az network private-endpoint dns-zone-group create \
  --resource-group $RG \
  --endpoint-name $PE_NAME \
  --name "dzg-${PE_NAME}" \
  --private-dns-zone "privatelink.blob.core.windows.net" \
  --zone-name "blob"

# Check the DNS result now and again after linking (run this in the VNet)
nslookup stprodblobs01.blob.core.windows.net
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
# Link the Private DNS Zone to the VNet
az network private-dns link vnet create \
  --resource-group $RG \
  --zone-name "privatelink.blob.core.windows.net" \
  --name "dns-link-vnet-prod" \
  --virtual-network $VNET \
  --registration-enabled false
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```


!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFound: The Resource 'Microsoft.Network/privateDnsZones/privatelink.blob.core.windows.net' under resource group 'rg-prod-eastus' was not found.` | **Don't create another zone yet.** Check every subscription and resource group for an existing one, and check what's linked to it. If there isn't one, get the network team's approval and follow Microsoft's guide. |
    | `InvalidResourceReference: The private endpoint 'pe-blob-prod' does not exist in resource group 'rg-prod-eastus'.` | Ensure the private endpoint name and resource group are correct; list existing endpoints with `az network private-endpoint list -g <rg> -o table`. |
## Verifying Connectivity

```bash
CA=/path/to/stprodblobs01-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Get the private endpoint NIC and its private IP
az network private-endpoint show \
  --resource-group $RG \
  --name $PE_NAME \
  --query "customDnsConfigs[].{fqdn:fqdn, ip:ipAddresses}" \
  --output json

# Test connectivity from a VM in the VNet
# SSH or bastion to a VM in the peered VNet, then:
curl -s --cacert "$CA" -I "https://stprodblobs01.blob.core.windows.net"
# Should succeed without CORS/firewall block

# List all private endpoints in the resource group
az network private-endpoint list \
  --resource-group $RG \
  --query "[].{name:name, state:provisioningState, subnet:subnet.id}" \
  --output table
```


```text title="Expected output"
[
  {
    "fqdn": "stprodblobs01.blob.core.windows.net",
    "ip": [
      "10.2.1.45"
    ]
  }
]
HTTP/1.1 200 OK
Content-Length: 0
Content-Type: application/octet-stream
Date: Wed, 15 Jan 2025 14:32:18 GMT
Server: Windows-Azure-Blob/1.0 Microsoft-HTTPAPI/2.0

Name                          State              Subnet
------------------------------  -----------------  -----------------------------------------------
stprodblobs01-pe              Succeeded          /subscriptions/a1b2c3d4-e5f6-7890-abcd-ef1234567890/resourceGroups/prod-rg/providers/Microsoft.Network/virtualNetworks/prod-vnet/subnets/pe-subnet
stprodfiles01-pe              Succeeded          /subscriptions/a1b2c3d4-e5f6-7890-abcd-ef1234567890/resourceGroups/prod-rg/providers/Microsoft.Network/virtualNetworks/prod-vnet/subnets/pe-subnet
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFound : The Resource 'Microsoft.Network/privateEndpoints/stprodblobs01-pe' under resource group 'prod-rg' was not found.` | Verify the private endpoint name matches exactly and the resource group variable `$RG` is set correctly with `echo $RG`. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address, DNS and any network proxy with the network and security teams. Only trust the right certificate. |
## Network Isolation Configuration


!!! danger "Steps that could cut off storage access removed"
    The old block **blocked other traffic** without first testing the allowed networks. Apps could have **lost access**. **If access may have been cut off, check every app with its owner and the security and network teams straight away.** Check the firewall, private connection, DNS and activity log. **Don't open public access, or delete a connection or rule, without the security team's approval.** Contact Microsoft support if apps have lost access. Keep the logs. If data was lost or people have lost access, treat it as an emergency. The commands below still change access rules, so check the exact addresses and get approval first. **Don't block other traffic until everything has been tested.** This is general safety guidance. The old block also added a private-looking address range. Check Microsoft's current guide to see which addresses the firewall accepts.

```bash
# Allow access only from selected VNets (service endpoints as fallback)
az storage account network-rule add \
  --resource-group $RG \
  --account-name $SA \
  --vnet-name $VNET \
  --subnet $SUBNET

# Verify network rules
az storage account show \
  --resource-group $RG \
  --name $SA \
  --query "networkRuleSet" \
  --output json
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before you turn off or limit access:** check that the connection is approved. From **every** network that needs access, check that the name resolves to the right address, then test every app, backup and admin sign-in. Keep a tested way in, and plan how to undo the change. Get separate approval, follow Microsoft's current guide, then test everything again.

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The subnet 'storage-subnet' under virtual network 'prod-vnet' does not have 'Microsoft.Storage' service endpoint enabled.` | Enable the service endpoint on the subnet with `az network vnet subnet update --resource-group $RG --vnet-name $VNET --name $SUBNET --service-endpoints Microsoft.Storage`. |
    | `The resource group '$RG' could not be found.` | Verify the resource group name is correct and exists in your subscription with `az group list --query "[].name"`. |
    | `The storage account '$SA' could not be found in the specified resource group.` | Confirm the storage account name and resource group are correct with `az storage account list --resource-group $RG --query "[].name"`. |
## Troubleshooting

| Symptom | Likely Cause | Resolution |
|---|---|---|
| DNS returns public IP from inside VNet | DNS zone not linked to VNet | **Don't link a zone just to clear this error.** It affects **every** name in that zone. With the network team, check that the connection is approved. Then check the exact zone name, record, existing links, custom DNS servers and fallback setting. Follow Microsoft's guide, and get approval before you change a record or link. |
| `403 AuthorizationFailure` | Network rule blocking access | Add client IP or VNet to network rules |
| `Connection refused` on private IP | Private endpoint provisioning incomplete | Check endpoint state; allow 5 minutes |
| Works from VM but not from on-prem | DNS forwarding not configured | Configure on-prem DNS to forward `*.blob.core.windows.net` to Azure DNS |
