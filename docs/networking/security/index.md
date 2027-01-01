---
tags:
  - networking
  - security
description: "Find out if a firewall, NAT or VPN stops a connection: checks from both ends, then Palo Alto, Cisco and Linux commands that only read."
---
# Networking — Firewall and VPN Checks

<div class="kb-summary">
Is it the firewall? Find out step by step, without changing anything.

*Applies to: Palo Alto PAN-OS, Cisco ASA and IOS XE, Linux*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Name and address\nright?"
b: "Service listening?"
c: "Port reachable\nfrom the client?"
d: "Firewall log and\nrule check"
e: "NAT or VPN"
a -> b -> c -> d -> e
```

## Before you begin

Write down five things. Without them, nobody can find it in a firewall:

**source address, destination address, port, protocol (TCP or UDP), and the exact time.**

All commands here only read. **Never open a rule "just to test"**: ask for a rule for exactly this connection.

## 1. From both ends

On the server: does the service listen?

```bash
ss -tlnp            # TCP. For UDP: ss -ulnp
```

`127.0.0.1:443` listens only for the server itself. `0.0.0.0:443` or `*:443` listens for everybody.

From the client:

```bash
nc -vz -w 5 server.example.local 443
```

```powershell
Test-NetConnection server.example.local -Port 443
```

| Answer | Meaning |
|---|---|
| Connected | The network is fine. Look at the application or certificate |
| **Refused**, at once | You reached something, but nothing listens there. A firewall can also answer like this |
| **Timeout** | Dropped on the way, or no way back. **Typical for a firewall** |

A ping that fails proves nothing. Many firewalls block ping, and allow the port.

## 2. Palo Alto (PAN-OS)

Which rule would match? Protocol 6 is TCP, 17 is UDP:

```text
test security-policy-match from trust to dmz source 10.1.1.10 destination 10.2.2.20 protocol 6 destination-port 443
```

What happened to the real traffic?

```text
show session all filter source 10.1.1.10 destination 10.2.2.20 destination-port 443
show log traffic action equal deny direction equal backward
```

NAT and VPN:

```text
show running nat-policy
show vpn ike-sa
show vpn ipsec-sa
```

Traffic that only the last, built-in rule blocks **isn't logged by default**. So an empty log doesn't prove that the firewall is innocent.

## 3. Cisco

**ASA:** follow a made-up packet through all steps. It sends nothing:

```text
packet-tracer input inside tcp 10.1.1.10 12345 10.2.2.20 443 detailed
show access-list OUTSIDE_IN
show xlate
```

The last lines of `packet-tracer` name the step that dropped it.

**ASA and IOS XE**, the two phases of a VPN:

```text
show crypto ikev2 sa
show crypto ipsec sa
```

Only on the ASA: `show vpn-sessiondb l2l`. Only on IOS XE: `show ip nat translations`.

## 4. Linux

```bash
sudo nft list ruleset                 # newer systems
sudo iptables -L -n -v                # older ones: the first column counts packets
sudo firewall-cmd --list-all          # Red Hat family
```

## The VPN is up, but nothing goes through

| What you see | Often the reason |
|---|---|
| No phase 1 (IKE) | Address, shared key, certificate, or UDP 500 and 4500 blocked |
| Phase 1 yes, phase 2 (IPsec) no | The networks or the encryption don't match on both sides |
| Both up, only **sent** packets count | The other side has no way back, or its firewall blocks |
| Small things work, large ones hang | Packets are too big for the tunnel (MTU) |

This table is general experience, and not from one vendor's guide.

Nothing here was run on a production system.

Sources: [Palo Alto: test the configuration](https://docs.paloaltonetworks.com/ngfw/pan-os-cli-quick-start/use-the-cli/test-the-configuration), [Palo Alto: network commands](https://docs.paloaltonetworks.com/pan-os/10-2/pan-os-cli-quick-start/cli-cheat-sheets/cli-cheat-sheet-networking), [Cisco: packet-tracer](https://www.cisco.com/c/en/us/td/docs/security/asa/asa-cli-reference/I-R/asa-command-ref-I-R/pa-pn-commands.html), [Cisco: IKEv2 between ASA and router](https://www.cisco.com/c/en/us/support/docs/security-vpn/ipsec-negotiation-ike-protocols/117337-config-asa-router-00.html).

## See also

- [Network Troubleshooting](../troubleshooting/index.md)
- [TLS](../protocols/tls/index.md)
- [NSX Firewall and Security](../../virtualization/vmware/products/nsx/security/index.md)
