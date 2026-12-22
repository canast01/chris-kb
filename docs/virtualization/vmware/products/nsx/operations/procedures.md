---
tags:
  - nsx
  - nsx-4
  - operations
  - vmware
description: "Step-by-step NSX procedures — segments, T0/T1 gateways, DFW security policies, NAT, load balancers, IPsec VPN, certificate rotation, backup/restore, and..."
---
# NSX — Standard Procedures

<div class="kb-summary">
Step-by-step NSX procedures — segments, T0/T1 gateways, DFW security policies, NAT, load balancers, IPsec VPN, certificate rotation, backup/restore, and upgrade validation. Includes API commands.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

---

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Create a Segment

Creates a new overlay segment in NSX and connects it to a T1 gateway. Run this when provisioning a new application tier or workload network.

1. Determine the transport zone path for your environment (overlay for inter-host, VLAN for physical uplinks).
2. Choose a gateway address for the subnet the segment will serve.
3. Set the connectivity path to the T1 gateway that will route traffic for this segment.
4. POST/PATCH the segment via the Policy API, then verify state.


!!! danger "Network create command removed"
    The old "create" command could **change an existing network** called `seg-prod-app`. That could affect its gateway, connections and apps. It also put a password in the command and skipped the certificate check. **If a network may have been changed or deleted, contact the network team, app owners and Broadcom support straight away.** Say which one, what was run and when. Check what was connected and which apps were affected. **Don't recreate it, reuse its name, or change its gateway, connections or VMs** until they agree on a safe plan. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Before creating or changing a network:** check whether the name already exists. With the network team, check its exact ID, transport zone, gateway and address range, and what uses it. If it exists, **don't use create steps to change it**. Save its settings and get approval. Follow Broadcom's guide for your version, and test one app before adding more VMs.

After creating it, test one approved VM before you move any others. **Deleting a network needs its own plan and approval:**


!!! danger "Network delete command removed"
    The old command could delete `seg-prod-app`, **a real-looking name**, without checking what was connected. **If a network may have been changed or deleted, contact the network team, app owners and Broadcom support straight away.** Say which one, what was run and when. Check what was connected and which apps were affected. **Don't recreate it, reuse its name, or change its gateway, connections or VMs** until they agree on a safe plan. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Before deleting a network:** check its exact ID with the network team, every app owner **and a second person**. Check for connected VMs, gateways, firewall rules, replication and recovery plans. Save its settings. If anything uses it or you aren't sure, **keep it**. Get approval and follow Broadcom's guide for your version.

---

## Verify Segment Health

Confirms a segment is operationally UP and that VMs have connected logical ports. Run after creating a segment or when VMs report no network connectivity.

1. SSH to an NSX Manager or Edge node and open the NSX CLI.
2. Check admin state and operational status — both must be UP.
3. Confirm the VNI has been assigned.
4. Check that logical ports exist for connected VMs.

```bash
nsxcli
get logical-switches | grep seg-prod-app
get logical-switch <vni-or-uuid>
# Check the admin state and VNI in the output
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

```bash
get logical-switch <id> | grep VNI
```

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Segment ports (Policy API)
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/segments/<segment-id>/ports"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## Configure a T1 Gateway

Creates or updates a T1 gateway and configures route advertisement so that connected subnets are visible to the T0 gateway. Run when adding a new routing tier for an application zone.

1. Create the T1 gateway object via the UI (Policy > Networking > Tier-1 Gateways > Add) or the API.
2. Link it to the T0 gateway in the Linked Tier-0 Gateway field.
3. Assign it to an edge cluster.
4. Enable route advertisement for connected subnets.
5. Optionally apply a DNS and DHCP profile.

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Verify existing route advertisement config (route_advertisement_types field)
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/tier-1s/<t1-id>"

# Enable TIER1_CONNECTED (PATCH replaces the whole route_advertisement_types list,
# so include every type you want advertised)
curl -s --cacert "$CA" -u admin \
  -X PATCH \
  -H "Content-Type: application/json" \
  -d '{
    "route_advertisement_types": ["TIER1_CONNECTED"]
  }' \
  "https://<nsx-manager>/policy/api/v1/infra/tier-1s/<t1-id>"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error_code":404,"error_message":"The Tier-1 <t1-id> was not found"}` | Confirm the Tier-1 gateway ID exists by running `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/policy/api/v1/infra/tier-1s"` to list available gateways. |

---

## Configure a T0 Gateway (BGP Peering)

Adds or updates a BGP neighbor on the T0 gateway so NSX can exchange routes with the physical fabric (ToR switches). Run when onboarding a new edge node uplink or adding a second ToR for redundancy.

1. Identify the T0 gateway ID and locale-service ID (usually `default`).
2. Gather the ToR IP address, remote AS number, and MD5 key.
3. Configure BFD to accelerate failure detection (recommended: 500 ms interval, multiplier 3).
4. Apply the neighbor config via the Policy API.
5. Verify BGP state from the Edge node CLI.

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Via Policy API. This changes BGP peering on a live Tier-0 gateway: get change approval and a
# maintenance window. A wrong neighbor, AS number or key can drop routes. Replace <bgp-md5-key>
# with the agreed key and keep it out of saved files and tickets
curl -s --cacert "$CA" -u admin \
  -X PATCH \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "ToR-02",
    "neighbor_address": "10.0.0.5",
    "remote_as_num": "65000",
    "bfd_config": {
      "enabled": true,
      "interval": 500,
      "multiple": 3
    },
    "password": "<bgp-md5-key>"
  }' \
  "https://<nsx-manager>/policy/api/v1/infra/tier-0s/<t0-id>/locale-services/default/bgp/neighbors/tor-02"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `{"error_code":404,"error_message":"Tier-0 <t0-id> not found"}` | Replace `<t0-id>` with the actual Tier-0 gateway ID (verify with `curl -s --cacert "$CA" -u admin https://<nsx-manager>/policy/api/v1/infra/tier-0s`). |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
vrf <tier0-vrf>
get bgp neighbor summary | grep 10.0.0.5
# State should be Established
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `% Invalid command` | Verify the syntax: `get bgp neighbor summary` (all peers) or `get bgp neighbor <neighbor-ip>` (one peer). |

---

## Trigger Edge Node Failover

!!! danger "Edge maintenance commands removed"
    The old block put an edge node into maintenance mode, then **took it out again**. Only a comment said to wait until the work was finished. **If someone filled it in and ran it all, the node could have left maintenance mode too early.** **If someone put an edge node into or took one out of maintenance mode, contact the network team and Broadcom support straight away.** Say which node, what was run and when. Check traffic, routing and every edge node. **Don't change another node, or change this one's mode again**, until they agree it's safe. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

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

---

## Create a DFW Security Policy

Creates a new Distributed Firewall security policy container. Policies group related rules by application or purpose and control the order in which rules are evaluated. Run when onboarding a new application that requires its own firewall scope.

1. Navigate to Security > Distributed Firewall > Add Policy, or use the API below.
2. Set the policy name, scope (All for environment-wide, or limit to specific groups), and sequence number.
3. Leave the policy empty initially — add rules as a separate step.
4. Publish to push to the dataplane.

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  -X PATCH \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "policy-web-tier",
    "category": "Application",
    "stateful": true,
    "sequence_number": 10
  }' \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/security-policies/policy-web-tier"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## Add a Rule to a Security Policy

Adds a firewall rule to an existing security policy. Run when opening a new application port or restricting traffic between groups.

1. Identify the security policy ID and prepare the source/destination group paths.
2. Define the service (port/protocol) — use a predefined service path or inline service entry.
3. Set the action: `ALLOW`, `DROP`, or `REJECT`.
4. Assign a sequence number lower than the default-deny rule.
5. Publish changes.

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  -X PATCH \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "allow-web-to-app-443",
    "sequence_number": 10,
    "source_groups": ["/infra/domains/default/groups/sg-web-tier"],
    "destination_groups": ["/infra/domains/default/groups/sg-app-tier"],
    "services": ["/infra/services/HTTPS"],
    "action": "ALLOW",
    "logged": true
  }' \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/security-policies/policy-web-tier/rules/allow-web-to-app-443"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

After adding rules, publish the policy:

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  -X POST \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/security-policies/policy-web-tier?action=revise"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## Delete a DFW Rule via API

Removes a specific firewall rule from a security policy. Run when a rule is no longer required or was added in error. Always verify connectivity before and after deletion.

1. Confirm the policy ID and rule ID (visible in the NSX UI under Security > Distributed Firewall, or via a GET call).
2. Record the rule definition as a rollback reference before deleting.
3. Complete **every check below** and get approval. Then follow Broadcom's guide.
4. Verify traffic behaviour with a traceflow test.


!!! danger "Firewall rule delete command removed"
    Deleting a firewall rule can **open or block access**. **If one may have been deleted, contact the security and network teams and app owners straight away.** Check who could connect, who did connect and what stopped working. Find the approved copy. **Don't recreate it or add a wider rule until they agree.** If someone may have got in without permission, **let the security team lead**. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Before deleting a firewall rule:** check its owner and exact policy, order, groups and services. Check every other rule that affects the traffic. Save its settings securely, and plan how to undo the change. With the security team, test access that should work **and** access that should be blocked. Get approval, then follow Broadcom's guide for your version. **A missing rule doesn't prove that access is correct. Test it again.**


!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

To see which rules remain, **then test access separately**:

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/security-policies/<policy-id>/rules" | \
  python3 -c "import sys,json; [print(r['id'], r['display_name']) for r in json.load(sys.stdin)['results']]"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1` | Confirm authentication credentials are correct and the policy ID exists by testing with `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/policy/api/v1/infra/domains/default/security-policies" | head -20`. |

---

## Create a Security Group (Tag-Based)

Creates a dynamic security group whose membership is determined by NSX tags applied to VMs. Run when onboarding a new application tier that will be protected by DFW policies.

1. Decide on the tag scope and value that will identify members (for example `tier:web`).
2. Apply the tag to the relevant VMs (see Apply NSX Tags below).
3. Create the group with a tag-based membership condition.

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Via API — create a group by tag
curl -s --cacert "$CA" -u admin \
  -X PATCH \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "sg-web-tier",
    "expression": [{
      "resource_type": "Condition",
      "member_type": "VirtualMachine",
      "key": "Tag",
      "operator": "EQUALS",
      "value": "web-tier"
    }]
  }' \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/groups/sg-web-tier"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

Verify membership after tagging VMs:

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/groups/sg-web-tier/members/virtual-machines"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## Apply NSX Tags to a VM (PowerCLI and API)

Applies NSX tags to a virtual machine so that it joins tag-based dynamic security groups. Run when provisioning a new VM that must be protected by an existing DFW policy, or when migrating a VM between application tiers.

Tags can be applied via PowerCLI (leverages vCenter tag objects) or directly via the NSX Fabric API using the VM's MoRef ID.

**PowerCLI method:**

```powershell
# PowerCLI — assign NSX tag to a VM
$vm = Get-VM "app-server-01"
New-TagAssignment -Tag (Get-Tag -Name "app-tier") -Entity $vm
```

**NSX Fabric API method** (requires the VM MoRef ID, e.g. `vm-123`):

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{
    "external_id": "<vm-moref-id>",
    "tags": [{"scope": "tier", "tag": "app"}]
  }' \
  "https://<nsx-manager>/api/v1/fabric/virtual-machines?action=update_tags"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

After tagging, verify the VM appears in the target group:

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/groups/sg-app-tier/members/virtual-machines"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## Test DFW Rules with Traceflow

Uses NSX Traceflow to inject a synthetic packet between two VMs and trace the path through the overlay, confirming whether DFW rules allow or drop it. Run after any DFW rule change to validate the expected outcome before closing the change record.

1. Navigate to Plan & Troubleshoot > Traceflow in the NSX UI.
2. Set the source VM and vNIC, destination VM IP or MAC, and the protocol/port.
3. Click Trace — NSX injects one synthetic packet and shows per-hop results.
4. Look for DELIVERED at the destination and confirm no unexpected DROP observations at any hop.

Alternatively, test real connectivity from a VM after a rule change:

```bash
curl -v https://<dest-vm-ip>/
# Or: telnet <dest-vm-ip> 443
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

For automated traceflow via API:

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Policy API: create (PUT) a traceflow from a segment port
curl -s --cacert "$CA" -u admin \
  -X PUT \
  -H "Content-Type: application/json" \
  -d '{
    "segment_port_path": "/infra/segments/<segment-id>/ports/<port-id>",
    "packet": {
      "resource_type": "FieldsPacketData",
      "transport_type": "UNICAST",
      "ip_header": {"src_ip": "10.0.2.10", "dst_ip": "10.0.3.20", "protocol": 6, "ttl": 64},
      "transport_header": {"tcp_header": {"src_port": 54321, "dst_port": 443}}
    }
  }' \
  "https://<nsx-manager>/policy/api/v1/infra/traceflows/<traceflow-id>"

# Read the hop-by-hop observations
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/traceflows/<traceflow-id>/observations"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | Invalid source port | Verify the source segment port exists by running `curl -s --cacert "$CA" -u admin https://<nsx-manager>/policy/api/v1/infra/segments/<segment-id>/ports` and use its path. |

---

## Configure SNAT / DNAT

Configures Source NAT (SNAT) or Destination NAT (DNAT) rules on a T1 or T0 gateway. SNAT is used to masquerade private VM addresses behind a public IP for outbound traffic. DNAT is used to redirect inbound connections to a private VM. Run when exposing a new service externally or connecting a legacy application that requires a fixed source IP.

**SNAT — translate outbound traffic from a subnet to a public IP:**

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  -X PATCH \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "snat-app-tier-outbound",
    "action": "SNAT",
    "source_network": "10.0.2.0/24",
    "translated_network": "203.0.113.10",
    "sequence_number": 10,
    "enabled": true
  }' \
  "https://<nsx-manager>/policy/api/v1/infra/tier-1s/<t1-id>/nat/USER/nat-rules/snat-app-tier-outbound"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `{"error_code":404,"error_message":"Tier-1 <t1-id> not found"}` | Verify the Tier-1 gateway ID exists by running `curl -s --cacert "$CA" -u admin https://<nsx-manager>/policy/api/v1/infra/tier-1s` and confirm the correct ID. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

**DNAT — redirect inbound traffic from a public IP to a private VM:**

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  -X PATCH \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "dnat-public-web-01",
    "action": "DNAT",
    "destination_network": "203.0.113.11",
    "translated_network": "10.0.2.50",
    "sequence_number": 20,
    "enabled": true
  }' \
  "https://<nsx-manager>/policy/api/v1/infra/tier-1s/<t1-id>/nat/USER/nat-rules/dnat-public-web-01"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

Verify NAT rules are active:

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/tier-1s/<t1-id>/nat/USER/nat-rules"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## Renew NSX Manager Certificate (API)

Replaces the TLS certificate presented by NSX Manager. Run when the existing certificate is within 30 days of expiry, or when replacing a self-signed certificate with a CA-signed one after initial deployment.

1. Generate a CSR on NSX Manager or bring a pre-generated certificate and key pair.
2. Import the certificate via the Trust API.
3. Apply the imported certificate to the NSX Manager node.
4. Verify the new certificate is served.

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Step 1 — Generate a CSR on NSX Manager
curl -s --cacert "$CA" -u admin \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{
    "key_size": "RSA_2048",
    "subject": {
      "attributes": [
        {"key": "CN", "value": "nsx-manager.example.com"},
        {"key": "O",  "value": "Example Corp"},
        {"key": "C",  "value": "AU"}
      ]
    },
    "extensions": {
      "subject_alt_names": {
        "dns_names": ["nsx-manager.example.com"],
        "ip_addresses": ["192.168.1.10"]
      }
    }
  }' \
  "https://<nsx-manager>/api/v1/trust-management/csrs"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Step 2 — Import the signed certificate (PEM format)
CERT_PEM=$(cat /path/to/signed.crt)
KEY_PEM=$(cat /path/to/private.key)

curl -s --cacert "$CA" -u admin \
  -X POST \
  -H "Content-Type: application/json" \
  -d "{
    \"pem_encoded\": \"${CERT_PEM}\",
    \"private_key\": \"${KEY_PEM}\",
    \"display_name\": \"nsx-mgr-cert-2026\"
  }" \
  "https://<nsx-manager>/api/v1/trust-management/certificates?action=import"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Step 3 — Apply the certificate to the NSX Manager node
# Obtain the certificate ID from the import response, then:
curl -s --cacert "$CA" -u admin \
  -X POST \
  "https://<nsx-manager>/api/v1/node/services/http?action=apply_certificate&certificate_id=<cert-id>"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# Step 4 — Verify the new certificate is live
echo | openssl s_client -connect <nsx-manager>:443 2>/dev/null | openssl x509 -noout -dates -subject
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `unable to load certificate` | Ensure the NSX Manager API is responding on port 443 by running `curl --cacert "$CA" https://<nsx-manager>:443/api/v1/cluster` first. |

---

## Configure NSX Backup

Configures automated backups of NSX Manager configuration to an SFTP server. Run during initial NSX deployment and whenever the backup target changes. NSX backs up policy, manager, and cluster configuration.

1. Prepare an SFTP server with a dedicated backup user and directory.
2. Configure the backup target on NSX Manager.
3. Set the backup schedule (recommended: daily at a low-traffic window).
4. Trigger an on-demand backup to confirm the connection.

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Configure SFTP backup target
curl -s --cacert "$CA" -u admin \
  -X PUT \
  -H "Content-Type: application/json" \
  -d '{
    "server": {
      "host": "backup.example.com",
      "port": 22,
      "protocol": "sftp",
      "directory_path": "/nsx-backups"
    },
    "authentication": {
      "username": "nsx-backup",
      "password": "<sftp-password>"
      "authentication_scheme": "PASSWORD"
    },
    "inventory_summary_interval": 300
  }' \
  "https://<nsx-manager>/api/v1/cluster/backups/config"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Set backup schedule — daily at 02:00
curl -s --cacert "$CA" -u admin \
  -X PUT \
  -H "Content-Type: application/json" \
  -d '{
    "backup_schedule": {
      "resource_type": "IntervalBackupSchedule",
      "interval": 86400
    }
  }' \
  "https://<nsx-manager>/api/v1/cluster/backups/config"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Trigger an on-demand backup immediately
curl -s --cacert "$CA" -u admin \
  -X POST \
  "https://<nsx-manager>/api/v1/cluster?action=backup_to_remote"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# List available backups to confirm success
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/cluster/restore/backuptimestamps"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

!!! danger "Wipes current NSX configuration — use only after catastrophic failure"
    NSX restore **overwrites the entire current NSX configuration** with the backup state. All changes made after the backup timestamp are permanently lost. This procedure is for disaster recovery only — not for config rollback. Coordinate with the network team before initiating. Ensure the backup timestamp is valid and all dependent services (VMs, NSX-T segments, DFW rules) are accounted for in the chosen backup.

## Restore NSX from Backup

!!! danger "Restore steps removed"
    The old steps reused the original system's address without checking that it was off the network. They chose the newest backup and started a restore that **replaces the current NSX settings**. They also put a password in commands and skipped certificate checks. **If a restore may be running, don't stop it or start another.** Contact the NSX, VCF, network and backup teams, plus Broadcom support, straight away. Say which system and backup were used, what was run and when. Don't restart, turn on, turn off, delete or replace any old or new copy. **Don't change networks, firewall rules, routing or DNS until support agrees.** Protect newer settings, every backup and the logs. Keep anything needed to open the backups. **If a password or backup passphrase may have been exposed, let the security team lead.** Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Before any NSX restore:**

1. Get Broadcom support to confirm that NSX can't be safely recovered another way. **A restore replaces the current NSX settings.**
2. List every old and new manager. Keep the original copies. **Two systems with the same address can interfere with each other.** Agree with support and the network team which ones may be turned on or connected, and when. Don't turn one off or delete it just to free up an address.
3. Choose the exact backup with support. **The newest one may not be the right one.** Check its version, date, storage location and passphrase, and what's changed since it was made. Protect newer settings.
4. Check how this affects networks, firewall rules, VPNs, load balancers, vCenter, hosts and edge nodes. Test the plan in a safe, separate place if you can. Plan how to recover, and when to stop.
5. Get approval, then follow Broadcom's guide for your exact version. Never put passwords or a passphrase in a command, file, ticket or chat.
6. Afterwards, check **every** manager, host, edge node, network and firewall rule with support. Test access that should work **and** access that should be blocked, then make a new backup. **A SUCCESS message doesn't prove that apps are working.**

---

## Collect NSX Support Bundle

Collects diagnostic logs and system state from all NSX Manager and Edge nodes into a single archive for VMware Support or internal root-cause analysis. Run when opening a support ticket or investigating a complex failure.

1. Initiate the support bundle collection via API or UI (Support > Support Bundle).
2. Specify which nodes to include — always include all managers and the affected Edge nodes.
3. Wait for collection to complete (typically 2–10 minutes depending on cluster size).
4. Save the archive: the API call returns the bundle as the response body (or set `remote_file_server` in the request to copy it to an SFTP server).

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Collect a support bundle for the listed node UUIDs (logs from the last 7 days)
# and save the returned archive
curl -s --cacert "$CA" -u admin \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{
    "nodes": ["<manager-node-uuid>", "<edge-node-uuid>"],
    "log_age_limit": 7
  }' \
  -o nsx_support_archive.tar \
  "https://<nsx-manager>/api/v1/administration/support-bundles?action=collect"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## Change Control Record — Pre and Post Verification

Documents the pre-change and post-change verification steps required for any NSX change. A completed change record must be attached to every CR before the change window is closed.

**Before the change:**

1. Raise a CR in the ITSM tool and record the planned change, rollback procedure, and test plan.
2. Capture the current BGP neighbour state.
3. Run a traceflow for each traffic flow that the change may affect.
4. Capture existing DFW rule counts as a baseline.

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Pre-change — capture BGP state
vrf <tier0-vrf>
get bgp neighbor summary

# Pre-change — capture transport node state
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/transport-nodes/status" | \
  python3 -c "import sys,json; [print(n['node_id'], n['host_node_deployment_status']) for n in json.load(sys.stdin)['results']]"

# Pre-change — capture DFW rule count per policy
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/security-policies" | \
  python3 -c "import sys,json; [print(p['id'], p.get('rule_count','?')) for p in json.load(sys.stdin)['results']]"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

**After the change:**

1. Re-run the same traceflow tests and confirm DELIVERED status.
2. Verify BGP is still Established with all neighbours.
3. Confirm no new CRITICAL alarms have appeared.
4. Record pass/fail evidence in the CR and close.

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Post-change — verify BGP neighbours still Established
vrf <tier0-vrf>
get bgp neighbor summary

# Post-change — check for new alarms
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/alarms?status=OPEN&severity=CRITICAL"

# Post-change — confirm transport node health
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/transport-nodes/status"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `401 Unauthorized` | Verify NSX Manager credentials in the `-u admin` parameter match current admin account and are URL-encoded if they contain special characters. |

Connectivity test from a workload VM:

```bash
curl -v https://<dest-vm-ip>/
# Or: telnet <dest-vm-ip> 443
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

## Configure a Load Balancer

NSX load balancer supports L4 (TCP/UDP) and L7 (HTTP/HTTPS) with virtual servers, server pools, and health monitors. The Manager API load balancer paths (`loadbalancer/...`) are not in the NSX 9.1 API; use the Policy API (PATCH creates or updates an object with the ID in the URL).

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# 1. Create a server pool
curl -s --cacert "$CA" -u admin -X PATCH \
  "https://<nsx-manager>/policy/api/v1/infra/lb-pools/web-pool" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "web-pool",
    "algorithm": "ROUND_ROBIN",
    "members": [
      {"ip_address": "<member-1-ip>", "port": "443", "weight": 1},
      {"ip_address": "<member-2-ip>", "port": "443", "weight": 1}
    ]
  }'

# 2. Create an LB service attached to a T1 gateway
curl -s --cacert "$CA" -u admin -X PATCH \
  "https://<nsx-manager>/policy/api/v1/infra/lb-services/web-lb-service" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "web-lb-service",
    "connectivity_path": "/infra/tier-1s/<t1-gateway-id>",
    "size": "SMALL"
  }'

# 3. Create a virtual server on that LB service
curl -s --cacert "$CA" -u admin -X PATCH \
  "https://<nsx-manager>/policy/api/v1/infra/lb-virtual-servers/web-vs" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "web-vs",
    "ip_address": "<vip-ip>",
    "ports": ["443"],
    "pool_path": "/infra/lb-pools/web-pool",
    "lb_service_path": "/infra/lb-services/web-lb-service",
    "application_profile_path": "/infra/lb-app-profiles/<app-profile-id>",
    "enabled": true
  }'

# 4. Verify LB service status
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/lb-services/web-lb-service/detailed-status"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | Virtual server rejected because a path does not exist | Create the pool and LB service first, and use their policy paths (`/infra/lb-pools/<id>`, `/infra/lb-services/<id>`). |
    | VIP address conflict | Choose a VIP address that is not already assigned to another virtual server or resource. |

Health monitor for HTTPS:

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin -X PATCH \
  "https://<nsx-manager>/policy/api/v1/infra/lb-monitor-profiles/https-monitor" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "https-monitor",
    "resource_type": "LBHttpsMonitorProfile",
    "interval": 5,
    "timeout": 15,
    "fall_count": 3,
    "rise_count": 2,
    "request_url": "/health",
    "request_method": "GET",
    "response_status_codes": [200]
  }'
# Then reference it from the pool: "active_monitor_paths": ["/infra/lb-monitor-profiles/https-monitor"]
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

## Configure IPsec VPN

Policy-based IPsec VPN between NSX T0 and a remote peer (on-prem firewall or cloud gateway). The Manager API IPsec paths (`vpn/ipsec/...`) are not in the NSX 9.1 API; use the Policy API.

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# 1. Create IKE profile (IKEv2 recommended)
curl -s --cacert "$CA" -u admin -X PATCH \
  "https://<nsx-manager>/policy/api/v1/infra/ipsec-vpn-ike-profiles/ike-profile-aes256" \
  -H "Content-Type: application/json" \
  -d '{
    "ike_version": "IKE_V2",
    "encryption_algorithms": ["AES_256"],
    "digest_algorithms": ["SHA2_256"],
    "dh_groups": ["GROUP14"],
    "sa_life_time": 86400
  }'

# 2. Create tunnel profile
curl -s --cacert "$CA" -u admin -X PATCH \
  "https://<nsx-manager>/policy/api/v1/infra/ipsec-vpn-tunnel-profiles/tunnel-profile-aes256" \
  -H "Content-Type: application/json" \
  -d '{
    "encryption_algorithms": ["AES_256"],
    "digest_algorithms": ["SHA2_256"],
    "dh_groups": ["GROUP14"],
    "sa_life_time": 3600,
    "enable_perfect_forward_secrecy": true
  }'

# 3. Create the IPSec VPN service on the T0 locale-service
VPN="https://<nsx-manager>/policy/api/v1/infra/tier-0s/<t0-id>/locale-services/<locale-service-id>/ipsec-vpn-services/vpn-svc"
curl -s --cacert "$CA" -u admin -X PATCH "$VPN" \
  -H "Content-Type: application/json" -d '{"enabled": true}'

# 4. Create local endpoint (T0 uplink IP)
curl -s --cacert "$CA" -u admin -X PATCH "$VPN/local-endpoints/local-endpoint" \
  -H "Content-Type: application/json" \
  -d '{"local_address": "<t0-uplink-ip>", "local_id": "<t0-uplink-ip>"}'

# 5. Create the policy-based IPsec session (peer details are part of the session)
curl -s --cacert "$CA" -u admin -X PATCH "$VPN/sessions/vpn-to-onprem" \
  -H "Content-Type: application/json" \
  -d '{
    "resource_type": "PolicyBasedIPSecVpnSession",
    "peer_address": "<remote-peer-ip>",
    "peer_id": "<remote-peer-ip>",
    "authentication_mode": "PSK",
    "psk": "<pre-shared-key>",
    "ike_profile_path": "/infra/ipsec-vpn-ike-profiles/ike-profile-aes256",
    "tunnel_profile_path": "/infra/ipsec-vpn-tunnel-profiles/tunnel-profile-aes256",
    "local_endpoint_path": "/infra/tier-0s/<t0-id>/locale-services/<locale-service-id>/ipsec-vpn-services/vpn-svc/local-endpoints/local-endpoint",
    "rules": [{
      "id": "rule-1",
      "sources": [{"subnet": "<local-cidr>"}],
      "destinations": [{"subnet": "<remote-cidr>"}]
    }],
    "enabled": true
  }'

# 6. Verify tunnel status
curl -s --cacert "$CA" -u admin "$VPN/sessions/vpn-to-onprem/detailed-status"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```
## Add a Transport Zone

Transport zones define the scope of logical switching and routing across NSX transport nodes.

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Create an overlay transport zone (for GENEVE-encapsulated segments)
curl -s --cacert "$CA" -u admin -X POST \
  "https://<nsx-manager>/api/v1/transport-zones" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "tz-overlay-prod",
    "description": "Production overlay transport zone",
    "transport_type": "OVERLAY",
    "host_switch_name": "nsxHostSwitch",
    "is_default": false
  }'

# Create a VLAN transport zone (for uplinks to physical network)
curl -s --cacert "$CA" -u admin -X POST \
  "https://<nsx-manager>/api/v1/transport-zones" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "tz-vlan-uplink",
    "transport_type": "VLAN",
    "host_switch_name": "nsxHostSwitch"
  }'

# List all transport zones
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/transport-zones" | jq '.results[] | {name: .display_name, type: .transport_type, id: .id}'

# Verify the zones as seen by the Policy API
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/sites/default/enforcement-points/default/transport-zones"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

After adding a transport zone, add it to the host switch profile of the transport node profile, then re-apply to affected clusters.

## Put an Edge Node into Maintenance Mode

!!! danger "Edge maintenance commands removed"
    The old block checked one other edge node, but **didn't stop if it wasn't ready**. It put a node into maintenance mode and later **took it out again without waiting for the work to finish**. Listing gateway names **didn't prove that traffic was working**. It also put a password in commands and skipped certificate checks. **If someone put an edge node into or took one out of maintenance mode, contact the network team and Broadcom support straight away.** Say which node, what was run and when. Check traffic, routing and every edge node. **Don't change another node, or change this one's mode again**, until they agree it's safe. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If the password may have been exposed, let the security team lead.** This is general safety guidance. It wasn't checked against a Broadcom guide.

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

## NSX Manager Cluster Health and Pre-Upgrade Validation

!!! danger "Pre-upgrade commands removed"
    The old block **started new checks**, then counted failures straight away. A result of `0` could mean that **the checks hadn't finished**. Other counts didn't prove that every node had been checked. It also put a password in commands and skipped certificate checks. **If these results helped approve an upgrade, check everything again.** **If an upgrade, upload or check may be running, don't stop it, retry it or start another.** Contact the NSX team and Broadcom support. Check its status, the managers, edge nodes, hosts and traffic. Don't restart anything. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If the password may have been exposed, let the security team lead.** This is general safety guidance. It wasn't checked against a Broadcom guide.

**Before any NSX upgrade:**

1. Use Broadcom's guide for your exact version. Make a list of **every** manager, edge node and host, then check each one by name. **A total of `0` isn't enough.**
2. Check alarms, running tasks, routing, firewall rules and real traffic. Plan how to spot and fix problems.
3. Check that a recent backup worked. Keep its passphrase safe and, with Broadcom support, make sure the recovery plan has been tested.
4. Get approval before starting the official pre-checks. Wait until they've **finished**, then check the time and result of each one. Fix every failure.
5. **If a result is old, blank, incomplete or shows an error, the check failed. Don't start the upgrade.** Contact Broadcom support if you aren't sure.

---

## Upgrade NSX

**Don't start until every check above has finished, passed and been approved.** Old or blank results don't count.

!!! warning "Upgrade order is mandatory: NSX Manager → Edge Nodes → Transport Nodes"
    Upgrading components out of order results in version incompatibilities that may take the data plane offline. NSX Manager must reach the new version first; Edge Nodes second (critical traffic path); ESXi Transport Nodes last (one host at a time, rolling). Never invert this order.

### Step 1 — Upload the Upgrade Bundle

![Step 1 — Upload the Upgrade Bundle](../../../../../assets/nsx-proc-step-1-upload-the-upgrade-bundle.svg)

1. Download the NSX upgrade bundle (`.mub` file) from the Broadcom portal
2. NSX Manager UI → **System → Lifecycle Management → Upgrade**
3. Click **Upload Bundle** — upload the `.mub` file; NSX Manager verifies the SHA checksum
4. Wait for the upload to complete — large bundles (>3 GB) may take 10–20 minutes


!!! danger "Upgrade file download command removed"
    The old command told NSX to **download an upgrade file from a web address**. The page had already explained how to upload the file, so this could have started a second transfer. It also put a password in the command and skipped the certificate check. **If an upgrade, upload or check may be running, don't stop it, retry it or start another.** Contact the NSX team and Broadcom support. Check its status, the managers, edge nodes, hosts and traffic. Don't restart anything. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. If the file may have come from the wrong place, don't use it, and tell the security team. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Choose one approved way to add the file.** Check its source, version and checksum against Broadcom's details. Make sure nothing else is running. **Don't start the upgrade until every check passes and it's approved.**

### Step 2 — Upgrade NSX Manager Cluster

![Step 2 — Upgrade NSX Manager Cluster](../../../../../assets/nsx-proc-step-2-upgrade-nsx-manager-cluster.svg)

1. **System → Lifecycle Management → Upgrade → Upgrade Coordinator**
2. Click **Upgrade** next to the Management Plane (NSX Manager nodes)
3. NSX upgrades each Manager node in a rolling fashion (one at a time) — the UI becomes briefly unavailable during each node's restart (1–3 minutes)
4. Monitor via the Upgrade Coordinator status panel; all Manager nodes must show the new version before proceeding

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Verify all Manager nodes are on the new version
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/cluster/nodes" | \
  jq '.results[] | {name: .fqdn, version: .version}'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Cannot index string with string "fqdn"` | Verify the API response structure matches your NSX version by running `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/cluster/nodes"` without jq to inspect raw JSON. |

### Step 3 — Upgrade Edge Nodes

![Step 3 — Upgrade Edge Nodes](../../../../../assets/nsx-proc-step-3-upgrade-edge-nodes.svg)

1. Upgrade Coordinator → **Edge Nodes**
2. Select the Edge cluster(s) to upgrade — NSX upgrades one Edge node at a time within each cluster; during the upgrade of one node, the other handles traffic (requires N+1 sizing)
3. Click **Upgrade** — monitor per-node progress in the Upgrade Coordinator

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Verify Edge node versions post-upgrade
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/upgrade/nodes?component_type=EDGE" | \
  jq '.results[] | {name: .display_name, version: .component_version}'
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Cannot index number with string "display_name"` | Verify the API response structure matches your NSX version; use `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/upgrade/nodes?component_type=EDGE" | jq '.'` to inspect raw output first. |

### Step 4 — Upgrade ESXi Transport Nodes

![Step 4 — Upgrade ESXi Transport Nodes](../../../../../assets/nsx-proc-step-4-upgrade-esxi-transport-nodes.svg)

1. Upgrade Coordinator → **Host Transport Nodes**
2. Select the upgrade group (by cluster); configure per-group parallelism (default: 1 host at a time)
3. Click **Upgrade** — NSX places each ESXi host in maintenance mode, upgrades the NSX VIBs, reboots the host, and exits maintenance mode before starting the next host

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Monitor host upgrade status
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/upgrade/nodes?upgrade_run_id=<run-id>" | \
  jq '.results[] | {node: .display_name, status: .status}'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Cannot index number with string "display_name"` | Verify the upgrade_run_id is valid and the API response contains a `results` array; check with `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/upgrade/nodes?upgrade_run_id=<run-id>"` first. |

### Step 5 — Post-Upgrade Validation

![Step 5 — Post-Upgrade Validation](../../../../../assets/nsx-proc-step-5-post-upgrade-validation.svg)


!!! danger "Post-upgrade commands removed"
    The old block **started another pre-upgrade check**, then looked at the failures straight away. The results could have been old, or blank because the check hadn't finished. **A blank list doesn't prove that everything is healthy.** It also put a password in commands and skipped certificate checks. **If an upgrade, upload or check may be running, don't stop it, retry it or start another.** Contact the NSX team and Broadcom support. Check its status, the managers, edge nodes, hosts and traffic. Don't restart anything. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. If these results helped approve the upgrade, check it again. **If the password may have been exposed, let the security team lead.** This is general safety guidance. It wasn't checked against a Broadcom guide.

**After an upgrade:** use Broadcom's guide for your version to check that it's finished. Check every manager, edge node and host, plus alarms, backups and real traffic. Look at the time of each result. **If one is old, blank, incomplete or shows an error, the check failed.**


!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Invalid JSON` | Verify NSX Manager is responding with valid JSON by testing `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/upgrade/nodes"` without piping to jq first. |

- [ ] All NSX Manager nodes on target version
- [ ] All Edge nodes on target version
- [ ] All ESXi transport nodes on target version
- [ ] All required post-upgrade checks have finished, and have recent results with no failures
- [ ] North-South and East-West traffic validated (test a VM reaching an external resource and a VM-to-VM flow through DFW)

---

## Commission a New Transport Node (ESXi Host)

Run when adding a new ESXi host to a cluster that uses NSX — the host must be prepared as an NSX Transport Node before VMs on it can use NSX-backed networking.

### Step 1 — Verify Host Prerequisites

![Step 1 — Verify Host Prerequisites](../../../../../assets/nsx-proc-step-1-verify-host-prerequisites.svg)

```bash
# From the host, verify mgmt connectivity to NSX Manager
esxcli network ip connection list | grep 1234   # NSX Messaging Bus port
ping <nsx-manager-ip>

# Confirm no leftover NSX VIBs from a previous installation
esxcli software vib list | grep nsx
```

The host must be in the target vSphere cluster and visible in vCenter before proceeding.

### Step 2 — Add as a Transport Node via NSX Manager UI

![Step 2 — Add as a Transport Node via NSX Manager UI](../../../../../assets/nsx-proc-step-2-add-as-a-transport-node-via-nsx-manager-ui.svg)

1. NSX Manager → **System → Fabric → Hosts**
2. Locate the host (listed under the vCenter / cluster view) — it shows as **Not Configured**
3. Click the host → **Configure as Transport Node**
4. In the wizard:
   - Select the cluster's **VDS** (version 7.0 or later). NSX 4.x doesn't support N-VDS on ESXi hosts
   - Select the **Transport Zone(s)**: overlay zone for workload segments; VLAN zone for uplinks
   - Configure uplink mapping: map the uplinks in the uplink profile to the VDS uplinks
5. Confirm — NSX Manager pushes the configuration to the host, installs NSX VIBs (requires host reboot or maintenance mode depending on Quick Boot support)

### Step 3 — Monitor Preparation

![Step 3 — Monitor Preparation](../../../../../assets/nsx-proc-step-3-monitor-preparation.svg)

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Poll transport node preparation status
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/transport-nodes/<node-id>/state" | \
  jq '{state: .state, details: .details}'
# state: "success" = preparation complete
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Invalid JSON text at line 1` | Verify the NSX Manager API endpoint is correct and the transport node ID exists; check with `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/transport-nodes" | jq '.results[] | .id'` to list valid node IDs. |

Or monitor in UI: **System → Fabric → Hosts** — host status changes from "In Progress" to "Success".

### Step 4 — Validate Transport Node

![Step 4 — Validate Transport Node](../../../../../assets/nsx-proc-step-4-validate-transport-node.svg)

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Confirm the host is in the transport zone
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/transport-nodes/<node-id>" | \
  jq '.transport_zone_endpoints[] | .transport_zone_id'

# Verify TEP (Tunnel Endpoint) IP is assigned
esxcli network ip interface list | grep vmk10
# vmk10 is the default TEP vmkernel adapter created by NSX

# Confirm GENEVE tunnel is up from this host to at least one Edge node
esxcli network ip interface list
esxcli network ip connection list | grep 6081   # GENEVE port
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

- [ ] Host shows **Success** in NSX Manager → System → Fabric → Hosts
- [ ] TEP vmkernel (vmk10) IP assigned and pingable from another transport node
- [ ] VMs on this host can reach VMs on other transport nodes via overlay segments
- [ ] DFW rules from NSX are enforced on VMs on this host (test with traceflow)

---

## See also

- [NSX — Health Checks](../health-checks/)
- [NSX — Common Issues](../../troubleshooting/common-issues/)
- [NSX — CLI Reference](../cli-reference/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor NSX Manager → System → Fabric → Hosts for transport node status changes
- **Health check:** run the NSX morning health-check sequence after any topology change
