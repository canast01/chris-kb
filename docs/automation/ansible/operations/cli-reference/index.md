---
tags:
  - ansible
  - operations
description: "The most useful commands for ansible, ansible-playbook, ansible-inventory, ansible-vault, ansible-galaxy, ansible-doc and ansible-config."
---
# Ansible — CLI Reference

<div class="kb-summary">
The commands that you need most, by task.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
l: "Look\ninventory, doc, config"
t: "Test\n--syntax-check, --check"
r: "Run\nansible-playbook"
l -> t -> r
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** the control node, in the project folder
- **Changes:** `ansible` and `ansible-playbook` **can change servers**. Look at the server list first
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory

## Look First

| Command | Shows |
|---|---|
| `ansible-inventory -i inventory/prod --graph` | Groups and servers |
| `ansible-playbook site.yml -i inventory/prod --list-hosts` | Which servers the playbook would use |
| `ansible-playbook site.yml --list-tasks` | The tasks, in order |
| `ansible-playbook site.yml --list-tags` | The tags |
| `ansible-doc ansible.builtin.copy` | Help and examples for a module |
| `ansible-doc -l ansible.posix` | What is in a collection |
| `ansible-config dump --only-changed` | Settings that aren't the default |

`ansible-inventory --host <server>` and `--list` show **all** variables. This can include passwords.

## Run a Playbook

```bash
ansible-playbook site.yml -i inventory/prod --syntax-check
ansible-playbook site.yml -i inventory/prod --limit web01.example.com --check --diff
ansible-playbook site.yml -i inventory/prod --limit web01.example.com
ansible-playbook site.yml -i inventory/prod
```

| Option | What it does |
|---|---|
| `--check` | Only shows what would change. Some tasks can't be tested this way |
| `--diff` | Shows changes in files. **It can show secrets** |
| `--limit <pattern>` | Only these servers |
| `--tags <tag>`, `--skip-tags <tag>` | Only these tasks, or not these tasks |
| `-e "name=value"` | Sets a variable. It wins over all others. **Not for passwords** |
| `-e @file.yml` | Reads variables from a file |
| `--ask-become-pass` | Asks for the sudo password |
| `--vault-id prod@prompt` | Asks for the vault password |
| `--forks 20` | 20 servers at the same time |
| `--step` | Asks before each task |
| `--force-handlers` | Runs handlers even if a task failed |
| `-v`, `-vvv` | More output. `-vvv` shows how it connects |

## Which Servers?

| Pattern | Means |
|---|---|
| `web` | The group |
| `web:db` | Both groups |
| `web:&prod` | Servers that are in **both** groups |
| `web:!web01.example.com` | The group without one server |
| `web[0]` | The first server of the group |

Put patterns in single quotes. The shell has its own meaning for `!` and `&`.

## One Task Without a Playbook

These only read:

```bash
ansible all -i inventory/prod -m ansible.builtin.ping
ansible web -i inventory/prod -m ansible.builtin.command -a "uptime"
ansible web -i inventory/prod -m ansible.builtin.setup -a "filter=ansible_distribution*"
ansible windows -i inventory/prod -m ansible.windows.win_ping
```

`ansible.builtin.ping` isn't a network ping. It signs in and runs Python.

These **change** servers:

```bash
ansible web -i inventory/test -b -m ansible.builtin.dnf -a "name=chrony state=present"
ansible web -i inventory/test -b -m ansible.builtin.systemd_service -a "name=chronyd state=restarted"
```

For anything that you do twice, write a playbook. Then it's in Git, and others can check it.

## Vault

| Command | What it does |
|---|---|
| `ansible-vault create --vault-id prod@prompt <file>` | Makes a new encrypted file |
| `ansible-vault edit --vault-id prod@prompt <file>` | Changes it |
| `ansible-vault view --vault-id prod@prompt <file>` | **Shows the secrets** |
| `ansible-vault encrypt --vault-id prod@prompt <file>` | Encrypts a normal file |
| `ansible-vault rekey …` | Changes the password. [Read this first](../../security/encryption/index.md#change-the-vault-password) |

## Collections

```bash
ansible-galaxy collection install -r requirements.yml -p collections
ansible-galaxy collection list
ansible-galaxy collection verify -r requirements.yml -p collections
```

## Execution Environments

```bash
ansible-navigator run site.yml -i inventory/test --eei <registry>/<name>:<tag> -m stdout
ansible-navigator images
```

## See also

- [Procedures](../procedures/index.md)
- [Scripts](../scripts/index.md)
- [All settings, in Ansible's guide](https://docs.ansible.com/projects/ansible/latest/reference_appendices/config.html)
