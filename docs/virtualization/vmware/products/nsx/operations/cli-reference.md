---
tags:
  - nsx
  - nsx-4
  - operations
  - vmware
description: "NSX commands for the Manager, edge nodes and ESXi hosts: health, tunnels, BGP, firewall, load balancer and logs, and what a good answer looks like."
---
# NSX — CLI Reference

<div class="kb-summary">
Find the command by where you type it: on a Manager, on an edge node, or on an ESXi host. Each part says what a healthy answer looks like.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

## Before you begin

- **Access:** the *Auditor* role is enough to look. This page only shows things, except where it says **change**
- **Sign in:** SSH as `admin`. On an ESXi host, sign in as root and type `nsxcli`
- **Help:** press `?` after any word to see what can follow
- **One command from the ESXi shell:** `nsxcli -c "get managers"`

| Where am I? | What it does |
|---|---|
| **Manager** | Keeps the settings, and gives them to the nodes |
| **Edge node** | Routing to the outside, NAT, load balancer |
| **ESXi host** | Virtual switch, and the firewall at each machine |

## On a Manager

### Health

```text
get cluster status
get services
get transport-nodes status
```

| Command | Good |
|---|---|
| `get cluster status` | *Overall Status: STABLE*, and each group is *STABLE* with all its members |
| `get services` | *running*. Only *install-upgrade* may be stopped: it runs on one Manager |
| `get transport-nodes status` | Every node appears. *CLOSED* on one Manager and *OPENED* on another is normal |

Source: [get cluster status](https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/GetGroupStatus.html), [get transport-nodes status](https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/GetTransportNodeStatusSummary.html).

### Time, Certificates and Log Server

```text
get ntp-servers
get ntp-server associations
get certificate api
get certificate api thumbprint
get certificate cluster
get logging-servers
```

**Change:** to remove a log server, type the same address, protocol and level that you used to add it.

```text
set ntp-server <ntp-ip>
set logging-server <log-server>:514 proto udp level info
del logging-server <log-server>:514 proto udp level info
```

### Segments

```text
get logical-switches
get logical-switch <vni-or-uuid>
get logical-switch <vni-or-uuid> transport-node-table
```

The first one shows the number (VNI) of each segment. The last one shows which nodes take part. **Is a host missing there?** Then no running machine on it uses this segment, or it has a problem.

## On an Edge Node

### Health

```text
get managers
get edge-cluster status
get services
get dataplane cpu stats
get interfaces
```

| Command | Good |
|---|---|
| `get managers` | *Connected* for each Manager |
| `get edge-cluster status` | *Edge Node Status: Up*, *Vtep State: Up*, *Routing Status: Up* |
| `get dataplane cpu stats` | *Usage* well below 100% on each core. Always near 100%? Then the edge is too small |
| `get interfaces` | *Link status: up*, and the errors don't grow |

Source: [get edge-cluster status](https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/GetEdgeClusterStatus.html).

!!! danger "Maintenance mode moves traffic"
    Before you put an edge node in maintenance mode, check that its partner is healthy and has room. Then follow [these steps](procedures.md#put-an-edge-node-into-maintenance-mode), one node at a time.

### Tunnels

```text
get vteps
get tunnel-ports
get bfd-sessions
```

| Command | Good |
|---|---|
| `get bfd-sessions` | *State: up* for each partner. *Diag* only shows why it went down **last** time |
| `get vteps` | The addresses of the other nodes appear |

A partner is missing or *down*? Check the VLAN, the MTU and the route between the two addresses.

Source: [get bfd-sessions](https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/GetBfdSessions.html).

### Gateways and Routes

First find the number (VRF) of the gateway. Then go into it.

```text
get logical-routers
vrf <vrf-id>
get high-availability status
get route
get route <network>/<mask>
get forwarding
exit
```

| Command | Good |
|---|---|
| `get high-availability status` | *Active* on one node, *Standby* on the other. *HA ports state: Up* |
| `get route` | The networks you expect are there |
| `get forwarding` | What the edge **really** uses |

### BGP

Inside the VRF of the Tier-0 gateway:

```text
get bgp neighbor summary
get bgp neighbor <neighbor-ip>
get bgp neighbor <neighbor-ip> routes
get bgp neighbor <neighbor-ip> advertised-routes
```

| You see | Meaning |
|---|---|
| *Estab* | Good. *InPfx* is the number of networks that it received |
| *Activ* | **Not good:** the edge tries, but gets no answer. Check address, AS number, password and firewall |
| *Estab*, *InPfx* 0 | Connected, but the other side sends no networks |

Source: [get bgp neighbor summary](https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/GetBgpNeighborsSummaryInternal.html).

### Load Balancer

```text
get load-balancers status
get load-balancer <lb-uuid> virtual-servers
get load-balancer <lb-uuid> pools status
get load-balancer <lb-uuid> virtual-server <vs-uuid> stats
```

*Status: ready* is good. A pool member is down? Check that the program answers on this port, and that the firewall lets the health check in.

### Test the Way

```text
vrf <vrf-id>
ping <ip-address>
traceroute <ip-address>
exit
nslookup <name>
```

### Record Packets

Stop with Ctrl+C. Always set a count, so that the disk doesn't fill up.

```text
start capture interface fp-eth0 direction dual file cap.pcap count 1000 expression ip 10.0.0.1
```

## On an ESXi Host

### Health

Type `nsxcli` first:

```text
get managers
get controllers
get firewall status
get logical-switch-port status
```

| Command | Good |
|---|---|
| `get controllers` | One line says *connected*, and *Session State: up*. The others say *not used* |
| `get firewall status` | *firewall: enabled* |

Type `exit` to go back to the ESXi shell:

```bash
esxcli software vib list | grep -i nsx        # the same NSX version on all hosts
esxcli network ip interface ipv4 get          # the tunnel address, often vmk10
# Do big packets get through to another host?
vmkping ++netstack=vxlan -d -s 1572 <tunnel-address-of-other-host>
```

Source: [get controllers](https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/GetControllerConnectionInfo.html).

### Firewall Rules of One Machine

1. Find the filter of the machine. Its name ends in `vmware-sfw.2`.
2. Use this name to see the rules.

```bash
summarize-dvfilter | grep -A 3 <machine-name>
vsipioctl getrules -f <filter-name>           # the rules
vsipioctl getrules -f <filter-name> -s        # how often each was used
vsipioctl getaddrsets -f <filter-name>        # the addresses in the groups
```

A rule looks like this:

```text
rule 1235 at 2 inout protocol tcp from addrset sg-web to addrset sg-db port 3306 accept;
```

**No filter?** Then the firewall doesn't protect this machine. Is it on the exclusion list? *Security → Distributed Firewall → Settings*.

## With the API

Some things have no command. Use the web address, and always check the certificate.

```bash
CA=/path/to/nsx-ca.pem            # the CA that signed the certificate of the Manager
N=https://<nsx-manager>
# Transport zones
curl --cacert "$CA" -u admin "$N/policy/api/v1/infra/sites/default/enforcement-points/default/transport-zones"
# NAT rules of a Tier-1 gateway, and how much they are used
curl --cacert "$CA" -u admin "$N/policy/api/v1/infra/tier-1s/<t1-id>/nat/USER/nat-rules"
curl --cacert "$CA" -u admin "$N/policy/api/v1/infra/tier-1s/<t1-id>/nat/statistics"
# Address pools
curl --cacert "$CA" -u admin "$N/policy/api/v1/infra/ip-pools"
curl --cacert "$CA" -u admin "$N/policy/api/v1/infra/ip-pools/<pool-id>/ip-allocations"
# Certificates
curl --cacert "$CA" -u admin "$N/api/v1/trust-management/certificates"
# Backups: settings, status, history
curl --cacert "$CA" -u admin "$N/api/v1/cluster/backups/config"
curl --cacert "$CA" -u admin "$N/api/v1/cluster/backups/status"
curl --cacert "$CA" -u admin "$N/api/v1/cluster/backups/history"
```

**Change:** start a backup now.

```bash
curl --cacert "$CA" -u admin -X POST "$N/api/v1/cluster?action=backup_to_remote"
```

Source: [NSX API reference](https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/). To follow a packet through the whole network, use **Plan & Troubleshoot → Traceflow** in NSX Manager.

## Logs

```text
get log-file list
get log-file syslog follow
```

**Change:** more detail for a short time. **Set it back,** or the disk fills up.

```text
set service manager logging-level debug
set service manager logging-level info
```

## Verify

- [ ] You typed it on the right node
- [ ] The answer isn't empty. An empty answer isn't a *pass*
- [ ] After a change: the cluster is *STABLE*, and there are no new alarms

## See also

- [NSX — Procedures](procedures.md)
- [NSX — Health Checks](health-checks.md)
- [All NSX commands](https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html)
