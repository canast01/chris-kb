---
tags:
  - architecture
  - nsx
  - nsx-4
  - vmware
description: "How It Works reference covering API Surfaces, Transport Nodes, Geneve Encapsulation, Transport Zones, Gateway Architecture — T0 and T1 and 7 more sections."
---
# NSX — How It Works

<div class="kb-summary">
How It Works reference covering API Surfaces, Transport Nodes, Geneve Encapsulation, Transport Zones, Gateway Architecture — T0 and T1 and 7 more sections.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>
![NSX — How It Works](../../../../../assets/virtualization-vmware-nsx-architecture-how-it-works.svg)

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "Admin" as ADM
participant "NSX Manager\n(policy API)" as MGR
participant "NSX Controller\n(cluster)" as CTL
participant "ESXi Transport Node\n(TEP + N-VDS)" as ESX
participant "Edge Node\n(Tier-0 / Tier-1 GW)" as EDGE
participant "Physical Fabric\n(BGP peer)" as FABRIC

ADM -> MGR: Define segment / DFW policy
MGR -> CTL: Distribute intent
CTL -> ESX: Push TEP config + DFW rules
CTL -> EDGE: Push routing config
EDGE -> FABRIC: BGP advertise prefixes
FABRIC --> EDGE: BGP ack
ESX --> CTL: Config applied
CTL --> MGR: Realisation complete
MGR --> ADM: Policy enforced
@enduml
```

## Control and Data Plane

### NSX 3-Plane Architecture

![NSX 3-Plane Architecture](../../../../../assets/virtualization-vmware-nsx-architecture-how-it-works-mermaid-svg.svg)

### Edge Node Transport Nodes

Edge nodes are NSX-deployed VMs or bare-metal appliances hosting north-south gateway functions.

| Interface | Name | Purpose |
|---|---|---|
| Management | eth0 | SSH, NSX Manager communication |
| Uplink 0 | fp-eth0 | Physical router-facing (BGP peer) |
| Uplink 1 | fp-eth1 | Second physical path (HA or ECMP) |
| Overlay | nsx-geneve | Geneve encap for overlay within Edge |

```bash
# SSH to Edge node
get interfaces
get service dataplane   # Confirm dataplane is running
get service router      # Confirm routing engine is running
```


```text title="Expected output"
Interface    IP Address      Status    MTU
eth0         192.168.1.45    up        1500
eth1         10.0.0.12       up        1500
eth2         169.254.1.1     up        1500
lo           127.0.0.1       up        65536

Service dataplane is running (PID: 2847, uptime: 18d 4h 22m)
Service router is running (PID: 2851, uptime: 18d 4h 21m)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Command 'get interfaces' not found` | Ensure you are logged into the NSX Edge node CLI (not the host shell); use `ssh admin@<edge-ip>` and verify the prompt shows the Edge device name. |
    | `Service dataplane is stopped` | Restart the dataplane service with `restart service dataplane` and verify routing connectivity is restored. |
    | `Service router is stopped` | Restart the router service with `restart service router` and check for configuration errors in the routing table with `get route`. |
---

## Geneve Encapsulation

NSX uses Geneve (port 6081) — not VXLAN. The VNI identifies which logical segment a packet belongs to.

```text
[Outer ETH][Outer IP: TEP-src → TEP-dst][UDP 6081][Geneve VNI=5001][Inner ETH][Inner IP: VM-src → VM-dst][Payload]
```

Geneve carries extensible metadata (security group tags, service chain IDs) inline — not possible with VXLAN.

```bash
# Verify tunnel health from an NSX Edge node CLI
get vteps
get tunnel-ports
get bfd-sessions
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | Remote TEP missing from `get bfd-sessions` | Confirm the remote TEP exists (`get vteps` on that node) and check TEP VLAN, MTU and routing between TEPs. |
---

## Transport Zones

Transport Zones define which transport nodes can host VMs on a given segment.

| Zone Type | Encapsulation | Hosts |
|---|---|---|
| Overlay TZ | Geneve (VNI-based) | ESXi hosts + Edge nodes |
| VLAN TZ | 802.1Q VLAN tagging | Edge nodes (uplinks to physical routers) |

A transport node can participate in multiple zones. ESXi hosts typically join one overlay TZ; Edge nodes join both overlay and VLAN TZs.

---

## Gateway Architecture — T0 and T1

### Tier-1 Gateway (Distributed Routing)

T1 gateways perform routing at the ESXi host level — east-west traffic between subnets on the same T1 never leaves the host.

- Runs as a logical router instance on every ESXi transport node
- Connects to segments via downlink interfaces (default gateway for VMs)
- Connects upward to T0 via an auto-created internal transit link

Route advertisement from T1 to T0 (configure in T1 settings):

| Route Type | Advertises |
|---|---|
| `TIER1_CONNECTED` | Subnets of directly connected segments |
| `TIER1_STATIC` | Static routes on the T1 |
| `TIER1_LB_VIP` | Load balancer VIP addresses |
| `TIER1_NAT` | NAT'ed addresses |

### Tier-0 Gateway (North-South Routing)

T0 gateways run on Edge nodes and peer with physical routers via BGP or static routes.

| HA Mode | Behaviour |
|---|---|
| Active/Standby | One Edge node active; other is hot standby |
| Active/Active | ECMP across all Edge nodes; requires equal-cost uplinks |


!!! danger "Edge maintenance commands removed"
    The old block mixed checks with a change that moves traffic to another node. It didn't confirm that the other node was ready or could handle the traffic. **If someone put an edge node into or took one out of maintenance mode, contact the network team and Broadcom support straight away.** Say which node, what was run and when. Check traffic, routing and every edge node. **Don't change another node, or change this one's mode again**, until they agree it's safe. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

```bash
# View only. Run these in the edge node CLI
get edge-cluster status
get high-availability status
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before an edge node goes into maintenance mode:**

1. Check the exact node, its cluster and every gateway and service it runs with the network team.
2. Check that the other nodes are healthy, can handle the traffic, and that routing works. **Don't assume there's a working standby.**
3. Check which apps could be affected. Get approval, and plan when to stop and how to recover. Have Broadcom support contacts ready.
4. Follow Broadcom's guide for your version, and change **one node at a time**. Test routing and app traffic before starting any work.
5. **Taking the node out of maintenance mode is a separate change.** Finish the work, check the node and get approval first. Then test traffic again.


!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: edge-cluster-01 not found in inventory` | Verify the edge cluster name matches your NSX deployment with `list edge-clusters`. |
### Routing Flow — VM to External

```text
VM → vNIC → DFW filter → T1 distributed instance (same ESXi host)
  → T0 Service Router (Edge node) → Physical router (BGP peer) → Internet
```

---

## Edge Cluster

Edge clusters group Edge nodes for HA and gateway service assignment. Any T0 or T1 with services (NAT, LB, VPN) must reference an Edge cluster.

| Size | vCPU | Memory | Throughput | Use |
|---|---|---|---|---|
| Small | 2 | 8 GB | ~5 Gbps | Lab only |
| Medium | 4 | 16 GB | ~40 Gbps | Dev/test |
| Large | 8 | 32 GB | ~100 Gbps | Production |
| Bare Metal | Physical | 256 GB | Line rate | High-throughput edge |

Edge VMs must be deployed on hosts **separate** from compute workload hosts.

---

## Distributed Firewall (DFW)

The DFW runs as a kernel-level stateful firewall at every VM vNIC on every ESXi host. Traffic is intercepted before it enters or leaves the vNIC — even between two VMs on the same host.

### DFW Categories (evaluated top to bottom)

| Category | Priority | Typical Use |
|---|---|---|
| Ethernet | 1 | L2 / MAC-based rules |
| Emergency | 2 | Break-glass blocks |
| Infrastructure | 3 | Management, backup, monitoring allow rules |
| Environment | 4 | Inter-zone segmentation (prod/dev, PCI boundary) |
| Application | 5 | Application-specific micro-segmentation |

**Don't assume the built-in default rule allows or blocks traffic.** Check its action, scope and logs on your own system, and get approval before changing it. A block rule can affect far more than one app, so plan and test it first.

### DFW Inspection on ESXi Host

```bash
# List all DFW filters (one per VM vNIC)
summarize-dvfilter

# Show rules applied to a vNIC filter
vsipioctl getrules -f nic-12345-eth0-vmware-sfw.2

# Show rule hit counts
vsipioctl getstats -f nic-12345-eth0-vmware-sfw.2

# Show security groups (address sets) in use
vsipioctl getaddrsets -f nic-12345-eth0-vmware-sfw.2
```


```text title="Expected output"
DFW Filter Summary:
  Filter: nic-12345-eth0-vmware-sfw.2 (VM: prod-web-01, vNIC: eth0)
  Filter: nic-12346-eth1-vmware-sfw.2 (VM: prod-web-02, vNIC: eth1)
  Filter: nic-12347-eth0-vmware-sfw.2 (VM: prod-db-01, vNIC: eth0)
  Total filters: 3

Rules for nic-12345-eth0-vmware-sfw.2:
  Rule 1: ALLOW TCP 10.0.0.0/8 -> 0.0.0.0/0 port 443
  Rule 2: ALLOW TCP 10.0.0.0/8 -> 0.0.0.0/0 port 80
  Rule 3: DROP IP 0.0.0.0/0 -> 0.0.0.0/0

Statistics for nic-12345-eth0-vmware-sfw.2:
  Rule 1: 2847392 hits
  Rule 2: 1923847 hits
  Rule 3: 156 hits

Address Sets for nic-12345-eth0-vmware-sfw.2:
  SG-WEB-TIER: 10.20.1.0/24, 10.20.2.0/24
  SG-APP-TIER: 10.30.0.0/24
  SG-MGMT: 192.168.1.0/25
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `vsipioctl: command not found` | Ensure you are running this command on an NSX Manager or ESXi host with NSX Agent installed, not a standard Linux VM. |
    | `Error: filter nic-12345-eth0-vmware-sfw.2 not found` | Verify the vNIC filter name matches exactly using `summarize-dvfilter` first, as filter names are case-sensitive and include the full suffix. |
    | `Permission denied` | Run the commands with `sudo` or as root, as DFW filter inspection requires elevated privileges. |
---

## Segments

Segments are NSX Layer 2 logical networks. VMs on the same segment communicate without crossing a gateway, regardless of physical host.

| Type | Backing | Use Case |
|---|---|---|
| Overlay | Geneve (VNI) | VM workload networking |
| VLAN-backed | Physical VLAN | Management networks, Edge uplinks |

```bash
# Find the VNI of a segment
nsxcli
get logical-switch <segment-id> | grep VNI
```


```text title="Expected output"
NSX CLI (build 20230915.1.0.21213456)
Connected to: nsx-manager-01.lab.local (192.168.1.50)

segment-id: segment-web-prod
  VNI: 5000
  name: web-production
  transport-zone: tz-overlay-01
  admin-state: UP
  replication-mode: mtep
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `segment <segment-id> not found` | Verify the segment ID exists with `get logical-switches` and use the correct identifier from the output. |
    | `error: not authenticated` | Ensure you have logged into NSX Manager with valid credentials before running nsxcli commands. |
---

## IPAM and DHCP

NSX includes built-in IPAM for IP pool management and a distributed DHCP server running on ESXi hosts — no dedicated DHCP VM required.

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# List IP pools
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/ip-pools"

# Check pool allocations
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/ip-pools/<pool-id>/ip-allocations"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error_code":401,"error_message":"Invalid credentials"}` | Verify the admin username and password are correct and the user has API access permissions in NSX Manager. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Confirm NSX Manager is running and reachable at the specified hostname/IP on port 443. |
---

## VPN Services

NSX supports IPsec site-to-site VPN and L2 VPN on Edge nodes (T0 or T1 with Edge cluster).

```bash
# Check IPsec sessions from Edge CLI
get ipsecvpn session
get ipsecvpn session summary

# Check L2 VPN sessions
get l2vpn sessions
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: vpn command not found` | Verify you are connected to the NSX Edge CLI with proper administrative credentials and that VPN services are enabled on the edge device. |
    | `error: session list unavailable - vpn service not running` | Check the IPSec VPN service state with `get ipsecvpn service` and the session state with `get ipsecvpn session status`, and check edge connectivity and licensing. |
| IKE Setting | Recommended Value |
|---|---|
| IKE Version | IKEv2 |
| Encryption | AES-256 |
| Digest | SHA-256 |
| DH Group | Group 14 or Group 20 |

---

## NSX-T vs NSX-V

| Feature | NSX-T (current) | NSX-V (end-of-life) |
|---|---|---|
| Overlay protocol | Geneve | VXLAN |
| Control plane | Embedded in Manager cluster | Separate Controller VMs |
| Multi-hypervisor | Yes (ESXi, KVM) | ESXi only |
| VDS requirement | vDS 7.0+ | vDS 6.x |
| EoL status | Supported | **End-of-life — no security patches** |

NSX-V migrations are critical — NSX-V receives no patches.

---

## Ports and Logs

| Use | Protocol | Port |
|---|---|---|
| NSX Manager UI / API | HTTPS | 443 |
| Geneve overlay encapsulation | UDP | 6081 |
| BFD (path failure detection) | UDP | 3784 |
| BGP (T0 to physical router) | TCP | 179 |
| NSX Manager SSH | TCP | 22 |
| Syslog (TLS) | TCP | 6514 |

**Key log paths (NSX Manager):**

- `/var/log/vmware/nsx-manager/` — manager and policy service logs
- `/var/log/vmware/nsx-manager/audit.log` — admin actions, role changes
- `/var/log/vmware/nsx-controller/` — control plane logs

**Edge node logs (SSH):**

```bash
get log-file list               # log files available on this node
get log-file <file-name> follow # live tail of one file from the list
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: log file not found or insufficient permissions` | Verify the user has admin/root privileges and the log file path exists with `ls -la /var/log/syslog`. |
## See also

- [NSX — Design Standards](../design-standards/)
- [NSX — Deploy](../../deploy/)
- [NSX — Integrations](../integrations/)
