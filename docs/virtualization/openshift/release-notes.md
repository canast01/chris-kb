---
tags:
  - openshift
description: "Where to find official OpenShift release notes, lifecycle dates and update guidance."
---
# OpenShift — Release Notes

<div class="kb-summary">
Where to find official OpenShift release notes, lifecycle dates and update guidance.

*Applies to: OpenShift Container Platform 4.22*
</div>
![Release Notes](../../assets/openshift-release-notes.svg)

## Version History

| Version | What to know | Source |
|---|---|---|
| 5.0 | Also available. These pages weren't checked against it | [Red Hat docs](https://docs.redhat.com/en/documentation/openshift_container_platform/) |
| 4.22 | Uses Kubernetes 1.35. These pages were checked against this version | [4.22 release notes](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/release_notes/ocp-4-22-release-notes) |

The old table had unconfirmed dates and features for 4.12 to 4.16, so it was removed. For
other versions, use the version menu in Red Hat's docs.

## Key Terminology

**Minor version**
: A version such as 4.22. You must update **one minor version at a time**.

**Patch (z-stream) release**
: A release such as 4.22.1. Some patch numbers may never be available.

**Extended Update Support (EUS)**
: Extra support for even-numbered **4.x** versions. OpenShift 5 has a different lifecycle,
  so check your version's dates and subscription.

## Upgrade Path

Check the [lifecycle page](https://access.redhat.com/support/policy/updates/openshift) for
support dates, then follow
[the update steps](operations/install-upgrade/index.md#standard-upgrade-procedure). **You
can't roll back an OpenShift update**, and a VM snapshot isn't a way to undo one.

---

## See also

- [OpenShift — Install & Upgrade](operations/install-upgrade/index.md)
- [OpenShift — Backup & Restore](operations/backup-restore/index.md)
