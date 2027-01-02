---
tags:
  - nsx
  - nsx-4
  - troubleshooting
  - vmware
description: "Find out where a packet gets lost in NSX: Traceflow, manager, tunnels, firewall and edge, with the right commands."
---
# NSX — Diagnostics

<div class="kb-summary">
A VM can't reach something? Start with Traceflow. It shows where the packet gets lost.

*Applies to: NSX 9.x and NSX 4.2*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
t: "Traceflow"
a: "Dropped by\nthe firewall"
b: "Lost between\ntwo hosts"
c: "Lost at\nthe edge"
t -> a
t -> b
t -> c
```
## Before you begin

- **Access:** NSX Manager. For the commands, SSH as `admin` to a manager or an edge, and as root to ESXi
- **Ask:** one VM, one segment, or all? Since when? Who changed something?
- All commands here **only read**, apart from the capture, which writes a file

## 1. Traceflow

**Plan & Troubleshoot → Traffic Analysis → Traceflow**. Choose the VM, the target and the port, then start.

| Result | Go to |
|---|---|
| *Dropped* by the firewall, with a rule number | [Firewall](#4-firewall-on-the-host) |
| Ends between two hosts | [Tunnels](#3-tunnels-between-hosts) |
| Ends at Tier-0 or the edge | [Edge](#5-edge-and-bgp) |
| *Delivered*, and it still doesn't work | firewall **in** the VM, or the program |

## 2. NSX Manager

Managers are down? **The traffic goes on.** Only changes don't work.

```bash
get cluster status
get managers
get services
get filesystem-stats
```

Cluster and groups must be `STABLE`. Is a disk full, or a manager down? Repair that one first. **Never delete a manager while another is down.**

Also look at **Home → Alarms**. NSX often names the reason there.

## 3. Tunnels Between Hosts

On ESXi:

```bash
# Addresses of the tunnel cards (TEP), often vmk10 and vmk11
esxcli network ip interface ipv4 get
# Small packet
vmkping -S vxlan -I vmk10 <tunnel-address-of-another-host>
# Large packet: the least that NSX needs is MTU 1600, on the whole way
vmkping -S vxlan -I vmk10 -d -s 1572 <tunnel-address-of-another-host>
```

- **The small one fails:** VLAN, cable or routing
- **Only the large one fails:** MTU is too small on a switch. Ping works, but web pages hang. Broadcom recommends [1700 or 9000](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/installation-guide/transport-zones-and-transport-nodes/mtu-guidance.html)

On an edge: `get tunnel-ports` and `get bfd-sessions`. All must be *up*. A tunnel between hosts without VMs of the same segment can be down. That's normal.

## 4. Firewall on the Host

On the ESXi host where the VM runs:

```bash
# Find the filter of the VM. Its name ends with vmware-sfw.2
summarize-dvfilter | grep -A 10 <vm-name>
vsipioctl getrules -f <filter-name>
# With counters: does the one that blocks go up?
vsipioctl getrules -f <filter-name> -s
# Which addresses are in the groups?
vsipioctl getaddrsets -f <filter-name>
```

**Often it's the group:** the VM doesn't have the tag, or NSX doesn't know its address because VMware Tools isn't running.

## 5. Edge and BGP

On the edge:

```bash
get logical-routers
# Use the number of the Tier-0 service router
vrf <number>
get bgp neighbor summary
get route
exit
get high-availability status
get physical-port fp-eth0 stats
```

| BGP says | Often the reason |
|---|---|
| *Established*, but no route | a filter on one of the two sides |
| *Active* or *Connect* | no connection: VLAN, address, or a firewall blocks TCP 179 |
| *Idle* | wrong AS number, or switched off |

Is the password (MD5) the same on both sides?

## 6. Capture Packets

!!! warning "A capture holds real data"
    Only write a few packets. Keep the file safe, and delete it afterwards.

```bash
# On the edge: only BGP, and stop after 1000 packets
start capture interface fp-eth0 direction dual file edge.pcap count 1000 expression port 179
# On ESXi: first find the port number of the VM
net-stats -l | grep <vm-name>
pktcap-uw --switchport <number> --capture VnicTx,VnicRx -c 500 -o /vmfs/volumes/<datastore>/vm.pcap
```

## Logs

| Where | File or command |
|---|---|
| Manager | `/var/log/proton/nsxapi.log`, `/var/log/syslog` |
| Who changed what? | `/var/log/nsx-audit.log` |
| Edge | `get log-file syslog` |
| ESXi | `/var/log/nsx-syslog.log` |

**For support:** **System → Support Bundle**. See [Escalation](escalation.md).

## Verify resolution

- Traceflow shows *Delivered*
- The program works too, not only ping
- No open critical alarm

## See also

- [NSX — Common Issues](common-issues.md)
- [NSX — Escalation](escalation.md)
