---
tags:
  - ansible
  - deployment
search:
  boost: 1.5
description: "Step-by-step guide to installing Ansible, configuring inventory and SSH authentication, testing connectivity, and running your first playbook."
---
# Ansible — Environment Setup

<div class="kb-summary">
Step-by-step guide to installing Ansible, configuring inventory and SSH authentication, testing connectivity, and running your first playbook.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right

plan: "Plan" {shape: oval}
install_ansible: "Install Ansible" {shape: rectangle}
configure_inventory_file: "Configure Inventory File" {shape: rectangle}
configure_ssh_key_authentication: "Configure SSH Key Authentication" {shape: rectangle}
configure_ansiblecfg: "Configure ansible.cfg" {shape: rectangle}
test_connectivity: "Test Connectivity" {shape: rectangle}
install_required_collections_and_rol: "Install Required Collections and Roles" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> install_ansible
install_ansible -> configure_inventory_file
configure_inventory_file -> configure_ssh_key_authentication
configure_ssh_key_authentication -> configure_ansiblecfg
configure_ansiblecfg -> test_connectivity
test_connectivity -> install_required_collections_and_rol
install_required_collections_and_rol -> validate
```

## Before you begin

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: Ansible 101 — Episode 1: Introduction to Ansible](https://www.youtube.com/watch?v=goclfp6a2IQ){ .md-button }
<!-- /video-link -->

- **Access:** SSH key or service account with sudo on managed hosts; Ansible control node
- **Environment:** DNS, NTP, and network connectivity verified before starting
- **Change management:** change request approved; maintenance window scheduled
- **Rollback:** snapshot or backup taken immediately before deployment begins
- **Time estimate:** 30–90 minutes — do not start if less than 2 hours are available

---

## Install Ansible

Install Ansible using the package manager appropriate for your control node OS, or via Python pip for a version-flexible install.

```bash
# Python pip (any OS, latest Ansible)
pip3 install ansible

# RHEL / CentOS / Fedora
dnf install ansible

# Debian / Ubuntu
apt install ansible
```


```text title="Expected output"
Output varies; see https://docs.ansible.com/ansible/latest/installation_guide/intro_installation.html (current community package: ansible 15.0.0 on ansible-core 2.22, https://pypi.org/project/ansible/15.0.0/)
```

Verify the installation:

```bash
ansible --version
```


```text title="Expected output"
Output varies; see https://docs.ansible.com/ansible/latest/cli/ansible.html
```

Confirm the output shows the Ansible version, Python version, and the path to the active configuration file.

## Configure Inventory File

The inventory file tells Ansible which hosts to manage and how to group them. Use either the default system-wide location or a project-level file.

```bash
# System-wide inventory
/etc/ansible/hosts

# Project-level inventory (recommended)
inventory/hosts.yml
```

Example `inventory/hosts.yml`:

```yaml
all:
  children:
    webservers:
      hosts:
        web01.example.com:
        web02.example.com:
    dbservers:
      hosts:
        db01.example.com:
          ansible_user: dbadmin
```

Verify the inventory parses correctly:

```bash
ansible-inventory --list -i inventory/
```

## Configure SSH Key Authentication

Ansible connects to managed hosts over SSH. Key-based authentication is required — password authentication should not be used in production.

```bash
# Generate a dedicated key pair for Ansible
ssh-keygen -t ed25519 -C "ansible" -f ~/.ssh/id_ed25519

# Copy the public key to each managed host
ssh-copy-id -i ~/.ssh/id_ed25519.pub ansible@web01.example.com
ssh-copy-id -i ~/.ssh/id_ed25519.pub ansible@web02.example.com
ssh-copy-id -i ~/.ssh/id_ed25519.pub ansible@db01.example.com
```

Test connectivity after key distribution:

```bash
ansible all -m ping -i inventory/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `fatal: [prod-web-01]: FAILED! => {"msg": "Missing sudo password"}` | Add the `-K` / `--ask-become-pass` flag, configure passwordless sudo, or set `ansible_become_password` (vault-encrypted) in inventory. |

All hosts should return `"pong"`.

## Configure ansible.cfg

Create an `ansible.cfg` in your project directory. Settings here override the system-wide defaults and are picked up automatically when you run Ansible from the project root.

```ini
[defaults]
inventory          = inventory/
remote_user        = ansible
private_key_file   = ~/.ssh/id_ed25519
host_key_checking  = False
retry_files_enabled = False
stdout_callback    = ansible.builtin.default
callback_result_format = yaml

[privilege_escalation]
become       = True
become_method = sudo
become_user  = root
```

Confirm the active config file is picked up:

```bash
ansible --version | grep "config file"
```

## Test Connectivity

Run the built-in `ping` module against all hosts to confirm SSH access, Python availability, and inventory correctness:

```bash
ansible all -m ping -i inventory/
```

Expected output for each host:

```yaml
web01.example.com | SUCCESS => {
    "changed": false,
    "ping": "pong"
}
```

If any host fails, check: SSH key distribution, firewall rules on port 22, `remote_user` in `ansible.cfg`, and that Python 3 is installed on the managed host.

## Install Required Collections and Roles

Ansible Galaxy hosts community collections and roles. Install what your playbooks need before first run.

```bash
# Install collections
ansible-galaxy collection install community.vmware vmware.vmware_rest community.general

# Install roles
ansible-galaxy role install geerlingguy.apache geerlingguy.mysql
```

Pin versions for reproducible environments using a `requirements.yml` file:

```yaml
collections:
  - name: community.vmware
    version: ">=4.0.0"
  - name: vmware.vmware_rest
    version: ">=3.0.0"

roles:
  - name: geerlingguy.apache
    version: "3.2.0"
```

Install from requirements file:

```bash
ansible-galaxy collection install -r requirements.yml
ansible-galaxy role install -r requirements.yml
```

Verify installed collections:

```bash
ansible-galaxy collection list
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `[ERROR]: Ansible collections not found in expected paths` | Install collections using `ansible-galaxy collection install -r requirements.yml` or verify `ANSIBLE_COLLECTIONS_PATH` environment variable is set correctly. |

## Configure Ansible Vault for Secrets

Never store plaintext passwords or API keys in playbooks or inventory. Use Ansible Vault to encrypt sensitive values.

```bash
# Create an encrypted secrets file
ansible-vault create group_vars/all/vault.yml
```

Add secrets in the editor that opens:

```yaml
vault_db_password: "<db-password>"   # placeholder: type real values only in the encrypted file
vault_api_key: "<api-key>"
```

Reference vault variables in playbooks or other variable files:

```yaml
db_password: "{{ vault_db_password }}"
```

Run playbooks with vault decryption:

```bash
# Prompt for vault password at runtime
ansible-playbook -i inventory/ site.yml --ask-vault-pass

# Use a vault password file (store outside the repo)
ansible-playbook -i inventory/ site.yml --vault-password-file ~/.vault_pass
```

## Run First Playbook

Always run with `--check` (dry run) before applying changes to production.

```bash
# Dry run — shows what would change, makes no changes
ansible-playbook -i inventory/ site.yml --check

# Apply changes
ansible-playbook -i inventory/ site.yml

# Limit to a single host for initial testing
ansible-playbook -i inventory/ site.yml --limit web01.example.com

# Verbose output for troubleshooting
ansible-playbook -i inventory/ site.yml -v
```

Confirm the play recap shows `failed=0` and `unreachable=0` before considering the run successful.

---

## Verify

- Confirm the service or component is running and reachable
- Check management UI for any errors or warnings
- Run a basic functional test (login, read, write) to confirm end-to-end operation

---

## See also

- [Ansible — Procedures](../operations/procedures/)
- [Ansible — Common Issues](../troubleshooting/common-issues/)
- [Ansible — How It Works](../architecture/how-it-works/)
