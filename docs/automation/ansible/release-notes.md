---
tags:
  - ansible
description: "Version history and release notes for Ansible."
---
# Ansible — Release Notes

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*

<div class="kb-summary">
Version history and release notes for Ansible.
</div>

![Release Notes](../../assets/ansible-release-notes.svg)

## Version History

Release dates for ansible-core and the Ansible community package are the PyPI upload dates of each x.y.0 release; support phases are from the [ansible-core support matrix](https://docs.ansible.com/ansible/latest/reference_appendices/release_and_maintenance.html). AAP dates are from the [Red Hat product life cycle data](https://access.redhat.com/product-life-cycles/api/v1/products?name=Red%20Hat%20Ansible%20Automation%20Platform) behind the [AAP life cycle page](https://access.redhat.com/support/policy/updates/ansible-automation-platform).

| Version | Released | Summary | Source |
|---------|----------|---------|--------|
| ansible-core 2.22 | 2026-11-02 | Latest major; control node Python 3.13–3.15; EOL May 2028 | [PyPI 2.22.0](https://pypi.org/project/ansible-core/2.22.0/) |
| ansible-core 2.21 | 2026-05-18 | Maintained (security fixes until May 2027); EOL Nov 2027 | [PyPI 2.21.0](https://pypi.org/project/ansible-core/2.21.0/) |
| ansible-core 2.20 | 2025-11-04 | Maintained (security fixes until Nov 2026); EOL May 2027 | [PyPI 2.20.0](https://pypi.org/project/ansible-core/2.20.0/) |
| ansible-core 2.19 | 2025-07-21 | Major templating changes; EOL Nov 2026 | [PyPI 2.19.0](https://pypi.org/project/ansible-core/2.19.0/) |
| ansible-core 2.18 | 2024-11-04 | EOL May 2026 (legacy); still shipped in AAP 2.5–2.7 EEs | [PyPI 2.18.0](https://pypi.org/project/ansible-core/2.18.0/) |
| ansible-core 2.16 | 2023-11-06 | Legacy upstream (EOL July 2025); default ansible-core in AAP 2.5, 2.6 and 2.7 | [PyPI 2.16.0](https://pypi.org/project/ansible-core/2.16.0/), [AAP life cycle](https://access.redhat.com/support/policy/updates/ansible-automation-platform) |
| Ansible package 15.0.0 | 2026-11-17 | Community package on ansible-core 2.22 | [PyPI ansible 15.0.0](https://pypi.org/project/ansible/15.0.0/) |
| Ansible package 14.0.0 | 2026-06-02 | Community package on ansible-core 2.21 | [PyPI ansible 14.0.0](https://pypi.org/project/ansible/14.0.0/) |
| AAP 2.7 | 2026-06-02 | Latest AAP; full support to 2027-06-02 | [Red Hat life cycle](https://access.redhat.com/support/policy/updates/ansible-automation-platform) |
| AAP 2.6 | 2025-10-01 | Full support to 2026-10-01; maintenance to 2028-10-01 | [Red Hat life cycle](https://access.redhat.com/support/policy/updates/ansible-automation-platform) |
| AAP 2.5 | 2024-09-30 | Platform gateway; basis of the EX374 exam; maintenance to 2027-10-02 | [Red Hat life cycle](https://access.redhat.com/support/policy/updates/ansible-automation-platform), [EX374](https://www.redhat.com/en/services/training/red-hat-certified-specialist-developing-automation-ansible-automation-platform-exam?section=objectives) |
| AAP 2.4 (legacy) | 2023-06-27 | Maintenance 2 ended 2026-06-30; EUS to 2027-06-30 | [Red Hat life cycle](https://access.redhat.com/support/policy/updates/ansible-automation-platform) |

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

Upgrade ansible-core via `pip install --upgrade ansible-core==<version>` (ansible-core 2.22 requires Python 3.13 or later on the control node). When moving to a new major version review the [porting guide](https://docs.ansible.com/projects/ansible/latest/porting_guides/porting_guides.html). Test all existing playbooks in a staging inventory before rolling to production controllers. For AAP, use the installer bundle and follow the in-place upgrade procedure documented in the AAP Installation Guide.
