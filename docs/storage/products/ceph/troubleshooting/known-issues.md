---
tags:
  - troubleshooting
  - ceph
  - known-issues
description: "Real bugs and changes in recent Ceph versions, from the official release notes, with the version that fixes them."
---
# Ceph — Known Issues and Error Codes

<div class="kb-summary">
Bugs and surprises in recent Ceph versions, and which version fixes them.

*Applies to: Ceph Squid (19.2), Tentacle (20.2) and Umbrella (21.2), checked on 2026-12-28*
</div>

```d2
direction: down

a: "ceph versions"
q: "Which release?" {shape: diamond}
s: "Go to 19.2.9 now.\nThen plan 20.2 or 21.2"
t: "Go to 20.2.6\nor newer"
u: "Go to 21.2.2\nor newer"
o: "No more updates.\nPlan an upgrade now"

a -> q
q -> o: "18.2 or older"
q -> s: "19.2"
q -> t: "20.2"
q -> u: "21.2"
```

## Before you begin

- Run `ceph versions` to see which version **every** part has
- This list comes from the release notes of [Squid](https://docs.ceph.com/en/latest/releases/squid/), [Tentacle](https://docs.ceph.com/en/latest/releases/tentacle/) and [Umbrella](https://docs.ceph.com/en/latest/releases/umbrella/). It isn't complete
- Red Hat and other companies use their own version numbers. Ask them

## Data and security

| Problem | Where | Fixed in |
|---|---|---|
| **Data can be damaged** in erasure-coded pools, when one request both writes and truncates | Squid | 19.2.9. For other releases, look for "truncate" in the release notes, or ask support |
| A simple account can become admin, or read the disk keys ([CVE-2025-30156](https://docs.ceph.com/en/latest/security/CVE-2025-30156/), [CVE-2026-50152](https://docs.ceph.com/en/latest/security/CVE-2026-50152/)) | All older versions | 19.2.6, 20.2.4, 21.2.0. **You must also replace keys** |
| S3 users can get more access ([CVE-2026-39944](https://docs.ceph.com/en/latest/security/CVE-2026-39944/), [CVE-2026-54330](https://docs.ceph.com/en/latest/security/CVE-2026-54330/)) | All older versions | 19.2.6, 20.2.4, 21.2.0 |
| With Swift TempURLs, a user can read files of another user | RGW | 19.2.8, 20.2.6, 21.2.2 |

## Upgrades and cephadm

| Problem | Where | What to do |
|---|---|---|
| Umbrella doesn't run on older processors. It needs `x86-64-v3` | 21.x | [Check every server](../operations/install-upgrade/index.md#before-you-begin) first |
| cephadm uses a **development image** by default | 21.2.0 | Use 21.2.1 or newer |
| `ceph orch osd rm --replace` **also erases the old disk** | Some versions. The release notes list the fix in 21.2.1 | Don't count on the old disk as a spare copy |
| Don't install this version. Ceph withdrew its advice | 19.2.1 | Use the newest version |

## S3 (RGW)

| Problem | Where | What to do |
|---|---|---|
| Uploads with a presigned link fail if `Content-Type` isn't signed | 19.2.6, 20.2.4 | Fixed in 19.2.7, 20.2.5 and 21.2.0 |
| S3 Select stops working | 19.2.9 turns it off | If you still need it, set `rgw_disable_s3select` to `false` before the update |

## Not a bug, but often asked

| You see | Page |
|---|---|
| An OSD is down or full, or the cluster is slow | [Common Issues](common-issues/index.md) |
| A warning code | [What a warning means](../operations/health-checks/index.md#what-a-warning-means) |
| Old S3 data that belongs to no bucket | Use [`rgw-orphan-list`](https://docs.ceph.com/en/latest/radosgw/orphans/). Don't use the old `orphans` commands of `radosgw-admin`, and don't delete anything without checking it |

The old version of this page listed general problems as "known issues", with versions that we couldn't confirm. We removed them.

## See also

- [Lifecycle & Upgrades](../operations/install-upgrade/index.md)
- [Escalation](escalation/index.md)
