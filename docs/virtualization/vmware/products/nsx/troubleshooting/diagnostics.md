---
tags:
  - nsx
  - nsx-4
  - troubleshooting
  - vmware
search:
  boost: 1.5
description: "NSX diagnostic commands: check cluster and transport node health with nsxcli, inspect manager and audit logs, diagnose Edge BGP routing, inspect DFW..."
---
# NSX — Diagnostics

<div class="kb-summary">
NSX diagnostic commands: check cluster and transport node health with nsxcli, inspect manager and audit logs, diagnose Edge BGP routing, inspect DFW filters on ESXi hosts with vsipioctl, run Traceflow for hop-by-hop path analysis, capture packets on Edge and ESXi, and generate the NSX support bundle for VMware SRs.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>
![NSX — Diagnostics](../../../../../assets/virtualization-vmware-nsx-troubleshooting-diagnostics.svg)

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
step_1_check_nsx_manager_cluster_hea: "Step 1 — Check NSX Manager cluster health" {shape: rectangle}
step_2_check_alarms_and_transport_no: "Step 2 — Check alarms and transport node status" {shape: rectangle}
step_3_diagnose_tep_connectivity_on_: "Step 3 — Diagnose TEP connectivity on ESXi hosts" {shape: rectangle}
step_4_inspect_dfw_filters_on_esxi: "Step 4 — Inspect DFW filters on ESXi" {shape: rectangle}
step_5_diagnose_edge_node_routing_an: "Step 5 — Diagnose Edge node routing and BGP" {shape: rectangle}
step_6_run_traceflow_for_hopbyhop_pa: "Step 6 — Run Traceflow for hop-by-hop path analysis" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> step_1_check_nsx_manager_cluster_hea: investigate
symptom -> step_2_check_alarms_and_transport_no: investigate
symptom -> step_3_diagnose_tep_connectivity_on_: investigate
symptom -> step_4_inspect_dfw_filters_on_esxi: investigate
symptom -> step_5_diagnose_edge_node_routing_an: investigate
symptom -> step_6_run_traceflow_for_hopbyhop_pa: investigate
step_1_check_nsx_manager_cluster_hea -> resolution
step_2_check_alarms_and_transport_no -> resolution
step_3_diagnose_tep_connectivity_on_ -> resolution
step_4_inspect_dfw_filters_on_esxi -> resolution
step_5_diagnose_edge_node_routing_an -> resolution
step_6_run_traceflow_for_hopbyhop_pa -> resolution
```

## Before you begin

- **Access:** SSH to an NSX Manager node (admin user); NSX UI credentials; ESXi root SSH access; Edge node admin SSH access
- **Gather first:** the specific symptom (VM unreachable, BGP down, DFW rule unexpected behavior, transport node alarm), affected segment or gateway name, and when the issue started
- **Scope:** confirm whether the issue affects one VM, one segment, one Edge gateway, or the entire NSX Manager cluster

---

## Step 1 — Check NSX Manager cluster health

```bash
# SSH to NSX Manager node
ssh admin@<nsx-manager-ip>

# Enter NSX CLI
nsxcli

# Manager cluster and node status
get cluster status
# Expected: all 3 nodes STABLE

get managers
# Shows: node IDs, IPs, roles

# All NSX services
get services
get service manager     # Management plane
get service controller  # Control plane
get service http        # API

# Version and node inventory
get version
get nodes
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Cluster Status: UNSTABLE` | Check node connectivity and disk space on all three managers using `get cpu-stats`, `get memory-stats` and `get filesystem-stats`; restart the manager service if a node is stuck. |
    | `Corfu-cluster status: QUORUM_LOST` | Ensure all three NSX Manager nodes are running and network connectivity between them is healthy; check group status with `get cluster status verbose`. |

---

## Step 2 — Check alarms and transport node status

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Open critical alarms via REST API — open critical alarms with source and message
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/alarms?status=OPEN&severity=CRITICAL" | python3 -c "
import sys, json
d = json.load(sys.stdin)
print(f'Critical alarms: {d.get(\"result_count\",0)}')
for a in d.get('results',[]):
    src  = a.get('alarm_source',{}).get('display_name','?')
    summ = a.get('summary','')[:120]
    print(f'  {src}: {summ}')
"

# All transport nodes and their connection state
get transport-nodes status
# Expected: all nodes CONNECTED; problem = DISCONNECTED or DEGRADED

# Tunnel health (run on an Edge node): TEPs, tunnel ports, BFD sessions
get vteps
get tunnel-ports
get bfd-sessions
# Expected: all BFD sessions up; problem = down sessions

# Via REST API — specific transport node state
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/transport-nodes/<tn-id>/state" | python3 -c "
import sys, json
d = json.load(sys.stdin)
print(f'State: {d.get(\"state\",\"?\")}')
print(f'Transport failures: {d.get(\"transport_failures\",[])}')
"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## Step 3 — Diagnose TEP connectivity on ESXi hosts

```bash
# SSH to the ESXi host as root

# Verify NSX VIBs are installed
esxcli software vib list | grep -i nsx
# Expected: nsx-vib entries present

# TEP vmkernel interface IP
esxcli network ip interface ipv4 get
# Look for: vmk10 (and vmk11 with two TEPs) with the TEP IP assigned

# TEP route to reach remote TEPs
esxcli network ip route ipv4 list | grep <tep-subnet>

# Test TEP connectivity to a remote ESXi host TEP
vmkping -S vxlan -I vmk10 <remote-tep-ip>
# Expected: 0% loss

# Test MTU — Geneve requires 1600 bytes; test with DF bit set
vmkping -S vxlan -I vmk10 -d -s 1572 <remote-tep-ip>
# -d = DF bit; -s 1572 = data payload (adds 28 bytes = 1600 total)
# Problem: packet loss = MTU mismatch on the physical underlay
```

---

## Step 4 — Inspect DFW filters on ESXi

```bash
# SSH to ESXi host as root

# List all DFW filter instances (one per vNIC)
summarize-dvfilter
# Or filter for a specific VM
summarize-dvfilter | grep <vm-name>
# Note the filter name (e.g., nic-123456-eth0-vmware-sfw.2)

# View rules applied to a specific filter
vsipioctl getrules -f <filter-name>
# Shows: rule ID, action (pass/drop), source/dest IPs, ports, direction

# View rule hit statistics (to identify which rule is blocking)
vsipioctl getrules -f <filter-name> -s
# Shows: per-rule packet/byte counters — high counts on a drop rule = culprit

# View security group members (address sets) used in this filter
vsipioctl getaddrsets -f <filter-name>

# View the full firewall configuration of the filter
vsipioctl getfwconfig -f <filter-name>

# VDS and VNI mapping (overlay to host port mapping)
net-vdl2 -M all -s 0
```

---

## Step 5 — Diagnose Edge node routing and BGP

```bash
# SSH to Edge node as admin

# List all logical routers (T0/T1 VRFs) on this Edge
get logical-routers
# Note the vrf ID for the T0 gateway

# Enter the T0 VRF context
vrf <vrf-id>

# BGP neighbor summary
get bgp neighbor summary
# Expected: all peers in Established state
# Problem: Idle, Active, or Connect = BGP session not formed

# BGP peer detail
get bgp neighbor <peer-ip>
get bgp neighbor <peer-ip> routes
get bgp neighbor <peer-ip> advertised-routes

# Routing table
get route
get route detail

# Exit VRF
exit

# Edge interface counters (check for errors on uplink)
get interfaces
get interface fp-eth0
get physical-port fp-eth0 stats

# Edge HA status
get edge-cluster status
get high-availability status
get high-availability channels

# Edge system resources
get cpu-stats
get memory-stats
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```
---

## Step 6 — Run Traceflow for hop-by-hop path analysis

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
read -rsp 'admin password: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s --cacert "$CA" -K <(printf 'user = "admin:%s"\n' "$PW") "$@"; }
# Via NSX UI (recommended): Plan > Traceflow
# Select source logical port, inject ICMP/TCP/UDP packet, view hop results

# Via Policy REST API (create or update a traceflow config):
api \
  -X PUT \
  -H "Content-Type: application/json" \
  -d '{
    "segment_port_path": "/infra/segments/<segment-id>/ports/<port-id>",
    "packet": {
      "eth_header": {
        "src_mac": "<source-vm-mac>",
        "dst_mac": "<gateway-or-dest-mac>"
      },
      "ip_header": {
        "src_ip": "10.0.1.10",
        "dst_ip": "10.0.2.20",
        "ttl": 64,
        "protocol": 1
      },
      "transport_header": {"icmp_echo_request_header": {"id": 1, "sequence": 1}},
      "resource_type": "FieldsPacketData",
      "transport_type": "UNICAST"
    }
  }' \
  "https://<nsx-manager>/policy/api/v1/infra/traceflows/<traceflow-id>"

# Poll for Traceflow results
api \
  "https://<nsx-manager>/policy/api/v1/infra/traceflows/<traceflow-id>/observations"
# Look for: DROPPED observations with the rule ID that blocked the packet

# Check policy realisation (segment, DFW policy, T0 gateway)
api \
  "https://<nsx-manager>/policy/api/v1/infra/segments/<segment-id>/state"
api \
  "https://<nsx-manager>/policy/api/v1/infra/tier-0s/<t0-id>/state"
unset PW
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## Step 7 — Packet capture and collect support bundle

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Packet capture on Edge node uplink
ssh admin@<edge-ip>
start capture interface fp-eth0

# Write to PCAP file for Wireshark, filtered on a BGP peer
start capture interface fp-eth0 direction dual file edge-cap.pcap count 1000 expression ip 10.0.0.1 port 179

# Packet capture on ESXi host (physical NIC)
pktcap-uw --capture Uplink --switchport <portid> --outfile /tmp/vmnic-cap.pcap --count 500
pktcap-uw --capture VmVnic --switchport <portid> --outfile /tmp/vm-cap.pcap --count 200
pktcap-uw --capture Uplink --switchport <portid> --filter "port 6081" --outfile /tmp/geneve-cap.pcap

# Find portID for a VM's vNIC
net-stats -l | grep <vm-name>

# Generate NSX support bundle (includes all Manager + Edge + transport node logs)
curl -s --cacert "$CA" -u admin \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"nodes": ["<node-uuid>"], "log_age_limit": 2}' \
  "https://<nsx-manager>/api/v1/administration/support-bundles?action=collect"

# Edge support bundle (from each Edge node CLI)
ssh admin@<edge-ip>
get support-bundle file edge-bundle.tgz

# Cluster status snapshot for the SR
nsxcli
get cluster status > /tmp/cluster-status.txt
get transport-nodes status >> /tmp/cluster-status.txt
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## Log locations

| Component | Path / Command | What to look for |
|---|---|---|
| NSX Manager | `/var/log/vmware/nsx-manager/manager.log` | Config realisation, cluster errors |
| Audit log | `/var/log/vmware/nsx-manager/audit.log` | Admin actions, role changes |
| BFD (routing) | `/var/log/bfd.log` (on Manager/Edge) | Fast link failure detection events |
| NSX syslog | `/var/log/nsx-syslog` | Aggregated events; forward to SIEM |
| ESXi DFW | `vsipioctl getrules -f <filter> -s` on ESXi | Per-rule drop hit counts |
| Edge | `/var/log/nsx-*.log` on Edge VM | BGP, routing, packet forwarding errors |
| Support bundle | `POST /api/v1/administration/support-bundles?action=collect` | All-in-one — required for VMware SR |

---

## See also

- [NSX — Common Issues](../common-issues/)
- [NSX — Escalation](../escalation/)

## Verify resolution

- `get cluster status` in nsxcli shows all 3 Manager nodes STABLE
- `get transport-nodes status` shows all transport nodes CONNECTED
- `get bfd-sessions` on each Edge node shows all tunnel BFD sessions up
- Traceflow test from source VM to destination returns DELIVERED with no DROPPED observation
- `get bgp neighbor summary` on the Edge shows all peers Established
- `GET /api/v1/alarms?status=OPEN` returns no CRITICAL or HIGH severity open alarms
