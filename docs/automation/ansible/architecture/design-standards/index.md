---
tags:
  - ansible
  - architecture
description: "Rules for good Ansible projects: folders, inventories, fixed versions, a safe ansible.cfg, roles, checks and execution environments."
---
# Ansible — Standards

<div class="kb-summary">
Our rules for a project that is safe, easy to read, and gives the same result each time.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: down
r: "Project in Git"
i: "inventory/\nprod and test, apart"
p: "playbooks/"
o: "roles/"
q: "requirements.yml\nfixed versions"
r -> i
r -> p
r -> o
r -> q
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** write access to the Git project
- **Changes:** the files here change how all your playbooks run. Test them with the test inventory
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory

## The Rules

| Rule | Why |
|---|---|
| **One inventory folder for each environment** | A run for test can't reach production by mistake |
| **Fix the version** of Ansible and of each collection | An update can't surprise you |
| Use full names, such as `ansible.builtin.copy` | Two collections can have a module with the same name |
| Give each task a `name` | You find the problem faster |
| Set `become: true` only where it's needed | Fewer things run as root |
| Use a module, not `shell` | A module knows if a change is needed |
| Keep secrets in a vault | See [Encryption](../../security/encryption/index.md) |
| `gather_facts: false` if you don't use facts | Faster |
| Check with `ansible-lint` before you merge | It finds many mistakes |

## Folders

```text
project/
  ansible.cfg
  requirements.yml
  inventory/
    prod/
      hosts.yml
      group_vars/web/vars.yml
      group_vars/web/vault.yml
    test/
      hosts.yml
  playbooks/
    site.yml
  roles/
    web/
      defaults/main.yml
      tasks/main.yml
      handlers/main.yml
      templates/
```

Keep `group_vars` **inside** each inventory folder. Then the values for test and production stay apart.

## Inventory

```yaml
# inventory/prod/hosts.yml
all:
  children:
    web:
      hosts:
        web01.example.com:
        web02.example.com:
    db:
      hosts:
        db01.example.com:
```

## A Safe ansible.cfg

```ini
[defaults]
inventory = inventory/test
roles_path = roles
collections_path = collections
forks = 10
callback_result_format = yaml

[ssh_connection]
pipelining = True
```

- **The default inventory is test, not production.** For production, you must write `-i inventory/prod`
- **Leave host key checking on.** It's the default. It [protects you against a fake server](https://docs.ansible.com/projects/ansible/latest/inventory_guide/connection_details.html)
- **Don't set `become` here.** Then every task would run as root
- `pipelining` is faster. It doesn't work if `requiretty` is on in sudo
- Ansible **ignores** `ansible.cfg` in a folder that everyone can write to. It shows a warning

`ansible-config dump --only-changed` shows which settings are really used.

## Fixed Versions

```yaml
# requirements.yml
collections:
  - name: ansible.posix
    version: "2.2.2"
  - name: community.general
    version: "14.1.0"
```

```bash
ansible-galaxy collection install -r requirements.yml -p collections
ansible-galaxy collection list
```

These are the newest versions in December 2026. Check that each one supports your version of Ansible.

## Tasks That Are Safe to Repeat

```yaml
- name: Is the app installed already?
  ansible.builtin.stat:
    path: /opt/app/bin/app
  register: app

- name: Install the app
  ansible.builtin.command: /opt/install/setup.sh --silent
  when: not app.stat.exists

- name: Read the version
  ansible.builtin.command: /opt/app/bin/app --version
  register: version
  changed_when: false
```

A `when` must give true or false. Since ansible-core 2.19, `when: some_text` is an error. Write `when: some_text | length > 0`.

## Execution Environments

An *execution environment* is a container with Ansible, collections and Python packages. Everybody then uses the same versions. Ansible Automation Platform always uses them.

```yaml
# execution-environment.yml
version: 3
images:
  base_image:
    name: <registry>/<base_image>:<exact_tag>
dependencies:
  galaxy: requirements.yml
```

```bash
ansible-builder build -t <registry>/<name>:1.0.0
ansible-navigator run playbooks/site.yml -i inventory/test --eei <registry>/<name>:1.0.0 -m stdout
```

- **Write `version: 3`.** Without it, `ansible-builder` thinks that the file has version 1
- Don't use the tag `latest`. It can change from one day to the next

## Verify

- [ ] `ansible-lint` shows no errors
- [ ] A second run shows `changed=0`
- [ ] Without `-i`, a run goes to test
- [ ] All versions in `requirements.yml` are fixed

## See also

- [How It Works](../how-it-works/index.md)
- [Hardening](../../security/hardening/index.md)
- [Set up Ansible](../../deploy/index.md)
