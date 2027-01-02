---
tags:
  - networking
  - troubleshooting
description: "No connection? Find out in five steps where it stops: cable, VLAN, route, firewall or application, with commands for Linux, Windows, Cisco and ESXi."
---
# Network Connectivity Troubleshooting

<div class="kb-summary">
No connection? Five steps show you where it stops.

*Applies to: Linux, Windows, Cisco IOS and ESXi*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
g: "1. Own address\nand gateway"
n: "2. Name"
p: "3. Port"
t: "4. Where does\nit stop?"
m: "5. Only large data\nfails? MTU"
g -> n -> p
p -> t: "no answer"
p -> m: "opens"
```
## Before you begin

- **Write down:** the exact error, the time, from **where** to **where**, and which port
- **Ask:** since when, and what was changed just before?
- **Safe steps:** everything here only reads, unless it says something else

## Who Is Affected?

| Who | Look at |
|---|---|
| One machine | its address, its VLAN, its cable |
| All in one VLAN | the gateway, the trunk |
| One application | its port, its service, the firewall |
| One site | the line between the sites |
| Everyone | core switches, DNS, the last change |

## 1. Own Address and Gateway

```bash
# Linux: address, route, and does the gateway answer?
ip -br address
ip route
ping -c 3 <gateway>
ip neigh show <gateway>
```

```powershell
# Windows: the same
Get-NetIPConfiguration
Test-NetConnection <gateway>
arp -a <gateway>
```

- **An address with 169.254:** the machine got nothing from DHCP
- **`FAILED` or no MAC address for the gateway:** wrong VLAN, or the cable. Go to [Switch](#switch-and-vlan)
- **MAC address is there, but no ping:** some gateways don't answer pings. Go on

## 2. Name

Try the **address** instead of the name. If that works, it's DNS: [DNS Resolution](../dns-resolution/index.md).

## 3. Port

```bash
# Linux
nc -zv -w 3 <server> 443
```

```powershell
# Windows
Test-NetConnection <server> -Port 443
```

| Answer | Meaning |
|---|---|
| Open | the network is fine. Look at the application |
| **Refused** | you reached the server, but nothing listens there. Usually **not** the network. Is the service running? |
| **No answer, timeout** | a firewall throws it away, or there's no way there or **back** |

**UDP** can't be tested like this. `nc -u` often says that it works, even when it doesn't. Use the program itself, such as `dig` for DNS.

For a website, this shows the certificate and the answer:

```bash
curl -v --connect-timeout 5 https://<server>/
```

## 4. Where Does It Stop?

```bash
# Linux: with the port that you need, because pings are often blocked
sudo traceroute -T -p 443 <server>
# Which way would this machine take?
ip route get <server-address>
```

```powershell
# Windows
Test-NetConnection <server> -TraceRoute
route print -4
```

- **Stars (`* * *`) in the middle** are normal. Many routers don't answer
- **Stars until the end:** it stops after the last one that answered
- **Check the way back too.** The server needs a route to you

**Some packets get lost?**

```bash
mtr --report --report-cycles 100 <server>
```

Only loss that goes on **until the last line** is real. Loss on one line in the middle is a router that is too busy to answer.

## 5. Only Large Data Fails: MTU

Ping works, but copying or signing in hangs? Then a device on the way can't take large packets.

| | Normal (1500) | Large (9000) |
|---|---|---|
| Linux | `ping -M do -s 1472 <server>` | `ping -M do -s 8972 <server>` |
| Windows | `ping -f -l 1472 <server>` | `ping -f -l 8972 <server>` |
| ESXi | `vmkping -I <vmk> -d -s 1472 <server>` | `vmkping -I <vmk> -d -s 8972 <server>` |

**Every** device on the way needs the larger size: host, virtual switch, switches and storage. One that is smaller is enough to break it. Don't try out sizes on a live storage network.

## Switch and VLAN

On a Cisco switch, only reading:

```text
show interfaces status
show interfaces <port> switchport
show interfaces trunk
show mac address-table address <mac>
show interfaces <port> counters errors
show ip route <server-address>
```

- **`err-disabled`:** the switch shut the port for a reason. Find the reason first
- **VLAN missing on the trunk:** it must be allowed on **both** ends
- **Errors that grow:** change the cable or the SFP

??? info "Often seen"

    | What you see | Often the reason |
    |---|---|
    | New virtual machine has no network | wrong port group |
    | vMotion fails at about 20% | wrong VLAN or MTU of the vMotion port |
    | Storage drops out under load | MTU, or one bad path |
    | Works in one direction only | no route back, or a firewall saw only half |
    | Works for minutes, then stops | a firewall ends quiet connections |
    | Sometimes right, sometimes wrong | two machines with the same address |

    **Same address twice?** In Linux: `sudo arping -D -I <interface> <address>`. An answer means that someone else has it.

## When to Call Someone

- **At once:** a whole site or the storage is gone, or a switch is overloaded by a loop
- **Firewall team:** no answer on one port, but others work. Give them from, to, port and the exact time
- **Provider:** it stops after your last own router

!!! warning "Don't switch the firewall off to test"
    Ask the firewall team to look in the log while you try it. That's faster, and it's safe.

## Verify resolution

- The same user does the same thing again, and it works
- Everything that you changed for the test is back
- The ticket says what the reason was

## See also

- [DNS Resolution](../dns-resolution/index.md)
- [Networking — Known Issues](../known-issues.md)
- [A VM has no network](../../../virtualization/vmware/operations/troubleshooting/network-connectivity-issue.md#a-vm-has-no-network)
