---
tags:
  - nsx
  - networking
description: "Top-10 NSX commands for transport nodes, segments, T0/T1 gateways, and DFW via the NSX Manager CLI and REST API."
---
# NSX Cheat Sheet

*Applies to: All products*

<div class="kb-summary">
Top-10 NSX commands for transport nodes, segments, T0/T1 gateways, and DFW via the NSX Manager CLI and REST API.
</div>
![NSX Cheat Sheet](../../assets/reference-cheat-sheets-nsx.svg)

## NSX Manager CLI (SSH to NSX Manager)

```bash
get version                                    # NSX version and build
get cluster status                             # cluster node health
get transport-nodes                            # all transport nodes and state
get logical-switch                             # list all logical switches (MP API)
get bgp neighbor                               # BGP peer state on Edge nodes
get interface                                  # interfaces on Edge/Manager
get certificate cluster                        # cluster certificate thumbprint
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Certificate verification failed` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and add it the way this tool's guide says. If the name or certificate is wrong, have its owner fix it. |

## REST API (curl examples)

```bash
BASE="https://nsx-mgr"
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
read -rsp 'NSX admin password: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s --cacert "$CA" -K <(printf 'user = "admin:%s"\n' "$PW") "$@"; }

# Transport nodes
api $BASE/api/v1/transport-nodes | python3 -m json.tool

# Segments (Policy API)
api $BASE/policy/api/v1/infra/segments | python3 -m json.tool

# T0 gateways
api $BASE/policy/api/v1/infra/tier-0s | python3 -m json.tool

# Firewall rules (DFW)
api $BASE/policy/api/v1/infra/domains/default/security-policies | python3 -m json.tool

# BGP route table on Edge
api "$BASE/api/v1/logical-routers/<lr-id>/routing/bgp/neighbors" | python3 -m json.tool
unset PW
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

## See also

- [NSX Operations](../../../virtualization/vmware/products/nsx/operations/procedures/)
- [NSX Troubleshooting](../../../virtualization/vmware/products/nsx/troubleshooting/common-issues/)
- [NSX Health Checks](../../../virtualization/vmware/products/nsx/operations/health-checks/)
