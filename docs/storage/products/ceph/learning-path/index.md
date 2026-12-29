---
tags:
  - ceph
  - learning-path
description: "Learn Ceph in five steps: the words, how data is spread, a small test cluster, daily work, and what to do when something breaks."
---
# Ceph Distributed Storage — Learning Path

<div class="kb-summary">
New to Ceph? Read the pages in this order, and try each step on a test cluster.

*Applies to: Ceph with cephadm*
</div>

```d2
direction: down

a: "1. Learn the words"
b: "2. Build a small\ntest cluster"
c: "3. Look at it every day"
d: "4. Break it on purpose\nand repair it"
e: "5. Make it secure"
f: "Ready to help\nwith a real cluster"

a -> b
b -> c
c -> d
d -> e
e -> f
```

## The words you need

| Word | What it is |
|---|---|
| **OSD** | The program that looks after one disk |
| **Monitor (MON)** | Knows the state of the cluster. More than half of the monitors must be up |
| **Manager (MGR)** | Runs the dashboard and extra functions |
| **Pool** | A group of data with its own rules, for example "3 copies" |
| **PG** | A small part of a pool. Ceph moves and repairs data per PG |
| **CRUSH** | The rules that decide on which disks the data goes |
| **RBD, CephFS, RGW** | Block storage, file storage, and S3 storage |

## The five steps

**1. Learn how it works.** Read [How It Works](../architecture/how-it-works/index.md), then [Design Standards](../architecture/design-standards/index.md).

- [ ] You can explain why 3 copies need at least 3 servers
- [ ] You know what happens at 85%, 90% and 95% full

**2. Build a test cluster.** Use three small VMs with an extra empty disk each. Follow [Deploy](../deploy/index.md).

- [ ] `ceph -s` says `HEALTH_OK`
- [ ] You can write a file and read it back

**3. Look at it every day.** Use [Health Checks](../operations/health-checks/index.md) and the [CLI Reference](../operations/cli-reference/index.md).

- [ ] You can say what `up`, `down`, `in` and `out` mean
- [ ] You can find the fullest OSD

**4. Break it on purpose, only on the test cluster.** Turn a VM off. See what `ceph -s` says, then turn it on again. Replace an OSD with the steps in [Procedures](../operations/procedures/index.md). Read [Common Issues](../troubleshooting/common-issues/index.md) and [Diagnostics](../troubleshooting/diagnostics/index.md).

- [ ] You know why you never "force" the removal of an OSD
- [ ] You know when to stop and ask for help

**5. Make it secure.** Read [Authentication](../security/authentication/index.md), [Access Control](../security/access-control/index.md), [Encryption](../security/encryption/index.md) and [Hardening](../security/hardening/index.md).

- [ ] Each app has its own account, and no app uses the admin key

## After that

- [Install and upgrade](../operations/install-upgrade/index.md): practice an upgrade on the test cluster
- [Backup and restore](../operations/backup-restore/index.md): **copies in Ceph aren't a backup.** If someone deletes a file, all copies are gone
- [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation/index.md)
