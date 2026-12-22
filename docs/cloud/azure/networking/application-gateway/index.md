---
tags:
  - azure
  - networking
description: "Azure Application Gateway v2: subnet and rules, certificates from Key Vault, web application firewall, find out why a backend is unhealthy, and error 502."
---
# Application Gateway

<div class="kb-summary">
Application Gateway receives web requests, looks at the address in them, and sends them to the right server. With WAF it also blocks attacks.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

u: "User"
gw: "Application Gateway" {
  l: "Listener\nport 443"
  w: "WAF"
  r: "Rule"
}
a: "Servers for /shop"
b: "Servers for /api"

u -> gw.l -> gw.w -> gw.r
gw.r -> a: "/shop"
gw.r -> b: "/api"
```

## The parts

| Part | Job |
|---|---|
| Frontend | The address that users see |
| Listener | Waits on a port for a name, for example `shop.example.com`. Has the certificate |
| Rule | Which request goes where, by name or path |
| Backend pool | Your servers |
| Backend settings | Port, protocol, time limit, which host name is sent |
| Health probe | Asks servers whether they work |

Use only **v2**: `Standard_v2` or `WAF_v2`. Version 1 was retired on April 28, 2026. It has no support and can stop at any time: [change now](https://learn.microsoft.com/azure/application-gateway/migrate-v1-v2).

## The subnet

- Only for Application Gateway. `/24` is recommended.
- If it has a [network security group](../network-security-groups/index.md), it must allow **inbound**: your users on 80 and 443, the tag `GatewayManager` on ports **65200-65535**, and `AzureLoadBalancer`. Without that, the gateway fails.
- Outbound to the internet must be open.

There's a [private deployment](https://learn.microsoft.com/azure/application-gateway/application-gateway-private-deployment) with fewer of these conditions.

## Create

```bash
az network public-ip create --resource-group <rg> --name <ip> --sku Standard --zone 1 2 3
az network application-gateway waf-policy create --resource-group <rg> --name <waf>
az network application-gateway create --resource-group <rg> --name <gw> --sku WAF_v2 \
  --min-capacity 2 --max-capacity 10 --zones 1 2 3 --vnet-name <vnet> --subnet <subnet> \
  --public-ip-address <ip> --waf-policy <waf> --priority 100 --servers 10.100.8.4 10.100.8.5
```

This makes a simple gateway for HTTP. Then add HTTPS. With `--min-capacity 0` it's cheaper, but slow when many users come at once. For production, take at least 2.

## Certificate from Key Vault

1. Put the certificate into Key Vault.
2. Give the gateway a managed identity with the role **Key Vault Secrets User**.
3. Connect it **without a version** in the address:

```bash
az network application-gateway ssl-cert create --resource-group <rg> --gateway-name <gw> --name shop \
  --key-vault-secret-id https://<vault>.vault.azure.net/secrets/shop
```

The gateway looks every four hours whether there's a new one. With a version in the address, it would never change, and one day it would expire.

Set the TLS policy to a present one, with at least TLS 1.2:

```bash
az network application-gateway ssl-policy set --resource-group <rg> --gateway-name <gw> \
  --policy-type Predefined --name AppGwSslPolicy20220101
```

## Web application firewall

| Mode | What it does |
|---|---|
| Detection | Only writes to the log. **Blocks nothing** |
| Prevention | Blocks |

1. Start with Detection, for one or two weeks.
2. Read what would have been blocked, and make exact exceptions for false alarms. Don't turn off whole groups of rules.
3. Change to Prevention.

```bash
az network application-gateway waf-policy policy-setting update --resource-group <rg> --policy-name <waf> --mode Prevention --state Enabled
```

Many old gateways stay in Detection for years. Check yours. The old way of setting up WAF, without a policy, ends on March 15, 2027: [change to a policy](https://learn.microsoft.com/azure/web-application-firewall/ag/upgrade-ag-waf-policy).

## Users see "502 Bad Gateway"

It means that no server gives a good answer. First look here:

```bash
az network application-gateway show-backend-health --resource-group <rg> --name <gw> \
  --query "backendAddressPools[].backendHttpSettingsCollection[].servers[].{server:address, health:health, why:healthProbeLog}" --output table
```

| Message or sign | Cause | Solution |
|---|---|---|
| Status code 404, 401 or 302 | The probe asks for `/` and the page needs a sign-in | Own probe with a page like `/health` |
| Status code 404 with App Service | Wrong host name | Take the host name from the backend |
| Timeout | Network security group, route, firewall in the server | Allow the subnet of the gateway |
| Certificate name doesn't match | Backend certificate is for another name | Set the right host name |
| Certificate isn't trusted | Own certificate authority | Upload the root certificate |
| `Unknown` for all | Rules or routes of the gateway subnet, or DNS | Ports 65200-65535, `0.0.0.0/0` |
| Healthy, but still sometimes 502 | Answer takes too long | Longer time limit in the backend settings, or a faster application |

## Watch it

Set alerts for: unhealthy servers, answers with 5xx, capacity near the maximum, and days until the certificate expires. Send the logs to a workspace; without them you can't see why WAF blocked somebody.

## Sources

- [Overview](https://learn.microsoft.com/azure/application-gateway/overview-v2)
- [Subnet and rules](https://learn.microsoft.com/azure/application-gateway/configuration-infrastructure)
- [Key Vault certificates](https://learn.microsoft.com/azure/application-gateway/key-vault-certs)
- [Backend health](https://learn.microsoft.com/azure/application-gateway/application-gateway-backend-health-troubleshooting)
- [WAF](https://learn.microsoft.com/azure/web-application-firewall/ag/ag-overview)

## See also

- [Load Balancer](../load-balancer/index.md)
- [Network Security Groups](../network-security-groups/index.md)
