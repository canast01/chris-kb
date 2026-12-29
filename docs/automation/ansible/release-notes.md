---
tags:
  - ansible
  - release-notes
description: "Support dates for ansible-core, the Ansible package and Ansible Automation Platform, what changed in the newest versions, and what will be removed."
---
# Ansible — Release Notes

<div class="kb-summary">
Which versions still get fixes, and what to change before you upgrade.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
a: "2.20\nno fixes since Nov 2026"
b: "2.21\nfixes until May 2027"
c: "2.22\nnewest"
a -> b -> c
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## ansible-core

| Version | Released | Security fixes until | End | Python on the control node | Source |
|---|---|---|---|---|---|
| **2.22** | Nov 2026 | Nov 2027 | May 2028 | 3.13–3.15 | [Ansible](https://docs.ansible.com/projects/ansible/latest/reference_appendices/release_and_maintenance.html) |
| 2.21 | May 2026 | May 2027 | Nov 2027 | 3.12–3.14 | [Ansible](https://docs.ansible.com/projects/ansible/latest/reference_appendices/release_and_maintenance.html) |
| 2.20 | Nov 2025 | 2 Nov 2026: **over** | May 2027 | 3.12–3.14 | [Ansible](https://docs.ansible.com/projects/ansible/latest/reference_appendices/release_and_maintenance.html) |
| 2.19 | Jul 2025 | Over | Nov 2026: **ended** | 3.11–3.13 | [Ansible](https://docs.ansible.com/projects/ansible/latest/reference_appendices/release_and_maintenance.html) |
| 2.18 | Nov 2024 | Over | May 2026: **ended** | 3.11–3.13 | [Ansible](https://docs.ansible.com/projects/ansible/latest/reference_appendices/release_and_maintenance.html) |

**The `ansible` package** is bigger: it has ansible-core and many collections. Only the newest one gets fixes. That's **15.x**, with ansible-core 2.22. Version 14.x ends in December 2026.

## Ansible Automation Platform

| Version | Released | Full support until | Last support | Source |
|---|---|---|---|---|
| **2.7** | 2 Jun 2026 | 2 Jun 2027 | 2 Jun 2029 | [Red Hat](https://access.redhat.com/support/policy/updates/ansible-automation-platform) |
| 2.6 | 1 Oct 2025 | 1 Oct 2026: over | 1 Oct 2028 | [Red Hat](https://access.redhat.com/support/policy/updates/ansible-automation-platform) |
| 2.5 | 30 Sep 2024 | 2 Oct 2025: over | 2 Oct 2027 | [Red Hat](https://access.redhat.com/support/policy/updates/ansible-automation-platform) |
| 2.4 | 27 Jun 2023 | 1 Oct 2024: over | 30 Jun 2026: **over**, unless you have extended support | [Red Hat](https://access.redhat.com/support/policy/updates/ansible-automation-platform) |

After full support, there are only important fixes.

!!! warning "Version 2.7 has no RPM installer"
    On Red Hat Linux, 2.7 runs **only in containers**. With an RPM installation, you must [move to containers or OpenShift](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.7/whats_new-removed_features) first. Plan this as its own project.

## AWX

The last release of AWX is **24.6.1, from 2 July 2024**. The project says that [releases are paused](https://github.com/ansible/awx) while it's rebuilt. So there are no new security fixes in a release. Think about this before you start something new on AWX.

## What Changed in 2.22

- **Ansible hides secrets in its output.** Values from a vault, from `no_log` options and from password prompts show as `$REDACTED$`. For other values, use the new `register_secret` filter
- **It isn't perfect.** It finds only the exact text. A changed copy, for example in base64, isn't hidden. Keep using `no_log`
- You can't print a vault value with `debug` any more

Read the [2.22 porting guide](https://docs.ansible.com/projects/ansible/latest/porting_guides/porting_guide_core_2.22.html).

## What Broke in 2.19

- A `when` that gives text and not true or false is now an **error**. This also finds old mistakes
- Templates inside untrusted data aren't run any more

Read the [2.19 porting guide](https://docs.ansible.com/projects/ansible/latest/porting_guides/porting_guide_core_2.19.html) if you come from 2.18 or older.

## What Will Go Away

| What | Removed in | Use now |
|---|---|---|
| `ansible_distribution` and similar short facts | 2.24 | `ansible_facts['distribution']` |
| `--one-line` and `-o` | 2.23 | The normal output |

## See also

- [Install and upgrade](operations/install-upgrade/index.md)
- [Known Issues](troubleshooting/known-issues.md)
