---
tags:
  - aws
  - release-notes
description: "What changed in Amazon EVS and when: VCF versions, server types, limits and Regions, with the source for each date."
---
# Amazon EVS: Release Notes

<div class="kb-summary">
EVS has no version number of its own. What changes is the list of VCF versions, server types and Regions that it supports.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

a: "Aug 2025\nFirst release\nVCF 5.2.1"
b: "Jan 2026\nVCF 5.2.2"
c: "May 2026\nSelf-deployed mode\n32 hosts"
d: "Nov 2026\nHosts without\nown disks"
e: "Dec 2026\ni7ie servers"

a -> b -> c -> d -> e
```

## Version history

Checked on 2026-12-22.

| Version | Released | What's new | Source |
|---|---|---|---|
| i7ie.metal-24xl | 2026-12-11 | New server type for VCF 9.x, needs ESX 9.0.2.0 or later | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| VCF 9.1.1 and r7i in EDO | 2026-11-16 | The EVS Deployment Orchestrator (EDO) supports r7i hosts with FSx for NetApp ONTAP, and VCF 9.1.1 | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| Hosts without own disks | 2026-11-04 | Steps for r7i hosts with FSx for OpenZFS | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| vSAN warning | 2026-11-02 | AWS Health tells you when a vSAN cluster is 70% full | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| i7i.metal-48xl | 2026-08-27 | New server type | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| Add-on depot | 2026-05-21 | `GetDepotUrl` gives the address of the EVS add-on for ESX | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| 32 hosts | 2026-05-18 | Up to 32 hosts in one environment | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| Self-deployed mode | 2026-05-06 | You install VCF 9.0 or 9.1 yourself | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| i7i.metal-24xl | 2026-04-27 | New server type | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| Windows Server licences | 2026-04-20 | Connectors, and Windows Server licences per VM | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| VCF 5.2.2 | 2026-01-20 | You can choose the VCF and ESX version | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| HCX over the internet | 2025-09-18 | Migration without a private line | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| First release | 2025-08-05 | VCF 5.2.1 on i4i.metal | [AWS news](https://aws.amazon.com/about-aws/whats-new/2025/08/aws-general-availability-amazon-elastic-evs/) |

## Which versions can I use now?

The list changes often. Ask AWS instead of trusting a page:

```bash
aws evs get-versions
```

- **VCF 5.2.x:** EVS installs it (EVS-deployed mode).
- **VCF 9.0 and 9.1:** you install it (Self-deployed mode).

## Before you change a version

1. Read Broadcom's release notes for the target version.
2. Check that your server type and the [EVS add-on](operations/install-upgrade.md#the-evs-add-on) support it.
3. Check backup, monitoring and HCX for the same version.
4. Follow [Updates and upgrades](operations/install-upgrade.md).

## Sources

- [Supported VCF versions and instance types](https://docs.aws.amazon.com/evs/latest/userguide/versions-provided.html)
- [Document history of the EVS User Guide](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html)
