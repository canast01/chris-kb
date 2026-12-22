---
tags:
  - architecture
  - nsx
  - nsx-4
  - vmware
description: "Integrations reference covering Host Transport Node Profiles, VMware Cloud Foundation (VCF) Integration, Physical Underlay Requirements, BGP Integration..."
---
# NSX — Integrations

<div class="kb-summary">
Integrations reference covering Host Transport Node Profiles, VMware Cloud Foundation (VCF) Integration, Physical Underlay Requirements, BGP Integration with Physical Network, Active Directory / LDAP Integration and 2 more sections.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>
![NSX — Integrations](../../../../../assets/virtualization-vmware-nsx-architecture-integrations.svg)

## Physical Network Integration

### VLAN Requirements

| Traffic Type | VLAN | MTU Requirement |
|---|---|---|
| TEP (overlay encap) | Dedicated VLAN | 1600 minimum, 9000 preferred |
| NSX Manager management | Management VLAN | 1500 standard |
| Edge uplinks (BGP) | Transit VLAN(s) | 1500 minimum |
| Edge TEP | Edge TEP VLAN | 1600 minimum |

### Routing Requirements

Physical routers must be reachable from Edge node uplink interfaces for BGP peering. The Edge VM's uplink interfaces (fp-eth0, fp-eth1) connect directly to the physical VDS portgroup in the transit VLAN.

---

## BGP Integration with Physical Network

Tier-0 gateways peer with physical routers via eBGP (typically) or iBGP. The Edge nodes host the BGP sessions and exchange routes with the physical fabric.

### Standard BGP Design

```text
Physical Router (AS 65000)
    |  eBGP
Edge Node Active (T0 Uplink)
Edge Node Standby (T0 Uplink)
```

**Route advertisement**: The Tier-0 gateway advertises connected routes (NSX overlay prefixes) to the physical router. The physical router announces a default route or specific external prefixes back to NSX.

### BGP Configuration via Policy API

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Create BGP neighbor on a Tier-0 gateway
curl -s --cacert "$CA" -u admin \
  -X PATCH \
  -H "Content-Type: application/json" \
  -d '{
    "resource_type": "BgpNeighborConfig",
    "display_name": "ToR-Switch-01",
    "neighbor_address": "10.0.0.1",
    "remote_as_num": "65000",
    "password": "bgp-auth-key"
  }' \
  "https://<nsx-manager>/policy/api/v1/infra/tier-0s/<t0-id>/locale-services/default/bgp/neighbors/tor-switch-01"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error_code":404,"error_message":"The Tier-0 gateway <t0-id> was not found"}` | Confirm the Tier-0 gateway ID exists by running `curl -s --cacert "$CA" -u admin https://<nsx-manager>/policy/api/v1/infra/tier-0s` to list available gateways. |

Verify BGP state from Edge CLI:

```bash
# SSH to Edge node
vrf <tier0-vrf-id>
get bgp neighbor summary
# Expected: all peers in Established state

get bgp neighbor 10.0.0.1 routes
get bgp neighbor 10.0.0.1 advertised-routes
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `% Unknown command` | Verify the correct vrf ID with `get logical-routers` and ensure you are using the exact command syntax for your NSX-T version. |

---

## Active Directory / LDAP Integration

NSX-T supports LDAP (Active Directory or OpenLDAP) for user authentication. LDAP users can be assigned NSX roles, eliminating the need for local admin accounts.

### Configure LDAP Identity Source

**System → Users and Roles → LDAP → Add**

| Field | Example |
|---|---|
| Name | corp-ad |
| LDAP Protocol | LDAPS (port 636) — recommended |
| Hostname | ldap.example.local |
| Base DN | DC=corp,DC=local |
| Bind DN | CN=nsxbind,OU=ServiceAccounts,DC=corp,DC=local |
| Bind Password | (service account password) |

Test connectivity before saving. NSX will validate the bind DN and base DN.

### Verify LDAP Integration via API

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
read -rsp 'admin password: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s --cacert "$CA" -K <(printf 'user = "admin:%s"\n' "$PW") "$@"; }
# List configured LDAP identity sources
api \
  https://<nsx-manager>/policy/api/v1/aaa/ldap-identity-sources

# Test LDAP search against one identity source
api \
  -X POST \
  "https://<nsx-manager>/policy/api/v1/aaa/ldap-identity-sources/<ldap-source-id>/search?filter_value=nsxadmin"

# VMware Identity Manager (vIDM) integration status, if used
api \
  https://<nsx-manager>/api/v1/node/aaa/providers/vidm/status
unset PW
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

### Assign Roles to AD Groups

**System → Users and Roles → Role Assignments → Add**

| Setting | Value |
|---|---|
| Name | CN=NSX-Admins,OU=Groups,DC=corp,DC=local |
| Identity Source | corp-ad |
| Role | Enterprise Admin |

| NSX Role | Permissions |
|---|---|
| Enterprise Admin | Full read/write; equivalent to admin |
| Operator | Read-only with some operational actions (reset stats, force failover) |
| Security Admin | DFW policy read/write; no infrastructure access |
| Auditor | Read-only |
| Network Engineer | Networking read/write; no security policy access |

---

## vSphere Distributed Switch (vDS) Integration

NSX overlays ESXi host networking by attaching TEP traffic to a vDS uplink. The VDS must be created in vCenter before NSX fabric preparation.

### Requirements

- vDS version 6.6+ for NSX 3.x; vDS 7.0+ for NSX 4.x
- At least one dedicated VLAN-backed portgroup for TEP traffic
- N-VDS (NSX Virtual Distributed Switch) isn't supported on ESXi hosts in NSX 4.x; use the vDS

### Verify vDS Port Binding on ESXi Host

```bash
# On ESXi host (SSH or shell)
# List all VDS attached to the host
esxcli network vswitch dvs vmware list

# List uplinks and their VDS mappings
esxcli network vswitch dvs vmware list | grep -A5 "Uplinks"

# Verify TEP vmkernel adapter is on vDS
esxcli network ip interface list | grep vmk

# Check TEP IP is assigned
esxcli network ip interface ipv4 get
```

---

## Log Forwarding to SIEM

NSX components forward syslog via the NSX Manager CLI or API:

```bash
# Add syslog target on NSX Manager
nsxcli
set logging-server 10.0.0.100:6514 proto tls level info serverca <siem-ca-file>

# Verify
get logging-servers

# Add syslog on Edge node (SSH to Edge)
set logging-server 10.0.0.100:514 proto udp level info
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | Duplicate logging server entry | Check existing entries with `get logging-servers` and remove the old entry (same host, port, proto and level) before re-adding. |

Key log sources to forward:

| Source | Path / Method | Content |
|---|---|---|
| NSX Manager | `set logging-server` | API audit, policy changes, alarms |
| Edge Node | Same CLI command on each Edge | BGP events, NAT, LB pool changes |
| ESXi DFW | ESXi host syslog with DFW tag | Firewall rule hits, drops |
| NSX Manager audit | `/var/log/vmware/nsx-manager/audit.log` | Admin actions, role changes |

## See also

- [NSX — How It Works](../how-it-works/)
- [NSX — Deploy](../../deploy/)
