---
tags:
  - nsx
  - nsx-4
  - troubleshooting
  - vmware
search:
  boost: 1.5
description: "Find out why a network connection in NSX fails: Traceflow, managers, tunnels between hosts, firewall rules, Edge routing and packet capture."
---
# NSX — Diagnostics

<div class="kb-summary">
Start with Traceflow. It shows where a packet stops. Then look at that place.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
t: "1. Traceflow:\nwhere does it stop?"
p: "Then look there" {
  grid-columns: 2
  f: "Firewall:\nthe rule"
  u: "Between hosts:\nthe tunnel"
  e: "At the Edge:\nBGP"
  n: "Delivered:\nthe machine itself"
}
t -> p
```

| You see | Start with |
|---|---|
| One machine can't reach another | [1. Traceflow](#1-traceflow) |
| The NSX page is slow, or shows errors | [2. Managers](#2-managers-and-alarms) |
| It works on the same host, but not between hosts | [3. Tunnels](#3-tunnels-between-hosts) |
| Traceflow says *Dropped by firewall* | [4. Firewall](#4-firewall-rules) |
| Nobody gets in or out of NSX | [5. Edge](#5-edge-and-bgp) |

**The managers are down?** Traffic that works goes on working. Only changes are impossible.

## Before you begin

- **Sign-in:** NSX Manager, SSH to the managers and Edges as `admin`, SSH to ESXi as `root`
- **Write down:** both addresses, the port, the time it started, and what changed last
- These commands only read. Captures write a file, so look at the free space

## 1. Traceflow

NSX Manager → **Plan & Troubleshoot → Traceflow**.

1. Choose the source and target machine.
2. Choose the **real** port, such as TCP 443. A ping can work while the port is blocked.
3. Look at the last line:

| Last line | Meaning |
|---|---|
| **Delivered** | NSX is fine. Look at the firewall **inside** the machine, or at the program |
| **Dropped**, with a rule number | This rule blocks it. Go to [4](#4-firewall-rules) |
| It ends between two hosts | Go to [3](#3-tunnels-between-hosts) |
| It ends at the Edge | Go to [5](#5-edge-and-bgp) |

??? info "The same with the API"

    ```bash
    CA=/path/to/nsx-ca.pem   # the CA that signed the certificate. Never skip this check
    read -rsp 'admin password: ' PW; echo
    api() { curl -s --cacert "$CA" -K <(printf 'user = "admin:%s"\n' "$PW") "$@"; }
    # 1. Start it
    api -X PUT -H "Content-Type: application/json" -d '{
      "segment_port_path": "/infra/segments/<segment-id>/ports/<port-id>",
      "packet": {
        "resource_type": "FieldsPacketData",
        "transport_type": "UNICAST",
        "eth_header": {"src_mac": "<source-mac>", "dst_mac": "<gateway-or-target-mac>"},
        "ip_header": {"src_ip": "10.0.1.10", "dst_ip": "10.0.2.20", "ttl": 64, "protocol": 1},
        "transport_header": {"icmp_echo_request_header": {"id": 1, "sequence": 1}}
      }
    }' "https://<nsx-manager>/policy/api/v1/infra/traceflows/<name>"
    # 2. Read the result
    api "https://<nsx-manager>/policy/api/v1/infra/traceflows/<name>/observations"
    unset PW
    ```

## 2. Managers and Alarms

Look at **Home → Alarms** first. Then, on one manager by SSH:

```text
get cluster status
get services
get filesystem-stats
get transport-nodes status
```

| Answer | Meaning |
|---|---|
| `STABLE` | All good |
| `DEGRADED` | One manager is missing. NSX works, but repair it soon |
| `UNAVAILABLE` | Two are missing. No changes possible. Don't delete anything, and open a [case](escalation.md) |

A full disk is a common cause. **Never delete files in `/config` or `/nonconfig`:** the database is there ([KB 317683](https://knowledge.broadcom.com/external/article/317683)).

## 3. Tunnels Between Hosts

Hosts wrap the traffic in Geneve packets and send them from tunnel adapter to tunnel adapter (TEP). That needs larger packets in the **whole** physical network.

```bash
# On an ESXi host: which adapter and address is the TEP? Mostly vmk10
esxcli network ip interface ipv4 get
# A small packet to the TEP of the other host
vmkping ++netstack=vxlan -I vmk10 <other-tep>
# A large one that may not be split
vmkping ++netstack=vxlan -I vmk10 -d -s 1572 <other-tep>
```

| Small | Large | Cause |
|---|---|---|
| Works | Works | The tunnel is fine |
| Works | **Fails** | A switch or router on the way has an MTU that is too small |
| **Fails** | Fails | VLAN, route, or a firewall that blocks UDP 6081 |

**MTU:** 1600 is the minimum, Broadcom recommends 1700, and 9000 is faster. Sources: [MTU guide](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/installation-guide/transport-zones-and-transport-nodes/mtu-guidance.html), [KB 381235](https://knowledge.broadcom.com/external/article/381235).

On an Edge, `get bfd-sessions` shows its tunnels. All should be up. Sessions to hosts without machines on this network can be missing.

## 4. Firewall Rules

Traceflow gave you the rule number. Search for it under **Security → Distributed Firewall**. To see what the host really does:

```bash
# On the host of the machine: find the name of the filter
summarize-dvfilter | grep -A 8 <vm-name>
# The rules, then the same with counters
vsipioctl getrules -f <filter-name>
vsipioctl getrules -f <filter-name> -s
# Which addresses are in the groups?
vsipioctl getaddrsets -f <filter-name>
# Blocked traffic, if logging is on for this rule
tail -f /var/log/dfwpktlogs.log
```

- **The rule is right, but the address is missing in the group:** look at the tag, and whether NSX knows the address of the machine
- **Nobody knows the rule:** look at the last one. It applies when no other fits

Don't switch off the firewall to test. Put **one** allow rule with logging above it, and remove it later.

## 5. Edge and BGP

On the Edge, by SSH as `admin`:

```text
get logical-routers
vrf <number-of-the-tier-0>
get bgp neighbor summary
get route
exit
get high-availability status
get interfaces
```

| State of BGP | Look at |
|---|---|
| `Established` | It works. Are the right routes there? |
| `Active` or `Connect` | No connection. VLAN, address, or a firewall on TCP 179 |
| `Idle` | The neighbor is switched off, or there's no route to it |
| Comes and goes | Timers, BFD, or a bad line |

Which routes come in, and which go out:

```text
get bgp neighbor <address> routes
get bgp neighbor <address> advertised-routes
```

## 6. Capture Packets

Only when the steps before didn't help.

```bash
# On ESXi: find the port of the machine, then capture 200 packets
net-stats -l | grep <vm-name>
pktcap-uw --capture VmVnic --switchport <port> --outfile /tmp/vm.pcap --count 200
```

```text
# On the Edge: only BGP with one neighbor
start capture interface fp-eth0 direction dual file edge.pcap count 1000 expression ip <address> port 179
```

Open the files with Wireshark, and delete them afterwards. They can hold private data.

## 7. Logs for Support

NSX Manager → **System → Support Bundle**. Choose the managers, the Edges and the hosts **in question**, and a few days only.

!!! warning "Core files and audit logs"
    They can contain passwords and keys. Only switch them on if support asks for them ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere-supervisor/8-0/installing-and-configuring-vsphere-supervisor/troubleshooting-networking/troubleshooting-nsx.html)).

The page doesn't open? On each manager and Edge: `get support-bundle file <name>.tgz log-age 2`.

| Where | Log |
|---|---|
| Manager | `/var/log/proton/nsxapi.log`, `/var/log/syslog` |
| Manager: who changed what | `/var/log/nsx-audit.log` |
| Edge | `/var/log/syslog`, routing in `/var/log/frr` |
| ESXi | `/var/log/nsx-syslog.log`, firewall in `/var/log/dfwpktlogs.log` |

Source: [KB 317683](https://knowledge.broadcom.com/external/article/317683).

## Verify resolution

- [ ] Traceflow ends with *Delivered*, with the real port
- [ ] The person with the problem has tested it
- [ ] `get cluster status` shows `STABLE`
- [ ] BGP is `Established`
- [ ] Test rules are gone, and no alarm is left

## See also

- [NSX — Common Issues](common-issues.md)
- [NSX — Escalation](escalation.md)
- [Firewall Blocks an Application](../../../topics/scenarios/nsx-dfw-blocking-application-traffic.md)
- [Edge Failure, BGP Down](../../../topics/scenarios/nsx-edge-failure-bgp-down.md)
