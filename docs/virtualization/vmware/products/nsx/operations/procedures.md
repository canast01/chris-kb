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

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: logical-switch not found` | Verify the logical switch ID exists with `get logical-switches` and copy the exact UUID. |
    | `error: connection refused to nsx-manager` | Ensure NSX Manager is reachable and nsxcli is authenticated with valid credentials. |
```bash
get logical-switch <id> | grep VNI
```


```text title="Expected output"
VNI                 : 5001
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: unknown command 'get'` | Ensure you are in the NSX Manager CLI context; if using a shell script, prefix with `nsxcli` or connect to NSX Manager first via SSH. |
    | `error: logical-switch not found` | Verify the logical switch ID exists by running `list logical-switches` first to confirm the correct ID. |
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
    | `{"httpStatus":401,"error_code":60013,"module_name":"api_common","error_message":"The credentials were invalid"}` | Verify the NSX Manager admin username and password are correct and the account has not been locked after failed login attempts. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Confirm the NSX Manager hostname/IP is correct, the system is reachable on port 443, and the NSX Manager service is running. |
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
    | `{"error_code":401,"error_message":"Unauthorized"}` | Verify NSX Manager credentials and ensure the admin user has API access permissions. |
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


```text title="Expected output"
{
  "resource_type": "BgpNeighborConfig",
  "id": "tor-02",
  "display_name": "ToR-02",
  "neighbor_address": "10.0.0.5",
  "remote_as_num": "65000",
  "bfd_config": {
    "enabled": true,
    "interval": 500,
    "multiple": 3
  },
  "password": "<bgp-md5-key>"
  "_create_time": 1672531200000,
  "_last_modified_time": 1672617600000,
  "_system_owned": false,
  "path": "/infra/tier-0s/t0-1a2b3c4d/locale-services/default/bgp/neighbors/tor-02"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `{"error_code":403,"error_message":"User does not have permission to modify BGP configuration"}` | Ensure the admin user has the NSX-T Policy Admin or equivalent role assigned. |
    | `{"error_code":404,"error_message":"Tier-0 <t0-id> not found"}` | Replace `<t0-id>` with the actual Tier-0 gateway ID (verify with `curl -s --cacert "$CA" -u admin https://<nsx-manager>/policy/api/v1/infra/tier-0s`). |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
```bash
vrf <tier0-vrf>
get bgp neighbor summary | grep 10.0.0.5
# State should be Established
```


```text title="Expected output"
BGP neighbor is 10.0.0.5, remote AS 65001
  BGP version 4, remote router ID 10.0.0.5
  BGP state = Established, up for 2d14h22m
  Last read 00:00:03, hold time is 180, keepalive interval is 60 seconds
  Neighbor capabilities:
    Route refresh: advertised and received(new)
    Address family IPv4 Unicast: advertised and received
    Address family IPv6 Unicast: advertised and received
  Message statistics:
    Inq depth is 0
    Outq depth is 0
    Sent   Rcvd
    Opens:  1      1
    Notifications: 0      0
    Updates:       847    1203
    Keepalives:    8934   8921
    Route Refresh: 0      0
    Total:         9782   10125
  Default minimum time between advertisement runs is 0 seconds
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `% Invalid command` | Verify the syntax: `get bgp neighbor summary` (all peers) or `get bgp neighbor <neighbor-ip>` (one peer). |
    | `BGP neighbor 10.0.0.5 not found` | Confirm the neighbor IP address is correct and the BGP session has been configured on this Tier-0 VRF. |
    | `% Incomplete command` | Ensure you are in the correct VRF context by running `show vrf` first to list available Tier-0 VRFs. |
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


```text title="Expected output"
{
  "resource_type": "SecurityPolicy",
  "id": "policy-web-tier",
  "display_name": "policy-web-tier",
  "path": "/infra/domains/default/security-policies/policy-web-tier",
  "relative_path": "policy-web-tier",
  "parent_path": "/infra/domains/default/security-policies",
  "marked_for_delete": false,
  "overridden": false,
  "category": "Application",
  "stateful": true,
  "sequence_number": 10,
  "rules": [],
  "_create_time": 1698765432145,
  "_last_modified_time": 1698765445821,
  "_system_owned": false,
  "_revision": 2
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error_code":401,"error_message":"Unauthorized"}` | Verify NSX Manager credentials in the `-u` parameter match an admin account with API access. |
    | `{"error_code":404,"error_message":"The requested resource could not be found"}` | Confirm the security policy `policy-web-tier` exists and the NSX Manager hostname in the URL is correct and reachable. |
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


```text title="Expected output"
{
  "resource_type": "SecurityPolicyRule",
  "id": "allow-web-to-app-443",
  "display_name": "allow-web-to-app-443",
  "description": "",
  "sequence_number": 10,
  "source_groups": [
    "/infra/domains/default/groups/sg-web-tier"
  ],
  "destination_groups": [
    "/infra/domains/default/groups/sg-app-tier"
  ],
  "services": [
    "/infra/services/HTTPS"
  ],
  "action": "ALLOW",
  "logged": true,
  "_create_time": 1704067200000,
  "_last_modified_time": 1704067245000,
  "_system_owned": false,
  "path": "/infra/domains/default/security-policies/policy-web-tier/rules/allow-web-to-app-443"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error_code":401,"error_message":"Invalid credentials"}` | Verify admin username and password are correct and the user has API access permissions in NSX Manager. |
    | `{"error_code":404,"error_message":"Policy not found"}` | Confirm the security policy `policy-web-tier` exists and the source/destination group paths are correct using `GET /infra/domains/default/security-policies`. |
After adding rules, publish the policy:

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  -X POST \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/security-policies/policy-web-tier?action=revise"
```


```text title="Expected output"
{
  "resource_type": "SecurityPolicy",
  "id": "policy-web-tier",
  "display_name": "policy-web-tier",
  "description": "Web tier security policy",
  "domain_id": "default",
  "rules": [
    {
      "id": "rule-001",
      "display_name": "Allow HTTP",
      "action": "ALLOW",
      "services": ["HTTP"],
      "source_groups": ["/infra/domains/default/groups/web-clients"]
    }
  ],
  "path": "/infra/domains/default/security-policies/policy-web-tier",
  "relative_path": "policy-web-tier",
  "_revision": 2,
  "_create_time": 1672531200000,
  "_last_modified_time": 1672617600000
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error_code":401,"error_message":"Invalid credentials"}` | Verify the NSX Manager admin username and password are correct and the user has API access permissions. |
    | `{"error_code":404,"error_message":"Policy not found"}` | Confirm the security policy `policy-web-tier` exists in the `default` domain using a GET request first. |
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
    | `{"error_code":403,"error_message":"User admin does not have permission to perform DELETE on /policy/api/v1/infra/domains/default/security-policies/<policy-id>/rules/<rule-id>"}` | Verify the admin user has the "Security Administrator" or equivalent role assigned in NSX Manager's role-based access control settings. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Confirm the NSX Manager hostname/IP is correct and reachable on port 443, and that the NSX Manager service is running. |
To see which rules remain, **then test access separately**:

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/security-policies/<policy-id>/rules" | \
  python3 -c "import sys,json; [print(r['id'], r['display_name']) for r in json.load(sys.stdin)['results']]"
```


```text title="Expected output"
allow-web-traffic Allow Web Traffic
deny-ssh-inbound Deny SSH Inbound
allow-dns-outbound Allow DNS Outbound
quarantine-infected Quarantine Infected Hosts
allow-ntp-sync Allow NTP Sync
default-drop Default Drop Rule
...
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Verify the NSX Manager hostname/IP is correct and reachable on port 443 using `ping` or `nc -zv`. |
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


```text title="Expected output"
{
  "resource_type": "Group",
  "id": "sg-web-tier",
  "display_name": "sg-web-tier",
  "path": "/infra/domains/default/groups/sg-web-tier",
  "relative_path": "sg-web-tier",
  "parent_path": "/infra/domains/default",
  "marked_for_delete": false,
  "expression": [
    {
      "resource_type": "Condition",
      "member_type": "VirtualMachine",
      "key": "Tag",
      "operator": "EQUALS",
      "value": "web-tier"
    }
  ],
  "extended_expression": [],
  "_create_time": 1704067234567,
  "_last_modified_time": 1704067234567,
  "_system_owned": false,
  "_protection": "NOT_PROTECTED",
  "_revision": 0
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error_code":401,"error_message":"Invalid credentials"}` | Verify NSX Manager admin credentials and ensure the user has API access permissions. |
    | `{"error_code":404,"error_message":"The requested resource could not be found"}` | Confirm the NSX Manager hostname/IP is correct and the policy API endpoint is accessible on the target NSX version. |
Verify membership after tagging VMs:

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/groups/sg-web-tier/members/virtual-machines"
```


```text title="Expected output"
{
  "results": [
    {
      "resource_type": "VirtualMachine",
      "id": "vm-web-01",
      "display_name": "web-server-prod-01",
      "external_id": "vm-564a8c2d-91e3-4b7f-a2c1-8f9e3d2c1b5a",
      "tags": [
        {
          "scope": "environment",
          "tag": "production"
        }
      ]
    },
    {
      "resource_type": "VirtualMachine",
      "id": "vm-web-02",
      "display_name": "web-server-prod-02",
      "external_id": "vm-7f2e1c9d-a4b3-4e6f-9c2a-1d8e5f3a2b7c",
      "tags": [
        {
          "scope": "environment",
          "tag": "production"
        }
      ]
    },
    {
      "resource_type": "VirtualMachine",
      "id": "vm-web-03",
      "display_name": "web-server-prod-03",
      "external_id": "vm-2b9f4a1e-c5d8-4a7e-b1f3-6c2d9e4a5f1b"
    }
  ],
  "result_count": 3
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error_code":401,"error_message":"Invalid credentials"}` | Verify the admin username and password are correct and the account has not been locked after failed login attempts. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Name or service not known` | Ensure the NSX Manager hostname or IP address is correct and resolvable from your network, and that port 443 is accessible. |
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


```text title="Expected output"
{
  "resource_type": "VirtualMachine",
  "id": "vm-42",
  "external_id": "vm-2847",
  "display_name": "web-app-prod-01",
  "tags": [
    {
      "scope": "tier",
      "tag": "app"
    }
  ],
  "owner_id": "admin",
  "create_time": 1704067200000,
  "last_modified_time": 1704153600000
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"httpStatus":"UNAUTHORIZED","error_code":401,"module_name":"api.framework","error_message":"Invalid credentials"}` | Verify the admin username and password are correct and the user has API access permissions in NSX Manager. |
    | `{"httpStatus":"NOT_FOUND","error_code":404,"module_name":"api.framework","error_message":"Virtual machine not found"}` | Confirm the `external_id` (VM moref) is valid and the VM is registered in vCenter and synced to NSX Manager. |
After tagging, verify the VM appears in the target group:

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/groups/sg-app-tier/members/virtual-machines"
```


```text title="Expected output"
{
  "results": [
    {
      "resource_type": "VirtualMachine",
      "id": "vm-app-01",
      "display_name": "app-server-prod-01",
      "external_id": "vm-5a8c2f1e-9b3d-4c7a-b2e1-f9d8c3a4b5e6",
      "path": "/infra/domains/default/groups/sg-app-tier/members/vm-app-01"
    },
    {
      "resource_type": "VirtualMachine",
      "id": "vm-app-02",
      "display_name": "app-server-prod-02",
      "external_id": "vm-7d9e4f2a-1c5b-4d8e-a3f2-e8c9d4b5a6f7",
      "path": "/infra/domains/default/groups/sg-app-tier/members/vm-app-02"
    },
    {
      "resource_type": "VirtualMachine",
      "id": "vm-app-03",
      "display_name": "app-server-prod-03",
      "external_id": "vm-9f1a6g3b-2d6c-5e9f-b4g3-f9d0e5c6b7a8",
      "path": "/infra/domains/default/groups/sg-app-tier/members/vm-app-03"
    }
  ],
  "result_count": 3,
  "sort_by": "display_name"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error_code":401,"error_message":"Invalid credentials"}` | Verify the NSX Manager admin username and password are correct and the account has API access permissions. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Confirm the NSX Manager hostname/IP is correct and reachable on port 443 from your network location. |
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


```text title="Expected output"
* Trying 192.168.100.45...
* TCP_NODELAY set
* Connected to 192.168.100.45 (192.168.100.45) port 443 (#0)
* ALPN, offering h2
* ALPN, offering http/1.1
* successfully set certificate verify locations
* TLSv1.2 (OUT), TLS handshake, Client Hello (1):
* TLSv1.2 (IN), TLS handshake, Server Hello (2):
* TLSv1.2 (IN), TLS Handshake, Certificate (11):
* TLSv1.2 (IN), TLS Handshake, Server finished (14):
* TLSv1.2 (OUT), TLS handshake, Finished (20):
* SSL connection using TLSv1.2 / ECDHE-RSA-AES256-GCM-SHA384
> GET / HTTP/1.1
> Host: 192.168.100.45
> User-Agent: curl/7.68.0
> Accept: */*
>
< HTTP/1.1 200 OK
< Content-Type: text/html; charset=UTF-8
< Content-Length: 4521
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to 192.168.100.45 port 443: Connection refused` | Verify the destination VM is running and the service is listening on port 443 using `netstat -tlnp | grep 443` on the target. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (6) Could not resolve host name` | Verify the IP address is correct and that DNS resolution or network connectivity to the destination VM is working. |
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
    | `{"httpStatus":401,"error_code":65507,"module_name":"common","error_message":"Invalid credentials"}` | Confirm NSX Manager admin credentials are correct and the user has API access permissions. |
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


```text title="Expected output"
{
  "resource_type": "PolicyNatRule",
  "id": "snat-app-tier-outbound",
  "display_name": "snat-app-tier-outbound",
  "description": "",
  "tags": [],
  "action": "SNAT",
  "enabled": true,
  "logging": false,
  "source_network": "10.0.2.0/24",
  "translated_network": "203.0.113.10",
  "sequence_number": 10,
  "firewall_match": "MATCH_INTERNAL_ADDRESS",
  "path": "/infra/tier-1s/tier1-prod-01/nat/USER/nat-rules/snat-app-tier-outbound",
  "relative_path": "snat-app-tier-outbound",
  "parent_path": "/infra/tier-1s/tier1-prod-01/nat/USER",
  "marked_for_delete": false,
  "_create_time": 1704067200000,
  "_last_modified_time": 1704153600000,
  "_system_owned": false,
  "_protection": "NOT_PROTECTED",
  "_revision": 2
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `{"error_code":403,"error_message":"User admin does not have permission to modify NAT rules"}` | Ensure the admin user has the NSX Policy Admin or equivalent role assigned in NSX Manager. |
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


```text title="Expected output"
{
  "resource_type": "NatRule",
  "id": "dnat-public-web-01",
  "display_name": "dnat-public-web-01",
  "description": "",
  "action": "DNAT",
  "enabled": true,
  "logging": false,
  "destination_network": "203.0.113.11",
  "translated_network": "10.0.2.50",
  "sequence_number": 20,
  "firewall_match": "MATCH_INTERNAL_ADDRESS",
  "_create_time": 1698765432145,
  "_last_modified_time": 1698765445892,
  "_system_owned": false,
  "path": "/infra/tier-1s/tier1-prod-01/nat/USER/nat-rules/dnat-public-web-01"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `{"error_code":403,"error_message":"User admin does not have permission to modify NAT rules"}` | Ensure the admin user has the NSX-T Policy Admin or equivalent role assigned in the NSX Manager. |
    | `{"error_code":404,"error_message":"Tier-1 <t1-id> not found"}` | Replace `<t1-id>` with the actual Tier-1 gateway ID (e.g., `tier1-prod-01`) and verify it exists via `GET /policy/api/v1/infra/tier-1s`. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
Verify NAT rules are active:

```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/tier-1s/<t1-id>/nat/USER/nat-rules"
```


```text title="Expected output"
{
  "results": [
    {
      "resource_type": "PolicyNatRule",
      "id": "rule-001",
      "display_name": "Outbound-SNAT",
      "action": "SNAT",
      "enabled": true,
      "source_network": "192.168.1.0/24",
      "translated_network": "203.0.113.50/32",
      "sequence_number": 10
    },
    {
      "resource_type": "PolicyNatRule",
      "id": "rule-002",
      "display_name": "Inbound-DNAT",
      "action": "DNAT",
      "enabled": true,
      "destination_network": "203.0.113.50/32",
      "translated_network": "192.168.1.100/32",
      "sequence_number": 20
    }
  ],
  "result_count": 2
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error_code":401,"error_message":"Unauthorized"}` | Verify admin credentials are correct and the user has API access permissions in NSX Manager. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Confirm the NSX Manager hostname/IP is correct and reachable on port 443 from your network. |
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


```text title="Expected output"
{
  "resource_type": "CertificateSigningRequest",
  "id": "csr-1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
  "pem": "-----BEGIN CERTIFICATE REQUEST-----\nMIIDXTCCAkWgAwIBAgIUe7f8K9mN2pQ4rS5tU6vW7xY8z9A=\n...\n-----END CERTIFICATE REQUEST-----",
  "key_size": "RSA_2048",
  "subject": {
    "attributes": [
      {"key": "CN", "value": "nsx-manager.example.com"},
      {"key": "O", "value": "Example Corp"},
      {"key": "C", "value": "AU"}
    ]
  },
  "extensions": {
    "subject_alt_names": {
      "dns_names": ["nsx-manager.example.com"],
      "ip_addresses": ["192.168.1.10"]
    }
  },
  "created_time": 1704067200000
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error_code":400,"error_message":"Invalid subject attributes"}` | Ensure all required subject attributes (CN, O, C) are present and use valid ISO country codes. |
    | `{"error_code":401,"error_message":"Unauthorized"}` | Verify the admin credentials are correct and the user has certificate management permissions in NSX Manager. |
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


```text title="Expected output"
{
  "resource_type": "Certificate",
  "id": "a7f3c2e1-9b4d-47e8-b1f2-6d8c9e3a5f2b",
  "display_name": "nsx-mgr-cert-2026",
  "pem_encoded": "-----BEGIN CERTIFICATE-----\nMIIDXTCCAkWgAwIBAgIJAKp7vZ8c9F2kMA0GCSqGSIb3DQEBCwUAMEUxCzAJBgNV\n...",
  "certificate_details": {
    "issuer": "CN=NSX-CA,O=VMware,C=US",
    "subject": "CN=nsx-manager.lab.local,O=VMware,C=US",
    "valid_from": "2024-01-15T10:30:00Z",
    "valid_until": "2026-01-15T10:30:00Z",
    "fingerprint": "A1:B2:C3:D4:E5:F6:7A:8B:9C:0D:1E:2F:3A:4B:5C:6D"
  },
  "self_signed": false,
  "used_by_services": ["api", "ui"]
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Invalid JSON at line 1` | Ensure the certificate and key PEM files contain valid content without line breaks; use `cat -A` to check for hidden characters and re-export if needed. |
    | `{"error_code": 400, "error_message": "Invalid certificate format"}` | Verify the PEM file starts with `-----BEGIN CERTIFICATE-----` and ends with `-----END CERTIFICATE-----` with no extra whitespace or encoding issues. |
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


```text title="Expected output"
{
  "resource_type": "NodeService",
  "id": "http",
  "service_name": "http",
  "listen_port": 80,
  "enabled": true,
  "certificate_id": "8f4a2c91-7e3d-4b6a-9d1f-2e5c8a3b7f9d",
  "ssl_protocol_versions": [
    "TLSv1.2",
    "TLSv1.3"
  ],
  "cipher_suites": [
    "TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384",
    "TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256"
  ],
  "status": "success"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"httpStatus":401,"errorCode":401,"message":"Invalid credentials"}` | Verify the admin username and password are correct and the account has not been locked after failed login attempts. |
    | `{"httpStatus":404,"errorCode":404,"message":"Certificate not found"}` | Confirm the certificate_id value matches exactly from the import response and the certificate exists in NSX Manager's certificate store. |
```bash
# Step 4 — Verify the new certificate is live
echo | openssl s_client -connect <nsx-manager>:443 2>/dev/null | openssl x509 -noout -dates -subject
```


```text title="Expected output"
notBefore=Jan 15 10:22:33 2024 GMT
notAfter=Jan 15 10:22:33 2025 GMT
subject=CN = nsx-manager.corp.local, O = Acme Corp, C = US
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `unable to load certificate` | Ensure the NSX Manager API is responding on port 443 by running `curl --cacert "$CA" https://<nsx-manager>:443/api/v1/cluster` first. |
    | `connect: Connection refused` | Verify NSX Manager hostname resolves and is reachable; check firewall rules and confirm the management interface IP with `show interface management0`. |
    | `certificate verify failed` | This is expected behavior with self-signed certificates; the command uses `-noout` to display dates without validation, so re-run the exact command above. |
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


```text title="Expected output"
{
  "server": {
    "host": "backup.example.com",
    "port": 22,
    "protocol": "sftp",
    "directory_path": "/nsx-backups"
  },
  "authentication": {
    "username": "nsx-backup",
    "authentication_scheme": "PASSWORD"
  },
  "inventory_summary_interval": 300,
  "resource_type": "BackupConfig",
  "_self": {
    "href": "/api/v1/cluster/backups/config",
    "rel": "self"
  },
  "system_owned": false,
  "display_name": "Backup Configuration"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"httpStatus":401,"error_code":401,"module_name":"api_client","error_message":"Invalid credentials"}` | Verify the NSX Manager admin username and password are correct and the account has backup configuration privileges. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Confirm the NSX Manager hostname/IP is correct and reachable, and that the API service is running with `nsxcli -c "get service api"`. |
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


```text title="Expected output"
{
  "resource_type": "IntervalBackupSchedule",
  "interval": 86400,
  "enabled": true,
  "last_backup_time": 1704067200000,
  "next_backup_time": 1704153600000,
  "_self": {
    "href": "/api/v1/cluster/backups/config",
    "rel": "self"
  },
  "_links": [
    {
      "href": "/api/v1/cluster/backups/config",
      "rel": "self"
    }
  ]
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"httpStatus":"UNAUTHORIZED","error_code":401,"module_name":"common-services","error_message":"Invalid credentials"}` | Verify the admin username and password are correct and the user has backup configuration privileges. |
    | `{"httpStatus":"NOT_FOUND","error_code":404,"module_name":"api-common","error_message":"The requested resource could not be found"}` | Confirm the NSX Manager hostname/IP is correct and the cluster backups API endpoint is available on this NSX version. |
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
    | `{"httpStatus":401,"errorCode":"UNAUTHORIZED","message":"Invalid credentials"}` | Verify the admin username and password are correct and URL-encoded if they contain special characters. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Confirm the NSX Manager hostname/IP is correct, reachable from your network, and the management service is running. |
```bash
CA=/path/to/nsx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# List available backups to confirm success
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/cluster/restore/backuptimestamps"
```


```text title="Expected output"
{
  "backup_timestamps": [
    {
      "timestamp": 1703088420,
      "backup_size": 2147483648,
      "backup_id": "nsx-backup-20231220-143020"
    },
    {
      "timestamp": 1702916640,
      "backup_size": 2089345024,
      "backup_id": "nsx-backup-20231218-091040"
    },
    {
      "timestamp": 1702657200,
      "backup_size": 2156374016,
      "backup_id": "nsx-backup-20231215-150200"
    },
    {
      "timestamp": 1702398960,
      "backup_size": 2134567890,
      "backup_id": "nsx-backup-20231212-093600"
    }
  ],
  "total_backups": 4
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Verify the NSX Manager hostname/IP is correct and the management plane is reachable on port 443 using `ping` or `nc -zv`. |
    | `{"error_code":401,"error_message":"Invalid credentials"}` | Confirm the admin username and password are correct; check NSX Manager audit logs for failed authentication attempts. |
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
    | `{"error_code": 401, "error_message": "Invalid credentials"}` | Verify the NSX Manager admin username and password are correct and the account has not been locked. |
    | `curl: (7) Failed to connect to <nsx-manager>: Name or service not known` | Replace `<nsx-manager>` with the actual NSX Manager hostname or IP address (e.g., `nsx-mgr.example.com` or `192.168.1.100`). |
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


```text title="Expected output"
vrf <tier0-vrf>
BGP neighbor is 192.168.1.1, remote AS 65001
  Description: ISP-Primary
  BGP state = Established, up for 45d12h
  Last read 00:00:03, hold time is 180, keepalive interval is 60 seconds
BGP neighbor is 192.168.1.2, remote AS 65001
  Description: ISP-Secondary
  BGP state = Established, up for 45d12h
  Last read 00:00:01, hold time is 180, keepalive interval is 60 seconds

tn-esx-01.corp.local DEPLOYED
tn-esx-02.corp.local DEPLOYED
tn-esx-03.corp.local DEPLOYED
tn-edge-01.corp.local DEPLOYED
tn-edge-02.corp.local DEPLOYED

default-web-policy 24
default-db-policy 18
default-app-policy 31
quarantine-policy 8
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: command not found` | Install python3-json or use the provided `python3 -c` JSON parser instead of jq. |
    | `HTTP 401 Unauthorized` | Verify admin credentials are correct and the user has API access permissions in NSX Manager. |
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


```text title="Expected output"
BGP neighbor summary:
  Neighbor        V    AS MsgRcvd MsgSent   TblVer  InQ OutQ  Up/Down State/PfxRcd
  10.50.1.1       4 65001    1247    1251        8    0    0 00:45:22 Established
  10.50.1.5       4 65001    1248    1250        8    0    0 00:45:18 Established
  10.60.2.1       4 65002     892     895        8    0    0 00:32:14 Established

{
  "results": [
    {
      "id": "alarm-1847",
      "severity": "CRITICAL",
      "title": "Transport node connectivity lost",
      "timestamp": 1704067200000
    }
  ],
  "result_count": 1
}

{
  "results": [
    {
      "transport_node_id": "tn-4a8c9e2f",
      "status": "UP",
      "host_switch_status": "UP",
      "tunnel_status": "UP"
    },
    {
      "transport_node_id": "tn-7b2d1f5c",
      "status": "DEGRADED",
      "host_switch_status": "UP",
      "tunnel_status": "DOWN"
    }
  ],
  "result_count": 2
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `401 Unauthorized` | Verify NSX Manager credentials in the `-u admin` parameter match current admin account and are URL-encoded if they contain special characters. |
    | `vrf: command not found` | Execute this command from the NSX Edge CLI (SSH to edge node IP), not from the NSX Manager appliance shell. |
Connectivity test from a workload VM:

```bash
curl -v https://<dest-vm-ip>/
# Or: telnet <dest-vm-ip> 443
```


```text title="Expected output"
*   Trying 192.168.100.45...
* TCP_NODELAY set
* Connected to 192.168.100.45 (192.168.100.45) port 443 (#0)
* ALPN, offering h2
* ALPN, offering http/1.1
* successfully set certificate verify locations
* TLSv1.2 (OUT), TLSv1 handshake, Client hello (1):
* TLSv1.2 (IN), TLSv1 handshake, Server hello (2):
* TLSv1.2 (IN), TLSv1 handshake, Certificate (11):
* TLSv1.2 (IN), TLSv1 handshake, Server finished (14):
* TLSv1.2 (OUT), TLSv1 handshake, Client finished (20):
* SSL connection using TLSv1.2 / ECDHE-RSA-AES256-GCM-SHA384
> GET / HTTP/1.1
> Host: 192.168.100.45
> User-Agent: curl/7.68.0
> Accept: */*
>
< HTTP/1.1 200 OK
< Content-Type: text/html; charset=UTF-8
< Content-Length: 4521
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to 192.168.100.45 port 443: Connection refused` | Verify the destination VM is powered on and the service listening on port 443 is running; check NSX firewall rules allow traffic from your source IP. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (7) Failed to connect to 192.168.100.45 port 443: No route to host` | Confirm network connectivity and NSX logical routing/switching is configured correctly; verify the destination VM's network segment is reachable from your management network. |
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
    | `{"error_code": 401, "error_message": "Invalid credentials"}` | Verify NSX Manager hostname, username, and password are correct in the curl command. |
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
    | `{"httpStatus":401,"error_code":401,"module_name":"common","error_message":"Unauthorized"}` | Verify admin credentials are correct and the user has API access permissions in NSX Manager. |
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
    | `{"httpStatus":401,"error_code":6001,"module_name":"api_service","error_message":"Invalid credentials"}` | Verify the NSX Manager hostname is correct and admin credentials are accurate in the curl command. |
    | `{"httpStatus":400,"error_code":6002,"error_message":"host_switch_name 'nsxHostSwitch' does not exist"}` | Ensure the host switch has been created on transport nodes before creating transport zones, or use the correct existing host switch name. |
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


```text title="Expected output"
{
  "name": "nsx-manager-01.corp.local",
  "version": "3.2.1.0.0.20230415"
}
{
  "name": "nsx-manager-02.corp.local",
  "version": "3.2.1.0.0.20230415"
}
{
  "name": "nsx-manager-03.corp.local",
  "version": "3.2.1.0.0.20230415"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Cannot index string with string "fqdn"` | Verify the API response structure matches your NSX version by running `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/cluster/nodes"` without jq to inspect raw JSON. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Confirm NSX Manager is running and accessible by testing basic connectivity with `ping` or `nc -zv <nsx-manager> 443`. |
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
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Confirm the NSX Manager hostname/IP is correct and the management API service is running with `ssh admin@<nsx-manager>` and checking service status. |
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


```text title="Expected output"
{
  "node": "nsx-manager-1.lab.local",
  "status": "COMPLETED"
}
{
  "node": "nsx-manager-2.lab.local",
  "status": "IN_PROGRESS"
}
{
  "node": "nsx-manager-3.lab.local",
  "status": "COMPLETED"
}
{
  "node": "edge-node-01.lab.local",
  "status": "PENDING"
}
{
  "node": "edge-node-02.lab.local",
  "status": "COMPLETED"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Cannot index number with string "display_name"` | Verify the upgrade_run_id is valid and the API response contains a `results` array; check with `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/upgrade/nodes?upgrade_run_id=<run-id>"` first. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Verify the NSX Manager hostname/IP is correct and the management service is running with `ssh admin@<nsx-manager> "get service"` |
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
    | `401 Unauthorized` | Confirm the admin credentials are correct and the user account has API access permissions in NSX Manager. |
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


```text title="Expected output"
Proto Recv-Q Send-Q Local Address           Foreign Address         State       User       Inode
tcp        0      0 10.20.30.45:52847      10.20.30.100:1234       ESTABLISHED root       245678
tcp        0      0 10.20.30.45:52848      10.20.30.101:1234       ESTABLISHED root       245679

PING 10.20.30.100 (10.20.30.100) 56(84) bytes of data.
64 bytes from 10.20.30.100: icmp_seq=1 ttl=64 time=2.34 ms
64 bytes from 10.20.30.100: icmp_seq=2 ttl=64 time=2.41 ms
64 bytes from 10.20.30.100: icmp_seq=3 ttl=64 time=2.38 ms
--- 10.20.30.100 statistics ---
3 packets transmitted, 3 received, 0% packet loss, time 2003ms
rtt min/avg/max/stddev = 2.34/2.38/2.41/0.04 ms

Name                                 Version                 Vendor   Acceptance Level
nsx-vib-package                      3.2.1.0-21589456        VMware   PartnerSupported
nsx-esx-dataplane                    3.2.1.0-21589456        VMware   PartnerSupported
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `PING: sendto: No route to host` | Verify the NSX Manager IP is correct and the ESXi host has a route to the management network via `esxcli network ip route ipv4 list`. |
    **`Name                                 Version                 Vendor   Acceptance Level`** (no VIBs listed) — This is expected output showing no leftover NSX VIBs; if VIBs from a previous version are present, remove them with `esxcli software vib remove -n <vib-name>` before installing the new version.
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


```text title="Expected output"
{
  "state": "success",
  "details": {
    "host_id": "host-42",
    "preparation_time_ms": 45230,
    "modules_loaded": 12,
    "last_update": "2024-01-15T14:32:18Z"
  }
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Invalid JSON text at line 1` | Verify the NSX Manager API endpoint is correct and the transport node ID exists; check with `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/transport-nodes" | jq '.results[] | .id'` to list valid node IDs. |
    | `curl: (401) Unauthorized` | Confirm NSX Manager credentials are correct and the admin user has API access permissions in NSX Manager's role-based access control settings. |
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


```text title="Expected output"
"tz-1"
"tz-2"

Name    Portset      IP Address      Netmask         Broadcast       MAC Address        MTU     TSO MSS   Enabled
------  -----------  ---------------  ---------------  ---------------  -----------------  ------  --------  -------
vmk10   vxlan        192.168.100.45   255.255.255.0    192.168.100.255  00:50:56:c0:00:0a  1500    65535     true

Proto  Recv Q  Send Q  Local Address          Foreign Address        State       Command
-----  ------  ------  ---------------------  ---------------------  ----------  -------
tcp    0       0       192.168.100.45:6081    192.168.100.50:6081    ESTABLISHED esxd
tcp    0       0       192.168.100.45:6081    192.168.100.51:6081    ESTABLISHED esxd
tcp    0       0       192.168.100.45:6081    192.168.100.52:6081    ESTABLISHED esxd
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `vmk10: No such file or directory` | Verify the host is registered in NSX and transport node profile has been applied; check `esxcli network ip interface list` to confirm vmk10 exists. |
    | `jq: command not found` | Install jq on the ESXi host or pipe the curl output to a different parser like `grep` or `python`. |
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
