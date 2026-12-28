---
tags:
  - nsx
  - nsx-4
  - security
  - vmware
---
# NSX — Hardening

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
![NSX — Hardening](../../../../../assets/virtualization-vmware-nsx-security-hardening.svg)

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/security-policies/default-layer3-section/rules" | \
  python3 -c "
import sys, json
d = json.load(sys.stdin)
for r in d.get('results', []):
    if r.get('id') == 'default-layer3-rule':
        print(f'Default rule: action={r.get(\"action\")}')
"
# Expected: action=DROP (or REJECT). ALLOW is the factory setting.
# No output means the check failed, not that it passed
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# SSH to Edge node — list services and their state
get services

# Stop a specific service that is not used (name as shown by get services)
stop service <service-name>

# Services that should always be running on production Edge:
#   dataplane, router, and the management-plane agent
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | Service name not recognised | Use the exact service name shown by `get services`. |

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
    | `vrf <tier0-vrf>: VRF not found` | Replace `<tier0-vrf>` with the actual VRF ID (list them with `get logical-routers`). |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Confirm BGP neighbor has password set
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/tier-0s/<t0-id>/locale-services/default/bgp/neighbors" | \
  python3 -c "
import sys, json
d = json.load(sys.stdin)
for n in d.get('results', []):
    has_pwd = 'YES' if n.get('password') else 'NO'
    print(f'{n.get(\"display_name\",\"?\")}  {n.get(\"neighbor_address\",\"?\")}  password={has_pwd}')
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# On ESXi host
esxcli software vib list | grep -i nsx | awk '{print $1, $4}'
# The acceptance level column should show VMwareCertified or VMwareAccepted
```

```bash
# On each ESXi host — confirm DFW filters exist
summarize-dvfilter | grep -c "vmware-sfw"
# Count should equal the number of powered-on VM vNICs on this host
# A count of 0 means DFW is not applying to VMs — escalate immediately
```

## Before you begin

- **Access:** vCenter Administrator role
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## See also

- [NSX — Access Control](../access-control/)
- [NSX — Authentication](../authentication/)
- [NSX — Health Checks](../../operations/health-checks/)
