---
tags:
  - ceph
description: "Version history and release notes for Ceph."
---
# Ceph — Release Notes

*Applies to: Ceph Squid (19.2), Tentacle (20.2) and Umbrella (21.2)*

<div class="kb-summary">
Version history and release notes for Ceph.
</div>

![Release Notes](../../../assets/ceph-release-notes.svg)

## Version History

!!! danger "Security: upgrade to 21.2.2 or 20.2.6. Squid users: 19.2.9, then plan a newer release"
    **Versions before 19.2.6, 20.2.4 and 21.2.0 have the holes below**, and Ceph says to upgrade immediately. The December updates fix one more: with Swift TempURLs, a user could read files of another user.

    - [CVE-2025-30156](https://docs.ceph.com/en/latest/security/CVE-2025-30156/): an attacker with a basic login and network access can become an admin.
    - [CVE-2026-50152](https://docs.ceph.com/en/latest/security/CVE-2026-50152/): anyone with `mon allow r` can read **disk encryption
      passphrases and cephadm's SSH key**, which can give them root access to your hosts.
      Ceph strongly recommends **replacing cephadm's SSH key**.
    - [CVE-2026-54330](https://docs.ceph.com/en/latest/security/CVE-2026-54330/): a presigned upload link can be misused to read or change
      objects. The fix blocks some badly signed requests, so **test your S3 apps first**.

    **Read each notice's upgrade steps first.** New health warnings about login keys are
    normal. cephadm replaces the cluster's own keys, but **you must replace client keys**.
    Red Hat and other vendors use different version numbers, so check their notices.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| 21.2.2 Umbrella | 2026-12-21 | Active. Estimated end of life: 2028-06-01 | [Release notes](https://docs.ceph.com/en/latest/releases/umbrella/) |
| 20.2.6 Tentacle | 2026-12-21 | Active. Estimated end of life: 2027-06-01 | [Release notes](https://docs.ceph.com/en/latest/releases/tentacle/) |
| 19.2.9 Squid | 2026-12-28 | **The last version. No more updates, also no security fixes** | [Release notes](https://docs.ceph.com/en/latest/releases/squid/) |
| 18.2 Reef and older | See notes | No longer supported | [All releases](https://docs.ceph.com/en/latest/releases/) |

## Key Terminology

**Major Version**
: A release containing significant new features or architectural changes; may require additional planning and testing.

**Patch Release**
: A targeted fix release that addresses bugs or security issues within a major/minor version.

**EOL (End of Life)**
: Date after which the vendor no longer provides updates, security patches, or technical support.

**Upgrade Path**
: The supported sequence of versions a system must traverse to reach a target version (some versions cannot be skipped).

## Upgrade Path

Review the vendor's official upgrade documentation and compatibility matrix before beginning any version change. Validate that all dependent components (OS, drivers, integration plugins) support the target version. Perform upgrades in a staged approach: dev/test environment first, then production. Capture a snapshot or backup immediately prior to the upgrade window. After the upgrade, run post-validation health checks and confirm all services are operating normally.
