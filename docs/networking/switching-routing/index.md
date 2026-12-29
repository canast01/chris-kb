---
tags:
  - networking
description: "Check and change VLANs, trunks, routes, OSPF and BGP on Cisco switches, and test the network from Linux and Windows."
---
# Networking — Switching & Routing

<div class="kb-summary">
Which command shows a VLAN, a trunk or a route, and how do you change it safely?

*Applies to: Cisco IOS XE and NX-OS, Linux, Windows*
</div>

```d2
direction: down

a: "Two devices can't\nreach each other"
b: "Same network?" {shape: diamond}
v: "Check the VLAN:\nport, then trunk"
r: "Check the route:\ngateway, then path"
p: "Does ping work?" {shape: diamond}
f: "Test the port.\nThink of a firewall"
m: "Test large packets\n(MTU)"

a -> b
b -> v: yes
b -> r: no
v -> p
r -> p
p -> f: "yes, but the app fails"
p -> m: only small packets
```

In the commands, replace the text between `< >`.

## Look at VLANs and ports

These only read:

| You want to see | IOS XE | NX-OS |
|---|---|---|
| All VLANs | `show vlan brief` | `show vlan brief` |
| State and VLAN of the ports | `show interfaces status` | `show interface status` |
| Trunks and their VLANs | `show interfaces trunk` | `show interface trunk` |
| Where a MAC address is | `show mac address-table address <mac>` | the same |

**A VLAN must exist on every switch on the path, and every trunk must allow it.** Check both ends of each trunk.

## Change a VLAN

Save the old settings first: `show running-config interface <int>`. Make changes in an agreed time window.

**Create a VLAN and put a port in it:**

```text
configure terminal
vlan <id>
 name <name>
exit
interface <int>
 description <what is connected>
 switchport mode access
 switchport access vlan <id>
 no shutdown
end
```

!!! danger "On a trunk, always type `add` or `remove`"
    `switchport trunk allowed vlan 40` **replaces the whole list**. All other VLANs on that trunk stop at once. With `add`, the [other VLANs stay](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-16/command_reference/b_1716_9300_cr/vlan_commands.html).

```text
configure terminal
interface <int>
 switchport trunk allowed vlan add <id>
end
show running-config interface <int>
```

**New trunk.** Only here do you type the full list. The native VLAN must be [the same on both ends](https://www.cisco.com/c/en/us/td/docs/switches/lan/c9000/lyr2-fwd/vlan/vlan-configuration-guide/configure-vlan.html):

```text
interface <int>
 switchport mode trunk
 switchport trunk native vlan <native-id>
 switchport trunk allowed vlan <id1>,<id2>,<id3>
```

Some old switches first need `switchport trunk encapsulation dot1q`. If your switch doesn't know that command, you don't need it.

**Save it when it works:**

```text
copy running-config startup-config
```

Don't save before you have tested. A restart then brings back the old settings. On a Nexus 7000 with several virtual switches (VDCs), `copy running-config startup-config vdc-all` [saves all of them](https://www.cisco.com/en/US/docs/switches/datacenter/sw/5_x/nx-os/virtual_device_context/command/reference/vdc_commands.html). It only works in the default VDC.

## Look at routes

| You want to see | Linux | Windows | Cisco |
|---|---|---|---|
| All routes | `ip route show` | `route print` | `show ip route` |
| The route to one address | `ip route get <ip>` | `Find-NetRoute -RemoteIPAddress <ip>` | `show ip route <ip>` |
| The default gateway | `ip route show default` | `route print 0.0.0.0` | `show ip route 0.0.0.0` |
| The path | `traceroute <ip>` | `tracert <ip>` | `traceroute <ip>` |

**Add a route on Linux.** The first command is gone after a restart. Use it to test:

```bash
ip route add <network>/<prefix> via <gateway>
```

To keep it (NetworkManager):

```bash
nmcli connection modify <connection> +ipv4.routes "<network>/<prefix> <gateway>"
nmcli connection up <connection>
```

`connection up` can break your session for a moment. Have console access ready.

## OSPF and BGP

```text
show ip ospf neighbor
show ip ospf interface brief
show ip route ospf

show ip bgp summary
show ip bgp neighbors <ip>
show ip route bgp
```

| What you see | What it means |
|---|---|
| OSPF `FULL` | Good |
| OSPF `2WAY/DROTHER` | [Also good](https://www.cisco.com/c/en/us/support/docs/ip/open-shortest-path-first-ospf/13685-13.html) on a shared network. Routers are only `FULL` with the two leaders (DR and BDR) |
| OSPF stuck in another state | Compare the MTU, area, timers and password on both sides |
| BGP: a **number** in the last column | The session is up. It's the number of routes received |
| BGP: a **word**, for example `Idle` or `Active` | The session is **down**. `Active` doesn't mean that it works |

## Before and after a change

Save the state before, and compare it after:

```bash
{ ip route show; traceroute -n <important-server>; } > ~/routes-before.txt

# ... the change ...

{ ip route show; traceroute -n <important-server>; } > ~/routes-after.txt
diff ~/routes-before.txt ~/routes-after.txt
```

The times in `traceroute` always differ. Look at the addresses. Do this also for storage, vCenter and replication.

## Test a connection

```bash
# Is the port open? (Linux)
nc -zv <host> <port>

# Is the website OK? CA is the certificate of the CA that signed it. Never use -k
CA=/path/to/ca.pem
curl --cacert "$CA" https://<app-address>/

# Who is connected, and which ports are open on this server?
ss -tnp
ss -tnlp
```

```powershell
Test-NetConnection <host> -Port <port>
Get-NetTCPConnection -State Listen
Get-NetIPConfiguration
```

**Large packets (MTU).** The number is the MTU minus 28 bytes:

```bash
ip link show <interface>
ping -M do -s 1472 -c 4 <host>    # for MTU 1500
ping -M do -s 8972 -c 4 <host>    # for MTU 9000
```

On Windows: `ping -f -l 1472 <host>`. If the small ping works and the large one doesn't, a device on the path has a lower MTU.

## Calculate a network

```bash
# First address, last address and size of a network
python3 -c "import ipaddress; n = ipaddress.ip_network('10.10.10.0/24'); print(n[0], n[-1], n.num_addresses)"

# Do two networks overlap?
python3 -c "import ipaddress as i; print(i.ip_network('10.10.0.0/16').overlaps(i.ip_network('10.10.10.0/24')))"
```

Check for overlap **before** you hand out a new network.

## Next

- [Network troubleshooting](../troubleshooting/index.md)
- [Network design](../network-design/index.md)
