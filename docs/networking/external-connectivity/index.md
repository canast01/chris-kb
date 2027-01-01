---
tags:
  - networking
description: "Ways out of your network: internet, other sites, cloud and partners, with tests and common faults."
---
# External Connectivity

<div class="kb-summary">
The ways out of your own network: to the internet, other sites, the cloud and partners. And how to test each one.

*Applies to: Linux, Windows, AWS and Azure*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

s: "Server"
f: "Firewall"
q: "Where does it go?"
i: "Internet:\nproxy or NAT"
c: "Cloud: VPN or\nprivate line"
w: "Other site:\nWAN"
s -> f -> q
q -> i
q -> c
q -> w
```

## The Ways Out

| Way | What it is | Good to know |
|---|---|---|
| **Internet, with NAT** | Many servers share one public address | Partners must allow **this** address |
| **Internet, with a proxy** | A server in between checks each request | The application must know the proxy |
| **WAN to other sites** | MPLS or SD-WAN from a provider | MPLS is private, but **not encrypted** |
| **VPN to the cloud** | Encrypted, over the internet | Quick to set up. Speed goes up and down |
| **Private line to the cloud** | AWS Direct Connect or Azure ExpressRoute | Steady speed. Takes weeks, and **isn't encrypted** by itself |

Always plan a second way. A VPN is a common backup for a private line.

## Test the Way Out

**1. Name:** does it give the right address?

```bash
dig +short <name>
```

**2. Port:** can you reach it?

```bash
nc -zv <name> 443
```

On Windows: `Test-NetConnection <name> -Port 443`

**3. Web:** what does the server answer, and how fast?

```bash
curl -sS -o /dev/null -w '%{http_code} %{time_total}s\n' https://<name>/
```

**4. Certificate:** until when is it valid, and who made it?

```bash
echo | openssl s_client -connect <name>:443 -servername <name> 2>/dev/null | openssl x509 -noout -issuer -enddate
```

Is the issuer your own company? Then your firewall or proxy opens the traffic to check it. The server must trust that certificate too.

**5. Your public address:** which one does the partner see?

```bash
curl -sS https://checkip.amazonaws.com
```

## Test the Private Line

=== "AWS"

    ```bash
    aws directconnect describe-virtual-interfaces \
      --query 'virtualInterfaces[*].[virtualInterfaceId,virtualInterfaceState,bgpPeers[*].bgpStatus]'
    ```

    The state should be `available`, and BGP `up`.

=== "Azure"

    ```bash
    az network express-route show --name <circuit> --resource-group <group> \
      --query '{provider:serviceProviderProvisioningState, circuit:circuitProvisioningState}'
    az network express-route peering list --circuit-name <circuit> --resource-group <group> --output table
    ```

    The provider should be `Provisioned`, and the circuit `Enabled`.

## Check the Firewall

| Firewall | Command |
|---|---|
| Cisco ASA | `packet-tracer input <interface> tcp <source> 12345 <target> 443` shows which rule decides |
| Palo Alto | `test security-policy-match source <source> destination <target> protocol 6 destination-port 443` |
| Windows | `Get-NetFirewallRule -Direction Outbound -Action Block -Enabled True` |
| Linux | `nft list ruleset`, or `firewall-cmd --list-all` |

Then look for the connection in the firewall's log. If it isn't there at all, the packet never reached the firewall: check the route.

## Common Faults

| What you see | Likely cause | What to do |
|---|---|---|
| Timeout | A firewall drops it | Ask for a rule: source, target, port |
| *Connection refused* | You reach the server, but the service is off | Ask the other side |
| `407 Proxy Authentication Required` | The proxy wants a login | Check the proxy settings of the application |
| `403` from a partner | Your address isn't on their list, or the key has ended | Send them your public address |
| `unable to get local issuer certificate` | The server doesn't trust the certificate | Install the missing root certificate. **Never switch the check off** |
| Small requests work, big ones hang | Packet size, common with VPNs | [Test the packet size](../troubleshooting/index.md#7-packet-size) |
| BGP is down | Line, number (ASN) or password | Ask the provider first if the line is up |

For your provider, collect `mtr --report --report-cycles 100 <address>` from **both** sides, with the time.

## See also

- [Networking — Troubleshooting](../troubleshooting/index.md)
- [Azure ExpressRoute](../../cloud/azure/networking/expressroute/index.md)
- [Azure VPN Gateway](../../cloud/azure/networking/vpn-gateway/index.md)
