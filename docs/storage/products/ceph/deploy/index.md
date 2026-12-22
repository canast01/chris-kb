---
tags:
  - ceph
  - deployment
search:
  boost: 1.5
description: "Ceph deployment with cephadm: bootstrap on first node, add MONs and OSDs, create initial pools, configure network, and validate cluster health before..."
---
# Ceph — Deploy

<!-- diagram:ceph-deploy -->

<div class="kb-summary">
Ceph deployment with cephadm: bootstrap on first node, add MONs and OSDs, create initial pools, configure network, and validate cluster health before production use.

*Applies to: Ceph Reef / Squid*
</div>

```d2
direction: right

plan: "Plan" {shape: oval}
prerequisites: "Prerequisites" {shape: rectangle}
bootstrap: "Bootstrap" {shape: rectangle}
add_hosts: "Add Hosts" {shape: rectangle}
add_osds: "Add OSDs" {shape: rectangle}
enable_rbd_pool: "Enable RBD Pool" {shape: rectangle}
enable_cephfs: "Enable CephFS" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> prerequisites
prerequisites -> bootstrap
bootstrap -> add_hosts
add_hosts -> add_osds
add_osds -> enable_rbd_pool
enable_rbd_pool -> enable_cephfs
enable_cephfs -> validate
```

## Before you begin

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: Ceph Cluster Deployment with Grafana Monitoring](https://www.youtube.com/watch?v=EQMV1-ENhZQ){ .md-button }
<!-- /video-link -->

- **Access:** admin credentials for the target system and any upstream dependencies (DNS, NTP, vCenter, directory services)
- **Timing:** safe to run during a scheduled maintenance window; allow 1-2 hours for initial deployment
- **Dependencies:** network connectivity verified; DNS resolvable; NTP configured; any licence keys available
- **Logging:** record every IP address, hostname, and credential set assigned during this deployment

---

![Ceph — Deploy — Diagram](../../../../assets/storage-ceph-deploy-diagram.svg)

## Prerequisites

### Supported OS Platforms

| OS | Min Version | Python | Container Runtime |
|---|---|---|---|
| RHEL / Rocky / AlmaLinux | 9.x | 3.9+ | Podman 4+ (default) |
| Ubuntu | 22.04 LTS | 3.10+ | Docker or Podman |
| CentOS Stream | 9 | 3.9+ | Podman 4+ |
| Debian | 12 (Bookworm) | 3.11+ | Docker or Podman |

### Firewall Ports

| Port | Protocol | Service | Direction |
|---|---|---|---|
| 6789 | TCP | MON (client/peer) | All nodes ↔ all nodes |
| 3300 | TCP | MON (v2 protocol) | All nodes ↔ all nodes |
| 6800–7300 | TCP | OSD (replication, heartbeat) | OSD nodes ↔ OSD nodes |
| 8443 | TCP | Ceph Dashboard (HTTPS) | Admin → bootstrap node |
| 9283 | TCP | Prometheus exporter (MGR) | Prometheus → MGR nodes |
| 8080 | TCP | RGW (object gateway) | Clients → RGW nodes |

```bash
# RHEL/Rocky — open required ports
firewall-cmd --permanent --add-port=6789/tcp
firewall-cmd --permanent --add-port=3300/tcp
firewall-cmd --permanent --add-port=6800-7300/tcp
firewall-cmd --permanent --add-port=8443/tcp
firewall-cmd --permanent --add-port=9283/tcp
firewall-cmd --reload

# Verify NTP synchronisation before bootstrapping
chronyc tracking | grep "System time"
timedatectl | grep synchronized
# Maximum tolerated drift between nodes: 0.05 s
```

### SSH Key Distribution

```bash
# Generate keypair on bootstrap node (if not present)
ssh-keygen -t ed25519 -f ~/.ssh/ceph_deploy -N ""

# Copy to all nodes that will join the cluster
for host in ceph-node1 ceph-node2 ceph-node3; do
    ssh-copy-id -i ~/.ssh/ceph_deploy.pub root@${host}
done

# Verify passwordless access
for host in ceph-node1 ceph-node2 ceph-node3; do
    ssh -i ~/.ssh/ceph_deploy root@${host} hostname
done
```

## Bootstrap

```bash
# On the first host (becomes initial MON + MGR)
# Choose an active release, and check which Linux and Python versions it needs:
# https://docs.ceph.com/en/latest/cephadm/install/
CEPH_RELEASE=<release>
curl --fail --silent --show-error --remote-name --location \
  "https://download.ceph.com/rpm-${CEPH_RELEASE}/el9/noarch/cephadm"
chmod +x cephadm
./cephadm install   # installs cephadm into /usr/sbin/cephadm

# Bootstrap first MON + MGR
# --mon-ip        : IP on the public (client-facing) network
# --cluster-network: OSD replication CIDR (separate from public network)
cephadm bootstrap \
  --mon-ip 10.0.1.10 \
  --cluster-network 10.0.2.0/24 \
  --initial-dashboard-user admin

# Output includes:
#   Ceph Dashboard: https://10.0.1.10:8443
#   Grafana:        https://10.0.1.10:3000
#   Prometheus:     http://10.0.1.10:9095

# Shell completion and ceph.conf are written to /etc/ceph/
ls /etc/ceph/
# ceph.conf  ceph.client.admin.keyring  ceph.pub
```


```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/cephadm/install/
```

## Add Hosts

```bash
# Copy the cluster's SSH public key to each new node
ssh-copy-id -f -i /etc/ceph/ceph.pub root@ceph-node2
ssh-copy-id -f -i /etc/ceph/ceph.pub root@ceph-node3

# Add hosts — labels control which daemons are placed here
ceph orch host add ceph-node2 10.0.1.11 --labels mon,mgr,osd
ceph orch host add ceph-node3 10.0.1.12 --labels mon,mgr,osd

# Verify all hosts are visible and reachable
ceph orch host ls
# Expected columns: HOST  ADDR  LABELS  STATUS

# Add MONs — 3 minimum; 5 for clusters > 10 nodes
ceph orch apply mon 3
# Or pin to specific hosts:
ceph orch apply mon --placement "ceph-node1 ceph-node2 ceph-node3"

# Verify MON quorum — all 3 (or 5) must be in quorum
ceph mon stat
# Expected: 3 mons at ..., election epoch N, quorum 0,1,2 ...
```

## Add OSDs

```bash
# Option A - use EVERY available disk on every host. It can also use disks you add or
# erase LATER. This only shows a preview. Check every disk before running it without --dry-run.
ceph orch apply osd --all-available-devices --dry-run

# Option B — add specific devices per host
ceph orch daemon add osd ceph-node1:/dev/sdb
ceph orch daemon add osd ceph-node1:/dev/sdc
ceph orch daemon add osd ceph-node2:/dev/sdb
ceph orch daemon add osd ceph-node2:/dev/sdc
ceph orch daemon add osd ceph-node3:/dev/sdb

# List devices cephadm can see (available = not yet used)
ceph orch device ls

# Verify OSDs appear with correct weight (1 TB ≈ weight 1.0)
ceph osd tree
# Expected: all OSDs show "up  in" state

ceph osd stat
# Expected: X osds: X up (since epoch N), X in (since epoch N)

# Check OSD utilisation and weight
ceph osd df
```


```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/cephadm/install/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error EINVAL: osd.X: OSD does not have bluestore backend` | Find out what the disk is used for before changing anything. **Don't zap it to clear an error: that erases it.** |
    | `Error: device /dev/sdb is not available on ceph-node1` | Verify the device exists and is visible to cephadm by running `ceph orch device ls` and confirm the device is marked as `avail: True`. **Don't zap it unless you're sure nothing needs its data**. |

## Enable RBD Pool

```bash
# Create dedicated RBD block storage pool
# PG count: start with 128 for < 5 OSDs; scale up later with autoscale
ceph osd pool create rbd 128 128
ceph osd pool application enable rbd rbd
rbd pool init rbd

# Verify pool exists and is healthy
ceph osd lspools | grep rbd
ceph osd pool stats rbd
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error EEXIST: pool 'rbd' already exists` | **Don't delete it: that would delete all of its data.** Find out who uses it, then use it if that's right, or choose a new name. |

## Enable CephFS

```bash
# Create a CephFS volume (creates data + metadata pools automatically)
ceph fs volume create myfs

# Place MDS daemons (at least 2: 1 active, 1 standby)
ceph orch apply mds myfs --placement "3 ceph-node1 ceph-node2 ceph-node3"

# Verify filesystem and MDS daemons
ceph fs status
# Expected: active MDS count = 1, standby count ≥ 1

ceph mds stat
# Active: myfs:1 {0=myfs.ceph-node1=up:active} standby: 2

# Mount via kernel client (test)
mount -t ceph 10.0.1.10:6789:/ /mnt/cephfs \
  -o name=admin,secretfile=/etc/ceph/ceph.client.admin.keyring
```

## Enable RGW (Object Gateway)

```bash
# Deploy RGW daemons — two for HA
# realm and zone are logical groupings for multi-site; "default" works for single-site
ceph orch apply rgw default default \
  --placement "2 ceph-node1 ceph-node2" \
  --port 8080

# Verify RGW daemons are running
ceph orch ls | grep rgw
ceph orch ps | grep rgw
# Expected: rgw.default.default.ceph-node1  running

# RGW creates its pools automatically; verify
ceph osd lspools | grep default
# default.rgw.buckets.index  default.rgw.buckets.data  etc.

# The old S3 test was removed. It put sample secrets in commands and didn't use SSL.
# If it was used, ask the security and app teams to check the user "test".
```

## Post-Deploy Validation

| Check | Command | Expected Result |
|---|---|---|
| Cluster health | `ceph health` | `HEALTH_OK` |
| OSD count | `ceph osd stat` | All OSDs `up` and `in` |
| PG state | `ceph pg stat` | All PGs `active+clean` |
| MON quorum | `ceph mon stat` | All MONs in quorum |
| Capacity visible | `ceph df` | Total capacity matches disk inventory |
| Dashboard | `https://<mon-ip>:8443` | Login works, graphs populate |
| Prometheus | `http://<mon-ip>:9095` | Metrics endpoint responds |

```bash
# Full cluster health
ceph health detail
ceph status
# Must be HEALTH_OK with all OSDs up+in and MON quorum established

# Baseline I/O performance test with rados bench
# Write test — 30 s, 4 MB objects
rados bench -p rbd 30 write --no-cleanup
# Read test (sequential)
rados bench -p rbd 30 seq
# Cleanup bench objects
rados bench -p rbd 30 cleanup

# RBD block I/O test
rbd create --size 10G rbd/bench-test
rbd bench --io-type write --io-size 4K --io-threads 16 --io-total 1G rbd/bench-test
rbd bench --io-type read  --io-size 4K --io-threads 16 --io-total 1G rbd/bench-test
rbd rm rbd/bench-test

# Verify CRUSH is placing data across all hosts (no single-host concentration)
ceph osd perf
ceph pg dump pools   # check per-pool distribution
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `rbd: error: image still has watchers` | Wait 10–15 seconds after the rbd bench completes before attempting `rbd rm`. Check which client is using it, and don't force it. |

---

## See also

- [Ceph — How It Works](../architecture/how-it-works/)
- [Ceph — Health Checks](../operations/health-checks/)
- [Ceph — Common Issues](../troubleshooting/common-issues/)

## Verify

- **Cluster health:** all nodes show online in the management UI
- **Volume access:** mount a test LUN/NFS export from a host and confirm read/write
- **Replication:** confirm replication partner shows last-sync within RPO window
