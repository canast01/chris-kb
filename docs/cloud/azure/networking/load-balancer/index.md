---
tags:
  - azure
  - networking
description: "Azure Standard Load Balancer: public or internal, create it over all zones, health probes, way out to the internet, and why a server gets no traffic."
---
# Load Balancer

<div class="kb-summary">
The Azure load balancer spreads TCP and UDP connections over several servers. It's fast, but it doesn't look into the traffic.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

c: "Client"
lb: "Load balancer\n10.100.9.10:1433"
p: "Health probe"
a: "Server 1"
b: "Server 2"
x: "Server 3\n(sick)"

c -> lb
lb -> a
lb -> b
p -> x: "no answer" {style.stroke-dash: 4}
```

## Load balancer or Application Gateway?

| | Load Balancer | [Application Gateway](../application-gateway/index.md) |
|---|---|---|
| Works with | Any TCP and UDP | Web requests |
| Certificates, paths, protection from attacks | No | Yes |
| Sees the address of the client | Yes, the server sees it directly | In the header `X-Forwarded-For` |

There's only **Standard** now (and *Gateway* for special firewalls). Basic was retired on September 30, 2025: [change it](https://learn.microsoft.com/azure/load-balancer/load-balancer-basic-upgrade-guidance).

## Create an internal one

```bash
az network lb create --resource-group <rg> --name <lb> --sku Standard --vnet-name <vnet> --subnet <subnet> \
  --frontend-ip-name front --private-ip-address 10.100.9.10 --frontend-ip-zone 1 2 3 --backend-pool-name servers

az network lb probe create --resource-group <rg> --lb-name <lb> --name web --protocol Http --port 80 --path /health --interval 5

az network lb rule create --resource-group <rg> --lb-name <lb> --name web --protocol Tcp \
  --frontend-port 80 --backend-port 80 --frontend-ip-name front --backend-pool-name servers \
  --probe-name web --enable-tcp-reset true --idle-timeout 15

az network nic ip-config address-pool add --resource-group <rg> --nic-name <nic> --ip-config-name ipconfig1 \
  --lb-name <lb> --address-pool servers
```

For a public one, use `--public-ip-address` instead of the subnet.

- **Rules are needed.** The Standard load balancer blocks everything from outside until a [network security group](../network-security-groups/index.md) allows it.
- `--frontend-ip-zone 1 2 3` keeps the address alive if a zone fails.
- Normally each connection may go to another server. If a user must stay on the same one, set `--load-distribution SourceIP`. Better: write the application so that it doesn't matter.

## Health probe

- It comes from the address **168.63.129.16**. The firewall in the server must allow it.
- HTTP probes accept **only code 200**. A redirect to HTTPS (`301`) counts as sick.
- Let the page `/health` say whether *this server* works. Don't let it ask the database, otherwise all are sick at once.
- If a server becomes sick, it gets no new connections. Open TCP connections stay.

For maintenance: make the page `/health` answer with 503, wait until connections have ended, and then restart the server.

## The way out to the internet

Servers behind an **internal** Standard load balancer have no internet. Those behind a public one only with an outbound rule. Best for both: a [NAT gateway](https://learn.microsoft.com/azure/nat-gateway/nat-overview) at the subnet. It also solves the problem that there are too few ports for many connections (SNAT).

## A server gets no traffic

```bash
az monitor metrics list --resource <lb-id> --metric DipAvailability --aggregation Average --interval PT1M \
  --filter "BackendIPAddress eq '*'" --output table
```

`DipAvailability` is the health of the servers: 100 is good. `VipAvailability` is the health of the load balancer itself.

| Problem | Cause | Solution |
|---|---|---|
| Health is 0 | Program doesn't listen, or only on `127.0.0.1` | `ss -tlnp` in the server |
| Health is 0, program works | `168.63.129.16` is blocked, or the page doesn't answer 200 | Firewall, page |
| Healthy, but no connection | Network security group blocks the **client** | Allow the client's address, not the one of the load balancer |
| Server can't reach itself through the load balancer | Known limit of the internal one | Connect directly, or put the two parts on different servers |
| Connection ends after some minutes without data | Time limit | Higher `--idle-timeout`, and TCP keepalive in the application |
| Everything goes to one server | Few clients, or `SourceIP` | Change the setting |

## Sources

- [Overview](https://learn.microsoft.com/azure/load-balancer/load-balancer-overview)
- [Health probes](https://learn.microsoft.com/azure/load-balancer/load-balancer-custom-probe-overview)
- [Outbound connections](https://learn.microsoft.com/azure/load-balancer/load-balancer-outbound-connections)
- [Metrics](https://learn.microsoft.com/azure/load-balancer/load-balancer-standard-diagnostics)

## See also

- [Application Gateway](../application-gateway/index.md)
- [VM Scale Sets](../../compute/vm-scale-sets/index.md)
