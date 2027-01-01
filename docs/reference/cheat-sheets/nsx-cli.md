---
tags:
  - reference
  - vmware
  - nsx
  - cli
description: "NSX commands for Manager nodes, Edge nodes and ESXi hosts, checked against Broadcom's CLI guide."
---
# NSX CLI Cheat Sheet

<div class="kb-summary">
Commands that you type on an NSX Manager, an Edge node or a host. All of them only read, except the packet capture, which can write a file.

*Applies to: VMware NSX 4.2 and 9.x*
</div>

Sign in over SSH as `admin`. On an ESXi host, sign in as root and type `nsxcli`.

## On a Manager

| Command | What it shows |
|---|---|
| `get cluster status` | Health of the cluster and its groups |
| `get cluster status verbose` | The same, with the leaders |
| `get cluster vip` | Virtual IP address |
| `get services` | All services |
| `get nodes` | Hosts and Edge nodes |
| `get transport-nodes status` | State of hosts and Edge nodes |
| `get certificate api` | Web certificate |
| `get ntp-servers` | Time servers |

## On an Edge node

| Command | What it shows |
|---|---|
| `get edge-cluster status` | Is this node up in its Edge cluster? |
| `get managers` | Connection to the Managers |
| `get controllers` | Connection to the controllers |
| `get logical-routers` | Gateways on this node, with their VRF number |
| `get bfd-sessions` | Tunnels and BFD state |
| `get interfaces` | Network cards and addresses |

For routing, first go into the gateway. Take the VRF number of the `SERVICE_ROUTER_TIER0` line.

```text
get logical-routers
vrf 1
get bgp neighbor summary
get route
get route bgp
get high-availability status
exit
```

## On an ESXi host

| Command | What it shows |
|---|---|
| `get managers` | Connection to the Managers |
| `get controllers` | Connection to the controllers |
| `get logical-switches` | Segments on this host |
| `get firewall status` | Is the distributed firewall on? |
| `get firewall vifs` | VM network cards with firewall rules |
| `get firewall <vif-uuid> ruleset rules` | The rules on one network card |

## Capture packets on an Edge node

```text
start capture interface fp-eth0 direction dual count 100 expression ip 10.0.0.1
```

Add `file bgp.pcap` before `count` to write a file that you can open in Wireshark. The expression must come last.

## See also

- [Command reference](../../virtualization/vmware/products/nsx/operations/cli-reference.md)
- [Health checks](../../virtualization/vmware/products/nsx/operations/health-checks.md)
- [Procedures](../../virtualization/vmware/products/nsx/operations/procedures.md)
