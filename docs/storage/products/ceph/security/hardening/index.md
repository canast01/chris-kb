---
tags:
  - ceph
  - security
description: "Ceph security hardening: network isolation, msgr2 encryption, cephx least-privilege, OSD encryption, RGW HTTPS, dashboard TLS, audit logging, and..."
---
# Ceph — Hardening

<div class="kb-summary">
Ceph security hardening: network isolation, msgr2 encryption, cephx least-privilege, OSD encryption, RGW HTTPS, dashboard TLS, audit logging, and CIS-aligned controls.

*Applies to: Ceph Reef / Squid*
</div>

!!! warning "Diagram removed: don't use old copies"
    The diagram that was here had lost some of its labels or arrows, so it could be misleading. **Don't use saved or printed copies of it to plan or make changes.** Check the vendor's guide for your exact version instead.

```d2
direction: down

network_isolation: "Network Isolation" {shape: rectangle}
firewall_rules: "Firewall Rules" {shape: rectangle}
disable_insecure_msgr1: "Plan msgr2 changes" {shape: rectangle}
dashboard_security: "Dashboard Security" {shape: rectangle}
disable_unnecessary_mgr_modules: "Disable Unnecessary MGR Modules" {shape: rectangle}
audit_logging: "Audit Logging" {shape: rectangle}

network_isolation -> firewall_rules: hardens
firewall_rules -> disable_insecure_msgr1: hardens
disable_insecure_msgr1 -> dashboard_security: hardens
dashboard_security -> disable_unnecessary_mgr_modules: hardens
disable_unnecessary_mgr_modules -> audit_logging: hardens
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Network Isolation

```bash
# Verify cluster network is configured (OSD replication stays on dedicated network)
ceph config get osd cluster_network
ceph config get osd public_network

# Set if not configured
ceph config set global cluster_network 10.0.1.0/24
ceph config set global public_network 10.0.0.0/24

# Verify separation took effect on a running OSD
ceph daemon osd.0 config show | grep -E "cluster_network|public_network"
```

## Firewall Rules

| Port | Protocol | From | To | Purpose |
|---|---|---|---|---|
| 6789 | TCP | Client hosts | MON nodes | MON msgr1 (legacy) |
| 3300 | TCP | All Ceph nodes + clients | MON nodes | MON msgr2 |
| 6800–7300 | TCP | Ceph nodes only | OSD nodes | OSD replication + client I/O |
| 8080 | TCP | Admin hosts | MGR node | Dashboard HTTP (disable; use 8443) |
| 8443 | TCP | Admin hosts | MGR node | Dashboard HTTPS |
| 9283 | TCP | Prometheus host | MGR node | Prometheus metrics exporter |
| 7480 | TCP | Client hosts | RGW nodes | RGW HTTP default (prefer 443) |
| 443 | TCP | Client hosts | RGW nodes | RGW HTTPS |

```bash
# firewalld example for OSD nodes (cluster network must be internal-only)
firewall-cmd --permanent --zone=internal --add-source=10.0.1.0/24  # cluster network CIDR
firewall-cmd --permanent --zone=internal --add-port=6800-7300/tcp

# Public network (client access to MON and OSD)
firewall-cmd --permanent --zone=public --add-source=10.0.0.0/24
firewall-cmd --permanent --zone=public --add-port=3300/tcp          # MON msgr2
firewall-cmd --permanent --zone=public --add-port=6800-7300/tcp     # OSD client I/O
firewall-cmd --reload
# Block all other inbound on cluster network from outside Ceph nodes
```

## Plan msgr2 changes


!!! danger "Commands that turned off msgr1 first removed"
    The old block **turned off the older connection method (msgr1) before changing the secure connection settings**. Older apps and services could lose access straight away. If anyone used it, check cluster health, **every app and service**, and all the connection settings. **Don't keep switching the settings, or restart monitors or storage services.** Keep the logs, and contact your Ceph support provider. Before any change, find everything that connects to the cluster, and check each one using the guide for its version. Test one change at a time, and agree how to undo it. **Don't turn off msgr1 until you've confirmed that nothing uses it.** Follow the [safe steps](../authentication/#change-encryption-and-connection-settings-safely). This is general safety guidance. Use the guide for your exact Ceph version.

```bash
# Show some connection settings (these don't prove that every connection is secure)
ceph config get mon ms_cluster_mode
ceph config get osd ms_service_mode
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

## Dashboard Security

```bash
# Change default admin password
ceph dashboard ac-user-set-password admin --password-policy-check-enabled NewSecurePassword123!

# Enable HTTPS with a signed certificate
ceph dashboard set-ssl-certificate -i /etc/ceph/dashboard.crt
ceph dashboard set-ssl-certificate-key -i /etc/ceph/dashboard.key
ceph config set mgr mgr/dashboard/ssl true

# Create self-signed cert for internal use (testing only)
ceph dashboard create-self-signed-cert

# Verify HTTPS is active
ceph mgr services | grep dashboard   # URL should show https://

# Create read-only monitoring user (never use admin account for monitoring)
ceph dashboard ac-user-create monitoring --roles=read-only

# List available roles
# administrator, read-only, block-manager, rgw-manager, cluster-manager, pool-manager, cephfs-manager

# Disable dashboard entirely if not needed
ceph mgr module disable dashboard
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: User [monitoring] already exists` | Something may be using this account, so keep it. Find out what uses it, then reuse it if it's the right one, or choose a new name. |

## Disable Unnecessary MGR Modules

```bash
# List enabled modules
ceph mgr module ls | grep enabled

# Disable modules not in use
ceph mgr module disable telemetry      # anonymous usage data sent to Ceph project
ceph mgr module disable insights       # workload analytics
ceph mgr module disable rbd_support    # RBD monitoring hooks (if not using)

# Review pg_autoscaler (disable for manual PG control in production)
ceph mgr module disable pg_autoscaler

# List currently exposed services
ceph mgr services
```

## Audit Logging

```bash
# Enable auth debug logging for incident investigation
# WARNING: verbose — disable after investigation; not for permanent production use
ceph config set global auth_debug true

# Log slow ops (threshold in seconds — log ops slower than this)
ceph config set osd osd_op_log_threshold 5

# Enable cluster-level audit log (records all config changes and auth events)
ceph config set global log_to_file true
ceph config set global log_file /var/log/ceph/ceph.log

# Verify audit log is capturing events
tail -f /var/log/ceph/ceph.log | grep -E "auth|audit"

# Reset debug logging after investigation
ceph config rm global auth_debug
```

## Least Privilege: Key Hygiene


!!! danger "Commands that returned keys and gave false results removed"
    The old block created accounts, which returned their **keys**. Its check could say **"absent" when it failed**, so an admin key could still be there. If anyone used it, ask the security team whether a key was shown or saved. If one may have been exposed, **let them lead straight away**. Check each server again. If a check fails, record **UNKNOWN**. **Don't delete a key file until the Ceph and security teams confirm it isn't needed.** See [Ceph keys and permissions](../authentication/). This is general safety guidance. Use the guide for your exact Ceph version.

## CIS Hardening Controls

| Control | Implementation | Command |
|---|---|---|
| Network separation | Dedicated cluster network, firewall OSD ports | `ceph config set global cluster_network 10.0.1.0/24` |
| In-transit encryption | Plan and test msgr2 secure mode. **Don't turn off msgr1 until you've confirmed that nothing uses it** | [Safe steps](../authentication/#change-encryption-and-connection-settings-safely) |
| Authentication | CephX enabled (default). Each app has its own account, with only the access it needs | Approved review. [Some commands show keys](../authentication/#commands-that-show-keys) |
| At-rest encryption | OSD dm-crypt enabled at creation | `ceph orch apply osd ... --data-encrypt` |
| Dashboard access | HTTPS only, non-admin roles for monitoring | `ceph config set mgr mgr/dashboard/ssl true` |
| Audit logging | Ceph audit log + OS audit (auditd) | `ceph config set global log_to_file true` |
| SSH hardening | Disable password auth; cephadm SSH key only | `/etc/ssh/sshd_config: PasswordAuthentication no` |
| NTP enforced | Clock skew > 50 ms causes MON warnings | `systemctl enable --now chronyd` |
| Prometheus auth | mTLS or basic auth on scrape endpoint | `ceph dashboard set-prometheus-credentials` |
| Unused modules | Disable telemetry, insights, rbd_support | `ceph mgr module disable telemetry` |

## Prometheus Exporter Hardening

The MGR Prometheus exporter (port 9283) exposes detailed cluster metrics. Restrict access and enable authentication to prevent information disclosure.

```bash
# Restrict Prometheus scrape to specific IP (use firewall zone or Prometheus credentials)
firewall-cmd --permanent --zone=internal --add-source=<prometheus-host-ip>
firewall-cmd --permanent --zone=internal --add-port=9283/tcp
firewall-cmd --reload

# Enable basic auth for Prometheus endpoint
ceph dashboard set-prometheus-credentials <username> <password>

# Verify exporter is only listening on expected interface
ss -tlnp | grep 9283
```

## Admin Socket Permissions

Each Ceph daemon creates a Unix domain socket for runtime queries. Restrict these to prevent local privilege escalation.

```bash
# Admin sockets are located at /var/run/ceph/
ls -la /var/run/ceph/

# Verify sockets are owned by ceph user only (no world-readable sockets)
find /var/run/ceph -name "*.asok" -exec ls -la {} \;
# Expected: srwxr-x--- (owner: ceph, group: ceph or cephadm)

# Set socket permissions explicitly if incorrect
ceph config set global admin_socket_mode 0660
```

## Hardening Verification Commands

Run these after applying hardening controls to confirm the state matches intent.

```bash
# Verify msgr2 secure mode
ceph config get mon ms_cluster_mode    # expect: secure
ceph config get osd ms_service_mode    # expect: secure

# Verify network config
ceph config get osd public_network
ceph config get osd cluster_network

# Verify dashboard TLS
ceph mgr services | grep dashboard     # URL must be https://

# Verify OSD encryption in spec
ceph orch ls --service-type osd -f yaml | grep -i encrypt

# Verify NTP on all nodes
for host in $(ceph orch host ls -f json | python3 -c \
  "import sys,json; [print(h['hostname']) for h in json.load(sys.stdin)]"); do
  echo -n "$host: "; ssh "$host" chronyc tracking | grep "System time"
done
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: entity name 'client.admin' does not have caps` | **Stop. Don't create a new admin key or guess at permissions.** Keep the logs, and contact your Ceph support provider. |

## See also

- [Ceph — Access Control](../access-control/)
- [Ceph — Authentication](../authentication/)
- [Ceph — Health Checks](../../operations/health-checks/)
