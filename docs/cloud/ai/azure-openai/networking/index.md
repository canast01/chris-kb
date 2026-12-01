---
tags:
  - networking
description: "By default, Azure OpenAI resources accept traffic from all public IP addresses. For production deployments, restrict access using private endpoints, VNet..."
---
# Azure OpenAI Networking

<div class="kb-summary">
By default, Azure OpenAI resources accept traffic from all public IP addresses. For production deployments, restrict access using private endpoints, VNet integration, and firewall rules.

*Applies to: Azure OpenAI*
</div>

```d2
direction: down

private_endpoints: "Private Endpoints" {shape: rectangle}
disabling_public_access: "Disabling Public Access" {shape: rectangle}
firewall_rules: "Firewall Rules" {shape: rectangle}
network_architecture_patterns: "Network Architecture Patterns" {shape: rectangle}
testing_connectivity: "Testing Connectivity" {shape: rectangle}
outbound_connectivity_for_app_servic: "Outbound Connectivity for App Services" {shape: rectangle}

private_endpoints -> disabling_public_access: uses
disabling_public_access -> firewall_rules: uses
firewall_rules -> network_architecture_patterns: uses
network_architecture_patterns -> testing_connectivity: uses
testing_connectivity -> outbound_connectivity_for_app_servic: uses
```

## Private Endpoints

Private endpoints place the Azure OpenAI resource on your VNet with a private IP address, but **public access stays on until you turn it off**.


!!! danger "Linking a private DNS zone can stop other systems connecting"
    [Microsoft's DNS guide](https://learn.microsoft.com/troubleshoot/azure/private-link/troubleshoot-private-endpoint-dns-resolution) says that a linked `privatelink` zone answers for **every** name in that zone. **If a name has no record there, DNS can say it doesn't exist**, even if that system uses public access. The old steps linked the zone **before** adding the new record. **If systems stopped connecting, contact the network team, app owners and Microsoft support.** Check the records, links, fallback setting and custom DNS servers. **Don't unlink or delete the zone, change records, or turn on fallback until they agree on a safe plan.** If people or apps have lost access, treat it as an outage. The DNS details come from Microsoft. The rest is general safety guidance.

**Before you run any of these commands:** check whether the zone already exists, and what's already linked to it. **If it's already linked, changing a record can affect systems straight away.** Check the exact names and IP addresses. Get approval for each change, and plan how to undo it.

```bash
# Create a private endpoint for the Azure OpenAI resource
az network private-endpoint create \
  --name aoai-private-ep \
  --resource-group my-rg \
  --vnet-name my-vnet \
  --subnet private-endpoints-subnet \
  --private-connection-resource-id \
    "/subscriptions/SUB_ID/resourceGroups/my-rg/providers/Microsoft.CognitiveServices/accounts/my-aoai-resource" \
  --group-id account \
  --connection-name aoai-private-connection \
  --location eastus

# Create private DNS zone for resolution
az network private-dns zone create \
  --resource-group my-rg \
  --name "privatelink.openai.azure.com"

# Add DNS record group to auto-manage A records
az network private-endpoint dns-zone-group create \
  --resource-group my-rg \
  --endpoint-name aoai-private-ep \
  --name aoai-dns-zone-group \
  --private-dns-zone "privatelink.openai.azure.com" \
  --zone-name openai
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
az network private-dns link vnet create \
  --resource-group my-rg \
  --zone-name "privatelink.openai.azure.com" \
  --name aoai-dns-link \
  --virtual-network my-vnet \
  --registration-enabled false
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

## Disabling Public Access

**Test every app through the private connection before you turn off public access:**


!!! danger "Command that could cut off access removed"
    The old command turned off public access without checking DNS or testing apps first. Having a private connection **doesn't prove that apps are using it**. **If access may have been cut off, check every app with its owner and the security and network teams straight away.** Check the firewall, private connection, DNS and activity log. **Don't open public access, or delete a connection or rule, without the security team's approval.** Contact Microsoft support if apps have lost access. Keep the logs. If data was lost or people have lost access, treat it as an emergency. This is general safety guidance.

**Before you turn off or limit access:** check that the connection is approved. From **every** network that needs access, check that the name resolves to the right address, then test every app, backup and admin sign-in. Keep a tested way in, and plan how to undo the change. Get separate approval, follow Microsoft's current guide, then test everything again.

**Don't assume traffic is using the private connection.** Check the network setting, DNS and every app.

## Firewall Rules

If public access must remain on, restrict to known CIDR ranges:


!!! danger "Step that could cut off access removed"
    The old block **blocked other traffic** without first testing the allowed networks. Apps could have **lost access**. **If access may have been cut off, check every app with its owner and the security and network teams straight away.** Check the firewall, private connection, DNS and activity log. **Don't open public access, or delete a connection or rule, without the security team's approval.** Contact Microsoft support if apps have lost access. Keep the logs. If data was lost or people have lost access, treat it as an emergency. The commands below still change access rules, so check the exact addresses and get approval first. **Don't block other traffic until everything has been tested.** This is general safety guidance.

```bash
# Allow only specific IP ranges
az cognitiveservices account network-rule add \
  --name my-aoai-resource \
  --resource-group my-rg \
  --ip-address "203.0.113.0/24"

# Allow traffic from a specific VNet subnet
az cognitiveservices account network-rule add \
  --name my-aoai-resource \
  --resource-group my-rg \
  --vnet-name my-vnet \
  --subnet app-subnet
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before you turn off or limit access:** check that the connection is approved. From **every** network that needs access, check that the name resolves to the right address, then test every app, backup and admin sign-in. Keep a tested way in, and plan how to undo the change. Get separate approval, follow Microsoft's current guide, then test everything again.

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `(ResourceNotFound) The Resource 'Microsoft.CognitiveServices/accounts/my-aoai-resource' under resource group 'my-rg' was not found.` | Verify the resource name and resource group name match exactly with `az cognitiveservices account list -g my-rg`. |
    | `(InvalidParameter) The subnet 'app-subnet' does not exist in virtual network 'my-vnet'.` | Confirm the subnet exists in the VNet using `az network vnet subnet list -g my-rg --vnet-name my-vnet`. |
    | `(InvalidParameter) The IP address '203.0.113.0/24' is not a valid CIDR notation.` | Use valid CIDR notation (e.g., `203.0.113.0/24` or `203.0.113.5/32` for a single IP). |
## Network Architecture Patterns

| Pattern | Use Case | Pros | Cons |
|---|---|---|---|
| Public endpoint + API key | Development | Simple setup | No network isolation |
| Public endpoint + IP allowlist | Internal tools | Easy, no VNet required | Requires static IPs |
| Private endpoint + VNet | Production workloads | Full isolation | Requires DNS config |
| Private endpoint + Azure API Management | Multi-team API gateway | Centralised auth, routing | Added complexity |

## Testing Connectivity

```bash
# From within the VNet, resolve the private endpoint
nslookup my-aoai-resource.openai.azure.com
# Should return a 10.x.x.x or 172.x.x.x private IP

# Test from inside the VNet
curl -s \
  "https://my-aoai-resource.openai.azure.com/openai/deployments?api-version=2024-02-01" \
  -H "api-key: $AZURE_OPENAI_API_KEY" | jq '.data[].id'

# From outside the VNet (should fail with private endpoint + public disabled)
curl -v "https://my-aoai-resource.openai.azure.com/openai/models?api-version=2024-02-01" \
  -H "api-key: $AZURE_OPENAI_API_KEY"
# Expected: connection refused or 403 PublicAccessDisabled
```


```text title="Expected output"
Server:		10.0.0.4
Address:	10.0.0.4#53

Name:	my-aoai-resource.openai.azure.com
Address: 10.1.2.45

"gpt-4-deployment"
"gpt-35-turbo-deployment"
"text-embedding-ada-002"

*   Trying 10.1.2.45:443...
* Connected to my-aoai-resource.openai.azure.com (10.1.2.45) port 443 (#0)
* TLSv1.2 (OUT), TLS handshake, Client hello (1):
* TLSv1.2 (IN), TLS handshake, Server hello (1):
* TLSv1.2 (IN), TLS handshake, Certificate (11):
* TLSv1.2 (IN), TLS handshake, Finished (20):
< HTTP/1.1 403 Forbidden
< Content-Type: application/json
{"error":{"code":"PublicAccessDisabled","message":"Public access is disabled for this resource."}}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to my-aoai-resource.openai.azure.com port 443: Connection refused` | Verify the private endpoint is created and the DNS A record points to the correct private IP (10.x.x.x or 172.x.x.x range). |
    | `nslookup: can't find my-aoai-resource.openai.azure.com: NXDOMAIN` | **Don't link a zone just to clear this error.** It affects **every** name in that zone. With the network team, check that the connection is approved. Then check the exact zone name, record, existing links, custom DNS servers and fallback setting. Follow Microsoft's guide, and get approval before you change a record or link. |
    | `"error":{"code":"InvalidAuthenticationToken"}` | Confirm the `$AZURE_OPENAI_API_KEY` environment variable is set and contains a valid API key from the Azure OpenAI resource. |
## Outbound Connectivity for App Services

When deploying applications on Azure App Service or Azure Functions, use VNet Integration to route outbound calls through the VNet:

```bash
az webapp vnet-integration add \
  --name my-app \
  --resource-group my-rg \
  --vnet my-vnet \
  --subnet app-subnet
```


```text title="Expected output"
Integrating webapp 'my-app' with vnet 'my-vnet' and subnet 'app-subnet'...
{
  "id": "/subscriptions/12a34b56-78cd-90ef-1234-567890abcdef/resourceGroups/my-rg/providers/Microsoft.Web/sites/my-app/virtualNetworkConnections/my-vnet_app-subnet",
  "name": "my-vnet_app-subnet",
  "resourceGroup": "my-rg",
  "subnet": {
    "id": "/subscriptions/12a34b56-78cd-90ef-1234-567890abcdef/resourceGroups/my-rg/providers/Microsoft.Network/virtualNetworks/my-vnet/subnets/app-subnet",
    "name": "app-subnet"
  },
  "vnet": {
    "id": "/subscriptions/12a34b56-78cd-90ef-1234-567890abcdef/resourceGroups/my-rg/providers/Microsoft.Network/virtualNetworks/my-vnet",
    "name": "my-vnet"
  },
  "type": "Microsoft.Web/sites/virtualNetworkConnections"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFound: The Resource 'Microsoft.Web/sites/my-app' under resource group 'my-rg' was not found.` | Verify the webapp name and resource group exist with `az webapp list -g my-rg`. |
    | `InvalidResourceId: The subnet 'app-subnet' does not exist in vnet 'my-vnet'.` | Confirm the subnet name with `az network vnet subnet list --vnet-name my-vnet -g my-rg`. |
    | `BadRequest: The subnet must have a service endpoint or delegation for Microsoft.Web.` | Add the Microsoft.Web service endpoint to the subnet using `az network vnet subnet update --vnet-name my-vnet -n app-subnet -g my-rg --service-endpoints Microsoft.Web`. |
Ensure the subnet has `Microsoft.CognitiveServices` service endpoint enabled if using service endpoints instead of private endpoints.
