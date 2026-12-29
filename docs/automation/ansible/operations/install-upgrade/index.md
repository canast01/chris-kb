---
tags:
  - ansible
  - operations
description: "Upgrade ansible-core, collections and Ansible Automation Platform safely: new version next to the old one, tests first, and the way to 2.7."
---
# Ansible — Install & Upgrade

<div class="kb-summary">
How to upgrade without breaking your playbooks, and how to get to platform version 2.7.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
r: "Read the\nporting guide"
n: "Install next\nto the old one"
t: "Test with\n--check"
s: "Switch"
r -> n -> t -> s
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** the control node, or an administrator for the platform
- **Changes:** an upgrade can break playbooks. Keep the old version until the new one is tested
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory

## Upgrade Ansible

**Python first:** ansible-core 2.22 needs Python 3.13 or newer on the control node, and 3.9 or newer on the servers. An older server needs an older Ansible. See the [Release Notes](../../release-notes.md).

1. Read the [porting guide](https://docs.ansible.com/projects/ansible/latest/porting_guides/porting_guide_core_2.22.html) of **each** version that you skip
2. Install the new version **next to** the old one:

    ```bash
    pipx install --suffix=-new ansible-core==2.22.1
    ansible-new --version
    ```

3. Look for old code. This finds the most common cases:

    ```bash
    grep -rnE 'ansible_(distribution|os_family|date_time|hostname|fqdn|default_ipv4)\b' playbooks roles
    ansible-lint
    ```

4. Test with the test servers, first with `--check`, then for real. Look for `DEPRECATION WARNING`
5. Switch:

    ```bash
    pipx install --force ansible-core==2.22.1
    pipx uninstall ansible-core-new
    ansible --version
    ```

To go back, install the old number again with `--force`. Packages that you added with `pipx inject` must be added again.

## Upgrade Collections

1. Change the versions in `requirements.yml`, in a new branch
2. Read the changelog of each collection. A new **first** number can break something
3. Install them in a new, empty folder, and test:

    ```bash
    ansible-galaxy collection install -r requirements.yml -p collections-new
    ANSIBLE_COLLECTIONS_PATH=collections-new ansible-playbook site.yml -i inventory/test --check
    ```

## Upgrade the Platform to 2.7

| You have | Way |
|---|---|
| 2.6 in containers, or on OpenShift | Upgrade |
| 2.5 in containers, or on OpenShift | Red Hat's 2.7 guide allows the direct way. Other Red Hat pages say to go to 2.6 first. **Ask Red Hat which one fits you** |
| 2.6 from **RPM** | First **move** to containers or OpenShift with 2.6, then upgrade |
| 2.4 or 2.5 from RPM | Upgrade the RPM to 2.6, then move, then upgrade |

- You can move only between the **same** versions, for example 2.6 RPM to 2.6 containers. So moving and upgrading are always two steps
- In containers, 2.7 needs Red Hat Linux 9.6 or newer, or 10. One server needs at least 16 GB of memory, 4 CPUs and 60 GB of disk
- **Scripts that use the API must go through the gateway.** `https://<gateway>/api/controller/v2/` works. The old address of the controller, `/api/v2/`, gives an error 401 in 2.7. See [Red Hat's list](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.7/upgrade-con_upgrade_api_changes_27)

Before you start:

1. Make a [backup](../backup-restore/index.md), and test it
2. Turn off schedules, and wait until no job runs
3. Do it on a test platform first
4. Follow [Red Hat's guide](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.7/upgrade-con_upgrade_to_aap_2_7) for your way

## Install AWX

The last release is from July 2024, and releases are paused. We don't describe a new installation here. If you have AWX, make backups, keep it off the internet, and plan where to go next.

## Remove Ansible

1. Find everything that uses it: `crontab -l`, systemd timers, pipelines
2. Remove the Ansible key and the sudo rule from **each server**. Do this last, but don't forget it
3. `pipx uninstall ansible`

## Verify

- [ ] `ansible --version` shows the new version, and the Python that you want
- [ ] The most important playbooks run on test, and a second run shows `changed=0`
- [ ] In the platform: one job works, schedules are on again, and people can sign in

## See also

- [Set up Ansible](../../deploy/index.md)
- [Known Issues](../../troubleshooting/known-issues.md)
