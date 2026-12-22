---
tags:
  - azure
  - networking
description: "Azure VPN Gateway: create a zone-redundant gateway, connect an office with safe settings, connect users with Entra ID, and find out why the tunnel is down."
---
# VPN Gateway

<div class="kb-summary">
A VPN gateway connects your office with Azure through an encrypted tunnel over the internet. Single users can connect too.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

o: "Office" {
  r1: "Firewall 1"
  r2: "Firewall 2"
}
g: "VPN Gateway" {
  a: "Instance 1"
  b: "Instance 2"
}
v: "Virtual network"

o.r1 -> g.a: "tunnel"
o.r2 -> g.b: "tunnel"
g -> v
```

## Which size?

Only sizes with **AZ** can be created now: `VpnGw1AZ` to `VpnGw5AZ`. They're spread over the zones. The ones without AZ were retired on September 30, 2026. Microsoft changes them by itself, except when there's still a Basic address or too little room in the subnet. **Check yours:**

```bash
az network vnet-gateway list --resource-group <rg> --query "[].{name:name, size:sku.name, state:provisioningState, activeActive:activeActive}" --output table
```

`Basic` is only for tests: no BGP, no IKEv2 for users, little speed.

## Create

The subnet must be called `GatewaySubnet` and be at least `/27`. No network security group on it, and no route for `0.0.0.0/0`.

```bash
az network vnet subnet create --resource-group <rg> --vnet-name <vnet> --name GatewaySubnet --address-prefixes 10.100.0.64/27
az network public-ip create --resource-group <rg> --name gw-ip1 --sku Standard --zone 1 2 3
az network public-ip create --resource-group <rg> --name gw-ip2 --sku Standard --zone 1 2 3
az network vnet-gateway create --resource-group <rg> --name <gw> --vnet <vnet> --gateway-type Vpn --vpn-type RouteBased \
  --sku VpnGw2AZ --vpn-gateway-generation Generation2 --public-ip-addresses gw-ip1 gw-ip2 --asn 65010 --no-wait
```

It takes 45 minutes or more. With two addresses, both instances are active. Then build a tunnel to **each** of them.

## Connect the office

```bash
az network local-gateway create --resource-group <rg> --name office --gateway-ip-address 198.51.100.1 --local-address-prefixes 192.168.0.0/16
read -rs PSK      # type the key, it isn't shown
az network vpn-connection create --resource-group <rg> --name to-office --vnet-gateway1 <gw> --local-gateway2 office --shared-key "$PSK"
unset PSK
```

Choose strong settings, and the same on both sides. The default also accepts old methods:

```bash
az network vpn-connection ipsec-policy add --resource-group <rg> --connection-name to-office \
  --ike-encryption AES256 --ike-integrity SHA384 --dh-group ECP384 \
  --ipsec-encryption GCMAES256 --ipsec-integrity GCMAES256 --pfs-group ECP384 --sa-lifetime 27000 --sa-max-size 102400000
```

- The tunnel is down for a moment while you change this.
- With **BGP** both sides learn new networks by themselves, and change to the second tunnel by themselves. Use it if your firewall can do it.
- Azure limits the size of TCP packets (MSS) to 1360 bytes by itself. If your office firewall adds another tunnel or header, limit it there too. Otherwise small packets work and large ones hang.

## Single users

| Sign-in | For |
|---|---|
| Entra ID | Recommended. Also with a second factor and [conditional access](../../identity/conditional-access/index.md) |
| Certificate | Computers without a user |
| RADIUS | If you already have it |

Entra ID needs the protocol OpenVPN and the program "Azure VPN Client". If you add a network later, users must download the settings again.

## Tunnel is down

```bash
az network vpn-connection show --resource-group <rg> --name to-office \
  --query "{status:connectionStatus, in:ingressBytesTransferred, out:egressBytesTransferred}"
az network vnet-gateway list-bgp-peer-status --resource-group <rg> --name <gw> --output table
```

| Sign | Cause | Solution |
|---|---|---|
| `NotConnected` | Different key | Enter it again on both sides |
| `NotConnected`, key is right | Different encryption settings | Compare every value |
| `NotConnected` after a change in the office | New public address | Correct the local gateway |
| `Connected`, `out` grows, `in` stays 0 | Office doesn't answer | Firewall rule or route in the office |
| `Connected`, only some networks work | Address ranges are missing | Local gateway, or BGP |
| Large files hang, ping works | Packets too large | Limit the MSS in the office firewall, for example to 1350 |
| Breaks every few hours | Different lifetimes | Same values on both sides |

The log `IKEDiagnosticLog` shows the reason in detail. Turn on the diagnostic logs **before** you need them.

If all settings are right and it still doesn't work, restart the gateway: `az network vnet-gateway reset --resource-group <rg> --name <gw>`. That interrupts **all** tunnels for a short time. The address stays the same.

## Sources

- [Settings](https://learn.microsoft.com/azure/vpn-gateway/vpn-gateway-about-vpn-gateway-settings)
- [Change of the sizes](https://learn.microsoft.com/azure/vpn-gateway/gateway-sku-consolidation)
- [Two active instances](https://learn.microsoft.com/azure/vpn-gateway/vpn-gateway-highlyavailable)
- [Encryption settings](https://learn.microsoft.com/azure/vpn-gateway/vpn-gateway-about-compliance-crypto)
- [Devices and MSS](https://learn.microsoft.com/azure/vpn-gateway/vpn-gateway-about-vpn-devices)
- [Reset](https://learn.microsoft.com/azure/vpn-gateway/reset-gateway)

## See also

- [ExpressRoute](../expressroute/index.md)
- [Route Tables](../route-tables/index.md)
