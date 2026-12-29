---
tags:
  - ansible
  - deploy
search:
  boost: 1.5
description: "Set up Ansible step by step: install it with pipx, prepare the servers, check the host keys, write an inventory and run a first playbook."
---
# Ansible — Environment Setup

<div class="kb-summary">
From nothing to a first playbook that works, without shortcuts that you regret later.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
i: "1. Install\nwith pipx"
k: "2. Key and account\non each server"
h: "3. Check\nhost keys"
v: "4. Inventory"
p: "5. First playbook\n--check first"
i -> k -> h -> v -> p
```

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: Ansible 101 — Episode 1: Introduction to Ansible](https://www.youtube.com/watch?v=goclfp6a2IQ){ .md-button }
<!-- /video-link -->

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** an account on the control node, and an administrator who can prepare the servers
- **Changes:** step 2 creates an account that can become root. Get approval for it
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory
- **Python:** ansible-core 2.22 needs Python 3.13 or newer on the control node, and Python 3.9 or newer on the servers

## 1. Install Ansible

```bash
pipx install --include-deps ansible
ansible --version
```

- `pipx` keeps Ansible apart from the Python of your system. Don't use `sudo pip install`
- For only the basic modules, use `pipx install ansible-core`
- For a team, fix the version: `pipx install ansible-core==2.22.1`
- Red Hat and others also have packages. They're often older. Compare them with the [support dates](../release-notes.md)

## 2. Prepare the Servers

On the control node, make a key **with a passphrase**:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/ansible -C "ansible control node"
```

Each server needs:

- An account for Ansible, for example `ansible`, with this public key
- The right to become root with `sudo`. Read [Access Control](../security/access-control/index.md) first: this account is as powerful as root

For Windows, see [Authentication](../security/authentication/index.md#windows).

## 3. Check the Host Keys

SSH asks you if it's the right server. **Compare the key. Don't just say yes**, and don't turn off the check.

```bash
# On the server's own console:
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub

# On the control node. Compare the two:
ssh -i ~/.ssh/ansible ansible@<server>
```

For many servers, use SSH certificates, or let your build system hand over the keys.

## 4. Write the Inventory

```yaml
# inventory/test/hosts.yml
all:
  vars:
    ansible_user: ansible
    ansible_ssh_private_key_file: ~/.ssh/ansible
  children:
    web:
      hosts:
        web01.test.example.com:
```

```bash
ansible-inventory -i inventory/test --graph
ansible web -i inventory/test -m ansible.builtin.ping
```

You should see `"ping": "pong"` for **each** server.

## 5. Run a First Playbook

```yaml
# playbooks/site.yml
- name: Basic settings
  hosts: web
  tasks:
    - name: Install chrony
      ansible.builtin.dnf:
        name: chrony
        state: present
      become: true

    - name: Start chrony, now and after a restart
      ansible.builtin.systemd_service:
        name: chronyd
        state: started
        enabled: true
      become: true
```

This is for Red Hat Linux. On Ubuntu, use `ansible.builtin.apt`, and the service `chrony`.

```bash
ansible-playbook playbooks/site.yml -i inventory/test --syntax-check
ansible-playbook playbooks/site.yml -i inventory/test --check --diff --ask-become-pass
ansible-playbook playbooks/site.yml -i inventory/test --ask-become-pass
```

With `--check`, the second task can fail because chrony isn't really installed yet. That's normal on the first run.

## Verify

- [ ] `ansible --version` shows the version that you want
- [ ] Each server answers with `pong`
- [ ] A second run shows `changed=0`
- [ ] The project is in Git, without keys or passwords

## See also

- [Design Standards](../architecture/design-standards/index.md)
- [Install and upgrade](../operations/install-upgrade/index.md)
- [Common Issues](../troubleshooting/common-issues/index.md)
