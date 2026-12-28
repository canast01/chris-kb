---
tags:
  - nsx
  - nsx-4
  - operations
  - vmware
---
# NSX — CLI Reference

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
![NSX — CLI Reference](../../../../../assets/virtualization-vmware-nsx-operations-cli-reference.svg)

```bash
nsxcli

# NSX Manager cluster members and status
get managers
get cluster status

# Service status on this node
get services

# Specific service status
get service http
get service manager
get service controller
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

```bash
# Check NTP service and configured servers
get service ntp
get ntp-servers
get ntp-server associations

# Set NTP server
set ntp-server <ntp_ip>
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: invalid NTP server address` | Verify the NTP server IP is reachable and properly formatted (e.g., `set ntp-server 10.45.128.1`). |

```bash
# List installed certificates
get certificate api
get certificate cluster

# Thumbprint of the API cert (used for trust verification)
get certificate api thumbprint
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: certificate not found` | Verify the NSX Manager is fully initialized and the API service is running (`get service http`). |
    | `error: permission denied` | Ensure your user account has admin or certificate-read privileges in NSX Manager. |

```bash
# Show configured logging (syslog) servers
get logging-servers

# Add a syslog target (proto: tcp, udp, tls, li, li-tls, ...; level: emerg ... debug)
set logging-server <syslog_ip>:514 proto udp level info

# Remove a logging server (same arguments as when it was added)
del logging-server <syslog_ip>:514 proto udp level info
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | Logging server not removed | The removal command must use the same host, port, proto and level as the entry shown by `get logging-servers`. |

```bash
CA=/path/to/nsx-mgr-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Backup configuration and status are managed through the NSX Manager UI
# (System > Backup & Restore) or the API:
curl --cacert "$CA" -u admin https://<nsx-mgr>/api/v1/cluster/backups/config
curl --cacert "$CA" -u admin https://<nsx-mgr>/api/v1/cluster/backups/status

# Trigger a manual backup
curl --cacert "$CA" -u admin -X POST "https://<nsx-mgr>/api/v1/cluster?action=backup_to_remote"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Insufficient permissions to view backup configuration` | Ensure your user account has an admin role assigned in NSX Manager. |

```bash
nsxcli

# Summary status for all transport nodes (run on NSX Manager)
get transport-nodes status

# Operational status of a specific transport node
get transport-node <uuid> status
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Transport node <id> not found` | Verify the node UUID exists by running `get transport-nodes status` and copy the exact UUID string. |

```bash
CA=/path/to/nsx-mgr-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# The NSX CLI has no transport-zone listing command; use the Policy API
curl --cacert "$CA" -u admin \
  https://<nsx-mgr>/policy/api/v1/infra/sites/default/enforcement-points/default/transport-zones
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```
```bash
# Run on an NSX Edge node
# List tunnel endpoints (TEPs) on this node
get vteps

# Tunnel ports (Geneve) and their statistics
get tunnel-ports
get tunnel-ports stats

# BFD sessions to remote TEPs (tunnel health)
get bfd-sessions
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | Remote TEP missing from `get bfd-sessions` | Confirm the remote TEP exists (run `get vteps` on that node) and check TEP VLAN, MTU and routing. |

```bash
# NSX VIBs installed
esxcli software vib list | grep -i nsx

# VDS and NSX Port ID mapping
net-vdl2 -M all -s 0

# TEP VMkernel IP and state
esxcli network ip interface ipv4 get | grep -A2 vmk

# TEP uplink binding
esxcli network ip interface list | grep -i nsx
```

```bash
# Edge interfaces (uplinks + overlay)
get interfaces

# Geneve overlay interface
get interface nsx-geneve

# Uplink state
get interface fp-eth0
get interface fp-eth1
```

```bash
# Before putting ESXi host in maintenance mode:
# 1. Check no active vSAN resync
esxcli vsan debug resync list

# 2. Check the transport node status (nsxcli on NSX Manager)
nsxcli
get transport-node <uuid> status

# 3. After host in maintenance mode — confirm tunnels reconverged (on an Edge node)
get bfd-sessions
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

```bash
nsxcli

# List all logical switches / segments
get logical-switches

# Detail for a specific segment (VNI, replication mode, transport zone)
get logical-switch <vni-or-uuid>

# Traffic statistics for a segment
get logical-switch <vni-or-uuid> stats
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

```bash
# On an NSX Edge node: ports on all logical switches, and one port's detail/stats
get logical-switch ports
get logical-switch port <port-uuid>
get logical-switch port <port-uuid> stats

# On an ESXi host (nsxcli): status of logical switch ports on this host
get logical-switch-port status
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: logical port <id> not found` | Verify the port UUID exists by running `get logical-switch ports` and confirm the exact UUID format. |

```bash
# Segment detail, including the VNI (needed for packet analysis)
get logical-switch <vni-or-uuid>

# Which transport nodes have joined this segment?
get logical-switch <vni-or-uuid> transport-node-table

# Is the Geneve tunnel healthy? (Edge node: BFD sessions to remote TEPs)
get bfd-sessions

# On the ESXi host — confirm Geneve encap
esxcli network ip interface ipv4 get | grep vmk
esxcli network ip route ipv4 list | grep <tep_subnet>
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `logical-switch <id> not found` | Verify the segment ID exists in NSX Manager and use the correct UUID or VNI. |
    | `vmk10: no such interface` | Ensure the Geneve TEP vmkernel adapter is created on the ESXi host. |

```bash
# Check replication mode for a segment
get logical-switch <id> | grep -i replication
```

```bash
nsxcli
get logical-routers
# Output includes: UUID, VRF ID, type (TIER0 / TIER1), and Edge cluster
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: edge-cluster not found or unreachable` | Verify the edge cluster is deployed and healthy using `get edge-cluster status` on an Edge node and check network connectivity to edge nodes. |

```bash
# List all router VRFs on this Edge
get logical-routers

# Enter a specific router's VRF
vrf <vrf_id>

# Exit VRF context
exit
```

```bash
# Show routing table (all protocols)
vrf <vrf_id>
get route

# Detailed route table (next-hop, preference, metric)
get route detail

# Filter for a specific prefix
get route <prefix>/<mask>

# Forwarding information base (FIB)
get forwarding
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `% Invalid VRF <vrf_id>` | Verify the VRF ID exists with `get logical-routers` and use the correct numeric identifier. |

```bash
# BGP neighbor summary (all peers, state, prefixes)
get bgp neighbor summary

# Detailed view of a specific neighbor
get bgp neighbor <neighbor_ip>

# Routes received from a neighbor
get bgp neighbor <neighbor_ip> routes

# Routes advertised to a neighbor
get bgp neighbor <neighbor_ip> advertised-routes
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

```bash
# Static routes on this gateway
get route static
```

```bash
# All interfaces (uplinks, downlinks, loopback)
get interfaces

# Specific interface detail
get interface <name>

# Interface counters for all interfaces
get interfaces stats

# Physical (fast-path) port counters, e.g. fp-eth0
get physical-port <port-name> stats
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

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

```bash
# Connect to Edge Node via SSH (admin) and run:

# Services running on this edge
get services
get service dataplane
get service router

# Version and system resources
get version
get cpu-stats
get memory-stats

# Uplinks and overlay interfaces
get interfaces
get interface fp-eth0

# Routing (in gateway VRF context)
vrf <lr_id>
get route
get forwarding
get bgp neighbor summary

# Connectivity tests from Edge
ping <ip>
traceroute <ip>
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```
```bash
nsxcli

# Distributed firewall status and summary on this host
get firewall status
get firewall summary

# Firewall rule statistics (hit counts)
get firewall rule-stats
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```
```bash
# List all DFW filters attached to VMs on this host
summarize-dvfilter

# Output format shows: vmname -> vnic -> filter_name
# Example filter name: nic-12345-eth0-vmware-sfw.2
```

```bash
# Get DFW rules applied to a specific filter
vsipioctl getrules -f <filter_name>

# Show address sets (IP groups, security groups) used in rules
vsipioctl getaddrsets -f <filter_name>

# Per-rule hit statistics for a filter
vsipioctl getrules -f <filter_name> -s

# Show rules, address sets and containers together
vsipioctl getfwconfig -f <filter_name>
```

```bash
# Step 1 — find the VM's world ID
esxcli vm process list | grep -A5 <vm_name>

# Step 2 — list filters and match to VM
summarize-dvfilter | grep -A3 <vm_name>

# Step 3 — inspect rules for that filter
vsipioctl getrules -f <filter_name_from_step2>
```
```text
# Sample getrules output:
ruleset domain-c12:500  {
  rule 1234 at 1 inout protocol any from any to any accept;
  rule 1235 at 2 inout protocol tcp from addrset sg-web to addrset sg-db port {3306} accept;
  rule 2 at 99 inout protocol any from any to any drop;
}
```
```bash
# Confirm DFW is enforced on a VM (filter count > 0)
summarize-dvfilter | grep -c <vm_name>

# Check if a rule is being hit (non-zero pkt count)
vsipioctl getrules -f <filter_name> -s | grep <rule_id>

# Add VM to DFW exclusion list (NSX Manager only, not CLI)
# System → Fabric → Nodes → Host Transport Nodes → DFW Exclusion List
```

```bash
CA=/path/to/nsx-mgr-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# The NSX CLI has no NAT rule listing command; use the Policy API.
# NAT rules on a Tier-1 gateway (<nat-id> is USER, DEFAULT, NAT64 ...)
curl --cacert "$CA" -u admin \
  https://<nsx-mgr>/policy/api/v1/infra/tier-1s/<t1-id>/nat/USER/nat-rules

# NAT statistics for the Tier-1 gateway
curl --cacert "$CA" -u admin \
  https://<nsx-mgr>/policy/api/v1/infra/tier-1s/<t1-id>/nat/statistics

# Verify interface has correct uplink for NAT (Edge node CLI)
get interfaces
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```
```bash
# Run on the NSX Edge node that hosts the load balancer
# All load balancers on this Edge and their status
get load-balancers
get load-balancers status

# Virtual servers (VIPs) and pools of one load balancer
get load-balancer <lb-uuid> virtual-servers
get load-balancer <lb-uuid> pools

# Pool member health
get load-balancer <lb-uuid> pools status
get load-balancer <lb-uuid> pool <pool-uuid> status

# Statistics per virtual server
get load-balancer <lb-uuid> virtual-server <vs-uuid> stats

# Check Edge data-plane CPU — LB is Edge-hosted, CPU bound under high load
get dataplane cpu stats
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: pool <pool_id> does not exist` | Run `get load-balancer <lb-uuid> pools` first to list valid pool IDs and use the exact ID from the output. |
    | Pool member DOWN | Verify the DFW allows the health check port, the application listens on the expected port, and the monitor type matches the application (HTTP vs TCP). |

```bash
# Interactive CLI
nsxcli

# Or single command
nsxcli -c "get managers"
```

```bash
CA=/path/to/nsx-mgr-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Traceflow is launched from the NSX Manager UI:
# Plan & Troubleshoot → Traceflow
# Or via the Policy API: list traceflows, then read one's observations
curl --cacert "$CA" -u admin https://<nsx-mgr>/policy/api/v1/infra/traceflows
curl --cacert "$CA" -u admin \
  https://<nsx-mgr>/policy/api/v1/infra/traceflows/<traceflow-id>/observations
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```
```bash
# Capture on uplink (physical interface), displayed on the terminal (Ctrl-C to stop)
start capture interface fp-eth0

# Capture both directions to a file for Wireshark analysis, with a filter expression
start capture interface fp-eth0 direction dual file cap.pcap count 1000 expression ip 10.0.0.1
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```
```bash
# List log files available from the CLI, then view or follow one
get log-file list
get log-file manager.log
get log-file manager.log follow

# Set log level (Manager node)
set service manager logging-level debug
set service manager logging-level info      # reset after troubleshooting

```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```
```bash
# Ping from NSX Manager node
vrf <lr_id>
ping <destination_ip>
ping <destination_ip> repeat 100 size 1400

# Traceroute through overlay
traceroute <destination_ip>

# Test DNS resolution from Edge
nslookup <hostname>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Server can't find <hostname>: NXDOMAIN` | Confirm the DNS forwarder on the Edge with `get dns-forwarder status` and verify upstream DNS servers are reachable. |

```bash
# Check BGP session state (run on Edge in gateway VRF)
vrf <lr_id>
get bgp neighbor summary

# BGP route counts per neighbor
get bgp neighbor <neighbor_ip>

# Advertised routes to a peer
get bgp neighbor <neighbor_ip> advertised-routes

# Received routes from a peer
get bgp neighbor <neighbor_ip> routes

# Full forwarding table
get forwarding

# Check for route to a specific prefix
get route <prefix>/<mask>
```

```bash
# NSX Manager cluster health
get managers
get cluster status

# Individual service status
get service manager
get service http
get service controller

# Transport node connectivity
get transport-nodes status
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```
```bash
CA=/path/to/nsx-mgr-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# The NSX CLI has no IP pool commands; use the Policy API
curl --cacert "$CA" -u admin https://<nsx-mgr>/policy/api/v1/infra/ip-pools
curl --cacert "$CA" -u admin \
  https://<nsx-mgr>/policy/api/v1/infra/ip-pools/<pool-id>/ip-allocations
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```
```bash
CA=/path/to/nsx-mgr-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Node certificates (NSX CLI)
get certificate api
get certificate cluster

# All certificates managed by NSX (API)
curl --cacert "$CA" -u admin https://<nsx-mgr>/api/v1/trust-management/certificates
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```
```bash
CA=/path/to/nsx-mgr-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Backup status and history (API; backups are configured under System > Backup & Restore)
curl --cacert "$CA" -u admin https://<nsx-mgr>/api/v1/cluster/backups/status
curl --cacert "$CA" -u admin https://<nsx-mgr>/api/v1/cluster/backups/history

# Trigger a manual backup
curl --cacert "$CA" -u admin -X POST "https://<nsx-mgr>/api/v1/cluster?action=backup_to_remote"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```
## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## See also

- [NSX — Standard Procedures](../procedures/)
- [NSX — Scripts](../scripts/)
- [NSX — Health Checks](../health-checks/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
