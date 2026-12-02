---
tags:
  - nsx
  - nsx-t
  - networking
  - cli-reference
description: "Essential NSX-T CLI commands for NSX Manager, transport nodes, logical networking, Distributed Firewall, and Edge node operations — plus curl REST API..."
---
# NSX-T CLI Cheat Sheet

*Applies to: All products*

<div class="kb-summary">
Essential NSX-T CLI commands for NSX Manager, transport nodes, logical networking, Distributed Firewall, and Edge node operations — plus curl REST API examples for key queries.
</div>

![NSX-T CLI Cheat Sheet](../../assets/reference-cheat-sheets-nsx-cli.svg)

## NSX Manager CLI (SSH to NSX Manager)

| Command | Description | Example |
|---|---|---|
| `get managers` | List NSX Manager cluster members and state | `get managers` |
| `get certificate api` | Show the API certificate thumbprint | `get certificate api` |
| `get cluster config` | Display cluster configuration | `get cluster config` |
| `get controller` | Show controller service status | `get controller` |
| `get services` | List all running services and their status | `get services` |

## Transport Nodes

| Command | Description | Example |
|---|---|---|
| `get transport-nodes` | List all transport nodes and state | `get transport-nodes` |
| `get host-switch-profiles` | Show host switch profile assignments | `get host-switch-profiles` |
| `get fabric-nodes` | List all fabric (compute) nodes | `get fabric-nodes` |

## Logical Networking

| Command | Description | Example |
|---|---|---|
| `get logical-switches` | List all logical switches | `get logical-switches` |
| `get logical-routers` | List all logical routers (T0/T1) | `get logical-routers` |
| `get logical-router ports` | Show ports for all logical routers | `get logical-router ports` |

## Distributed Firewall

| Command | Description | Example |
|---|---|---|
| `get firewall stats` | Show DFW statistics | `get firewall stats` |
| `get firewall rules` | List DFW rules on this node | `get firewall rules` |
| `get security-groups` | List security group membership | `get security-groups` |

## REST API Examples (curl)

```bash
BASE="https://nsx-mgr"
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
read -rsp 'NSX admin password: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s --cacert "$CA" -K <(printf 'user = "admin:%s"\n' "$PW") "$@"; }

# List transport zones
api $BASE/api/v1/transport-zones | python3 -m json.tool

# List segments (Policy API)
api $BASE/policy/api/v1/infra/segments | python3 -m json.tool

# Get DFW rule count
api $BASE/policy/api/v1/infra/domains/default/security-policies \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print('Policies:', d['result_count'])"
unset PW
```


```text title="Expected output"
{
  "results": [
    {
      "id": "tz-1",
      "display_name": "TZ-Overlay",
      "transport_type": "OVERLAY",
      "host_switch_name": "nvds-overlay"
    },
    {
      "id": "tz-2",
      "display_name": "TZ-VLAN",
      "transport_type": "VLAN",
      "host_switch_name": "nvds-vlan"
    }
  ],
  "result_count": 2
}
{
  "results": [
    {
      "id": "seg-web-prod",
      "display_name": "Web-Production",
      "subnets": [
        {
          "gateway_address": "10.1.0.1/24"
        }
      ]
    },
    {
      "id": "seg-db-prod",
      "display_name": "Database-Production",
      "subnets": [
        {
          "gateway_address": "10.2.0.1/24"
        }
      ]
    }
  ],
  "result_count": 2
}
Policies: 12
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: command not found` | Install `python3-json.tool` or use `python3 -m json.tool` instead (the script already uses the latter, so verify Python 3 is installed). |
    | `401 Unauthorized` | Verify credentials in `AUTH` variable match NSX admin account; reset password if needed via NSX UI or `set user admin password` CLI command. |
## Edge Node

| Command | Description | Example |
|---|---|---|
| `get uplinks` | Show Edge uplink interface status | `get uplinks` |
| `get arp table` | Display the ARP table on this Edge | `get arp table` |
| `get route table` | Show the routing table | `get route table` |
| `get bgp neighbor` | List BGP neighbors and session state | `get bgp neighbor` |

## See Also

- [NSX-T Operations](../../../virtualization/vmware/products/nsx/operations/procedures/)
- [NSX-T Health Checks](../../../virtualization/vmware/products/nsx/operations/health-checks/)
- [NSX-T Troubleshooting](../../../virtualization/vmware/products/nsx/troubleshooting/common-issues/)
