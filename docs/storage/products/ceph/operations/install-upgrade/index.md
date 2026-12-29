---
tags:
  - ceph
  - operations
description: "Which Ceph releases still get updates, and how to upgrade a cluster with cephadm: check, start, follow, pause and verify."
---
# Ceph — Lifecycle & Upgrades

<div class="kb-summary">
Which release do you need, and how do you upgrade without stopping your users?

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
direction: down

a: "Read the release notes.\nCheck the processor\nand the clients"
b: "HEALTH_OK and\n2 managers?" {shape: diamond}
c: "Repair that first"
d: "Start the upgrade"
e: "Is it still\ngoing well?" {shape: diamond}
f: "Pause. Read\nceph health detail"
g: "All parts on the\nnew version: check"

a -> b
b -> c: no
c -> b
b -> d: yes
d -> e
e -> f: no
f -> e: "repaired, resume"
e -> g: finished
```

## Which release?

From [Ceph's list](https://docs.ceph.com/en/latest/releases/), checked on 2026-12-28:

| Release | Newest version | Gets updates until (estimate) |
|---|---|---|
| Umbrella | 21.2.2 (2026-12-21) | 2028-06-01 |
| Tentacle | 20.2.6 (2026-12-21) | 2027-06-01 |
| Squid | 19.2.9 (2026-12-28) | **Ended. This was the last version** |
| Reef and older | - | Ended |

!!! danger "Update now: older versions have serious security holes"
    Use at least **21.2.2** or **20.2.6**. On Squid, use 19.2.9 and plan the move to a newer release: [it gets no more security fixes](https://docs.ceph.com/en/latest/releases/squid/).

    - [CVE-2025-30156](https://docs.ceph.com/en/latest/security/CVE-2025-30156/): someone with a simple account can become an admin
    - [CVE-2026-50152](https://docs.ceph.com/en/latest/security/CVE-2026-50152/): any Ceph account can read the **disk encryption keys and the SSH key of cephadm**. Ceph strongly recommends replacing that SSH key
    - [CVE-2026-54330](https://docs.ceph.com/en/latest/security/CVE-2026-54330/) and [CVE-2026-39944](https://docs.ceph.com/en/latest/security/CVE-2026-39944/): S3 users can get more access than they should
    - **New in December:** with Swift TempURLs, a user could [read files of another user](https://docs.ceph.com/en/latest/releases/tentacle/)

    The first group was fixed in 19.2.6, 20.2.4 and 21.2.0. **Read the steps in each notice first.** You must replace the keys of your clients yourself. Red Hat and others use their own version numbers.

## Before you begin

- **You can't go back to an earlier release.** Practice on a test cluster first
- Read the release notes of the version that you go **to**. They say from which releases you can come. Tentacle needs [Reef or Squid first](https://docs.ceph.com/en/latest/releases/tentacle/)
- **Umbrella needs a processor with `x86-64-v3`.** Check every server:

```bash
/lib64/ld-linux-x86-64.so.2 --help | grep x86-64-v3      # must say "supported"
```

- Check that your clients (VMware, Kubernetes, Linux kernels, S3 apps) work with the new version
- Plan a quiet time. CephFS can stop for a moment during its part of the upgrade
- [Save the settings and keys](../backup-restore/index.md), and test that you can restore your data

## 1. Check the cluster

These only read:

```bash
ceph health detail
ceph versions
ceph osd stat
ceph orch host ls                       # no server offline or in maintenance
ceph orch ps --daemon-type mgr          # you need at least 2
ceph orch upgrade status                # nothing running already
```

Go on only if the status is `HEALTH_OK`. A server that is offline or in maintenance [blocks the upgrade](https://docs.ceph.com/en/latest/cephadm/upgrade/).

You don't need to turn off the PG autoscaler: cephadm pauses it during the upgrade.

## 2. Start

```bash
ceph orch upgrade start --ceph-version <version>
```

Always give an exact version, for example `20.2.6`. cephadm works in this order: managers, monitors, OSDs, MDS, RGW, then the rest. It restarts a part only when Ceph says that the data stays available.

## 3. Follow it

```bash
ceph orch upgrade status
ceph -s
ceph versions
```

A warning during the upgrade is normal. Different versions next to each other are normal too, **but not for days**.

| Problem | Do this |
|---|---|
| You don't trust it | `ceph orch upgrade pause`, then read `ceph health detail` |
| It can go on | `ceph orch upgrade resume` |
| `UPGRADE_OFFLINE_HOST` | Bring the server back, then `resume`. It doesn't go on by itself |
| `UPGRADE_NO_STANDBY_MGR` | Start a second manager |
| `UPGRADE_FAILED_PULL` | Check the version number, and if the server can reach the registry |

`ceph orch upgrade stop` ends the upgrade. **It doesn't undo anything.** Parts that are new stay new. Don't try to put them back; ask for help.

## Verify

```bash
ceph versions                               # one version for everything
ceph health detail
ceph osd dump | grep require_osd_release    # only look, don't change it
```

- [ ] All parts have the new version
- [ ] New warnings about keys: follow the security notices above
- [ ] Clients can read and write: test block, files and S3
- [ ] The dashboard and the alerts work
- [ ] Everything you turned off, such as scrubbing, is on again

cephadm changes `require_osd_release` by itself after a large upgrade. You can't lower it again.

## See also

- [Known Issues](../../troubleshooting/known-issues.md): read this before you choose a version
- [Health Checks](../health-checks/index.md)
