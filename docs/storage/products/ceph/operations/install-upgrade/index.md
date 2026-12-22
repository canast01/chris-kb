---
tags:
  - ceph
  - operations
description: "Ceph cluster upgrades with cephadm: version compatibility, upgrade sequence (MON → MGR → OSD → MDS → RGW), monitoring upgrade progress, and rollback..."
---
# Ceph — Lifecycle & Upgrades

<div class="kb-summary">
Ceph cluster upgrades with cephadm: version compatibility, upgrade sequence (MON → MGR → OSD → MDS → RGW), monitoring upgrade progress, and rollback considerations.

*Applies to: Ceph Reef / Squid*
</div>

```d2
direction: right

plan: "Plan" {shape: oval}
version_compatibility: "Version Compatibility" {shape: rectangle}
preupgrade_checklist: "Pre-Upgrade Checklist" {shape: rectangle}
upgrade_with_cephadm: "Upgrade with cephadm" {shape: rectangle}
rolling_upgrade_behaviour: "Rolling Upgrade Behaviour" {shape: rectangle}
majorversion_upgrade_requirements: "Major-Version Upgrade Requirements" {shape: rectangle}
postupgrade_validation: "Post-Upgrade Validation" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> version_compatibility
version_compatibility -> preupgrade_checklist
preupgrade_checklist -> upgrade_with_cephadm
upgrade_with_cephadm -> rolling_upgrade_behaviour
rolling_upgrade_behaviour -> majorversion_upgrade_requirements
majorversion_upgrade_requirements -> postupgrade_validation
postupgrade_validation -> validate
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Version Compatibility

!!! danger "Security: upgrade to 20.2.4 or 19.2.6, or a later update in the same release"
    **Every earlier version of Ceph is affected**, and Ceph says to upgrade immediately:

    - [CVE-2025-30156](https://docs.ceph.com/en/latest/security/CVE-2025-30156/): an attacker with a basic login and network access can become an admin.
    - [CVE-2026-50152](https://docs.ceph.com/en/latest/security/CVE-2026-50152/): anyone with `mon allow r` can read **disk encryption
      passphrases and cephadm's SSH key**, which can give them root access to your hosts.
      Ceph strongly recommends **replacing cephadm's SSH key**.
    - [CVE-2026-54330](https://docs.ceph.com/en/latest/security/CVE-2026-54330/): a presigned upload link can be misused to read or change
      objects. The fix blocks some badly signed requests, so **test your S3 apps first**.

    **Read each notice's upgrade steps first.** New health warnings about login keys are
    normal. cephadm replaces the cluster's own keys, but **you must replace client keys**.
    Red Hat and other vendors use different version numbers, so check their notices.

These dates come from [Ceph Releases](https://docs.ceph.com/en/latest/releases/) (checked 2026-11-29). Check again before you upgrade:

| Release | Latest version | Status | Estimated end of life |
|---|---|---|---|
| Umbrella | 21.2.0 (2026-10-28) | Active | 2028-06-01 |
| Tentacle | 20.2.5 | Active | 2027-06-01 |
| Squid | 19.2.7 | Active, **ending soon** | **2026-12-02** |
| Reef, Quincy, Pacific and older | - | **No longer supported** | Ended |

**Rules:**

- Follow the release notes for the version you're upgrading **to**, because they list the versions you can upgrade from. For example, you can upgrade to [Reef](https://docs.ceph.com/en/latest/releases/reef/) from Pacific or Quincy, to [Squid](https://docs.ceph.com/en/latest/releases/squid/) from Quincy or Reef, and to [Tentacle](https://docs.ceph.com/en/latest/releases/tentacle/) from Reef or Squid.
- **You can't go back to an earlier major release.**
- Check that your Linux kernel and other clients work with the new version before you upgrade.

## Pre-Upgrade Checklist

| Check | Command | Required State |
|---|---|---|
| Cluster health | `ceph health` | `HEALTH_OK` |
| OSD in/out ratio | `ceph osd stat` | All OSDs `up` and `in` |
| PG states | `ceph pg stat` | All PGs `active+clean` |
| Recovery | `ceph -s \| grep recover` | 0 bytes recovering |
| Scrub activity | `ceph pg dump \| grep -c scrubbing` | 0 (pause if active) |
| Client compatibility | check kernel/client versions | Above minimum for target release |

```bash
# 1. Verify cluster is healthy — do not upgrade a degraded cluster
ceph health
# Must be HEALTH_OK

# 2. Verify all OSDs are up and in
ceph osd stat
# Expected: X osds: X up, X in

# 3. Check for active recovery (must be zero)
ceph -s | grep recovering
# Should show 0 bytes/objects recovering

# 4. Pause scrubs to reduce I/O contention during upgrade
ceph osd set noscrub
ceph osd set nodeep-scrub

# 5. Back up cluster configuration and auth keys
# These files contain secrets: use ceph-config-export.sh on the Backup and Restore page.

# 6. Check current version and what require-osd-release is set to
ceph version
ceph osd dump | grep require_osd_release
# Don't change this just to make them match. cephadm updates it after a major upgrade,
# and it can't be lowered again.

# 7. Check manager module health
ceph mgr module ls | grep -E "enabled_modules|disabled_modules"
```


```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/cephadm/upgrade/
```

## Upgrade with cephadm

### Step 1 — Update cephadm itself

Check both versions: `cephadm version` shows the tool on this host, and `ceph versions` shows what the cluster is running. Update the tool from the same source you used to install it. See [Installing cephadm](https://docs.ceph.com/en/latest/cephadm/install/).

Don't turn off the `cephadm` manager module to update the tool. Ceph needs it to run the upgrade.

### Step 2 — Start the rolling upgrade

```bash
# Specify the exact version or a container image tag
# quay.io/ceph/ceph:vX.Y.Z is the canonical source
ceph orch upgrade start --ceph-version <version>   # read its release notes first
# Or specify image directly:
# ceph orch upgrade start --image quay.io/ceph/ceph:v<version>

# Upgrade daemon order (automatic, orchestrated by cephadm):
#   1. MGR daemons — active MGR fails over; standby becomes active
#   2. MON daemons — one at a time; quorum maintained throughout
#   3. OSD daemons — one at a time; cephadm sets noout automatically
#   4. MDS daemons — active MDS fails over to standby before upgrade
#   5. RGW daemons — rolling restart, gateway remains available
```


```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/cephadm/upgrade/
```

### Step 3 — Monitor upgrade progress

```bash
# Watch upgrade status — refreshes every 10 s
watch -n 10 ceph orch upgrade status
# Output shows:
#   target_image, progress (%), current daemon type being upgraded

# Secondary view — watch cluster health during upgrade
watch -n 5 "ceph -s | head -20"

# Inspect which daemons are still on the old version
ceph versions
# Example mid-upgrade output:
# {
#   "mon": {"ceph version 18.2.2": 3},
#   "mgr": {"ceph version 18.2.4": 2},
#   "osd": {"ceph version 18.2.2": 9, "ceph version 18.2.4": 3},
#   ...
# }

# Typical duration: 30–120 min depending on OSD count and rebalancing speed
```

### Step 4 — Pause and resume if needed

```bash
# Pause upgrade (e.g., unexpected HEALTH_WARN during OSD upgrades)
ceph orch upgrade pause

# Check cluster health while paused
ceph health detail
ceph -s

# Resume when cluster is stable
ceph orch upgrade resume

# Stop upgrade entirely (reverts plan but does not downgrade already-upgraded daemons)
ceph orch upgrade stop
```

## Rolling Upgrade Behaviour

- cephadm pulls the new container image on each host before restarting the daemon.
- OSDs: cephadm waits for in-flight I/O to drain before killing the OSD process; the `noout` flag is set cluster-wide automatically and unset after all OSDs are upgraded.
- MONs: Ceph requires a quorum of MONs at all times; cephadm never restarts more than one MON simultaneously.
- If a daemon fails to come back after upgrade, cephadm halts and waits; the operator must investigate before the upgrade continues.

## Major-Version Upgrade Requirements

1. Check that `ceph versions` shows the new version for **every** daemon, and that the upgrade has finished.
2. Check `ceph health detail`, and follow the release notes to fix any warnings about login keys.
3. cephadm updates `require_osd_release` for you. **It can't be lowered again**, so you don't need to change it yourself. See [Upgrading Ceph](https://docs.ceph.com/en/latest/cephadm/upgrade/).
4. Don't change the oldest client version allowed (`require-min-compat-client`) unless you need to. Check **every** client first, because older ones could lose access.
5. If you turned off scrubbing or the PG autoscaler for the upgrade, turn them back on.

## Post-Upgrade Validation

| Check | Command | Expected Result |
|---|---|---|
| All daemons on new version | `ceph versions` | Single version entry per daemon type |
| Cluster health | `ceph health` | `HEALTH_OK` |
| PG states | `ceph pg stat` | All PGs `active+clean` |
| OSD feature flags | `ceph osd features` | New release features present |
| Dashboard | `ceph mgr services` | Dashboard URL resolves, shows new version |

```bash
# Verify all daemons report the new version
ceph versions
# All entries must show target version only
# Example: {"mon": {"ceph version 18.2.4": 3}, "osd": {"ceph version 18.2.4": 12}, ...}

# Run full health check
ceph health detail
# Expected: HEALTH_OK

# Confirm PG states recovered
ceph pg stat
# All PGs should be active+clean

# Test I/O — write and read benchmark
rbd create --size 5G rbd/upgrade-test
rbd bench --io-type write --io-size 4K --io-threads 16 --io-total 512M rbd/upgrade-test
rbd bench --io-type read  --io-size 4K --io-threads 16 --io-total 512M rbd/upgrade-test
rbd rm rbd/upgrade-test

# Verify OSD feature flags reflect new release
ceph osd features
# New features should be listed for the target codename

# Check dashboard is accessible and shows correct cluster version
ceph mgr services | grep dashboard
```

## Rollback Considerations

Ceph does **not** support automatic rollback. Key points:

- Daemons that have already been upgraded to the new image cannot be automatically reverted without manual intervention.
- If the upgrade is paused or stopped mid-way, the cluster will run a mixed-version state, which is stable for short periods but should be resolved promptly.
- Don't move one daemon back to an older version. **Ceph doesn't support going back to an earlier major release.** Pause the upgrade and get help.

See [Upgrading Ceph](https://docs.ceph.com/en/latest/cephadm/upgrade/) for how to pause, resume or stop an upgrade. Stopping doesn't undo the changes already made.

- Major version rollback (e.g., Reef → Quincy) is not supported. After `require_osd_release` is raised, OSDs from the earlier release can no longer start.

---

## See also

- [Ceph — Health Checks](../health-checks/)
- [Ceph — Common Issues](../../troubleshooting/common-issues/)
- [Ceph — Procedures](../procedures/)

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record
