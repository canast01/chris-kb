---
tags:
  - ansible
  - operations
---
# Ansible — Backup & Restore

```bash
# Ensure remote is current
git push origin main
git push origin --tags

# Mirror to secondary backup remote
git remote add backup git@backup-gitlab.example.com:ansible/infrastructure.git
git push backup --mirror
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `fatal: remote backup already exists.` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

```bash
# On the AWX/AAP server
awx-manage dumpdata --natural-foreign --natural-primary \
  -e sessions -e admin \
  > /tmp/awx-dump-$(date +%F).json

scp /tmp/awx-dump-$(date +%F).json backup-server:/backups/awx/
```

```bash
pip install awxkit

# Export all objects (no resource flags = export everything; output goes to stdout)
awx export \
  --conf.host https://awx.example.com \
  --conf.token "$AWX_TOKEN" > awx-backup-$(date +%F).json

# Export specific types
awx export --job_templates > job_templates.json
awx export --credentials > credentials.json  # secret values are not exported
awx export --inventory > inventories.json
```

```text title="Expected output"
Output varies; see https://github.com/ansible/awx/blob/devel/awxkit/awxkit/cli/resource.py (`awx export > exportfile`)
```
```yaml
- name: Export AWX job templates
  hosts: localhost
  gather_facts: false
  collections: [ansible.controller]
  tasks:
    - name: Export all job templates
      ansible.controller.export:
        job_templates: "all"
      register: export_data

    - name: Write export file
      ansible.builtin.copy:
        content: "{{ export_data | to_nice_json }}"
        dest: "/backups/awx/job-templates-{{ ansible_date_time.date }}.json"
```
```bash
# Push secrets to HashiCorp Vault
ansible-vault view group_vars/prod/vault.yml | \
  while IFS=': ' read -r key value; do
    vault kv put secret/ansible/prod/$key value="$value"
  done
```

```bash
# Generate new password file
openssl rand -base64 32 > ~/.ansible_vault_pass_new

# Rekey all vault files
find . -name "vault.yml" -exec ansible-vault rekey \
  --new-vault-password-file ~/.ansible_vault_pass_new {} \;

mv ~/.ansible_vault_pass_new ~/.ansible_vault_pass
```

```bash
# 1. Install ansible-core
dnf install -y epel-release ansible-core

# 2. Restore SSH keys
mkdir -p /home/ansible/.ssh && chmod 700 /home/ansible/.ssh
scp backup-server:/backups/ansible/ssh/latest/* /home/ansible/.ssh/
chown -R ansible: /home/ansible/.ssh && chmod 600 /home/ansible/.ssh/*

# 3. Clone project
git clone git@github.com:example/ansible-infrastructure.git /opt/ansible-project

# 4. Install dependencies
cd /opt/ansible-project
ansible-galaxy collection install -r requirements.yml -p ./collections/
ansible-galaxy role install -r requirements.yml

# 5. Verify
ansible all -i inventory/production/ -m ansible.builtin.ping
ansible-vault view group_vars/prod/vault.yml
```

```bash
# Kubernetes AWX operator: restore from an AWXBackup into a (new) AWX deployment
cat <<EOF | kubectl apply -f -
apiVersion: awx.ansible.com/v1beta1
kind: AWXRestore
metadata:
  name: restore1
  namespace: awx
spec:
  deployment_name: awx-prod
  backup_name: awxbackup-2024-01-15
EOF

# Re-import job templates if needed
awx import \
  --conf.host https://awx.example.com \
  --conf.token "$AWX_TOKEN" < awx-backup.json
```

```text title="Expected output"
Output varies; see https://github.com/ansible/awx-operator/blob/devel/roles/restore/README.md (delete the old AWX CR and its postgres-15 PVC first; see https://github.com/ansible/awx-operator/blob/devel/docs/upgrade/upgrading.md)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | AWXRestore does not complete | Check the operator log: `kubectl logs -n awx deployments/awx-operator-controller-manager -c awx-manager` (https://github.com/ansible/awx-operator/blob/devel/docs/installation/basic-install.md). |

```bash
#!/bin/bash
# Run monthly to verify backup integrity
cd /opt/ansible-project

git ls-remote backup HEAD && echo "PASS: Git backup remote reachable"
test -f /backups/ansible/ssh/latest/ansible_ed25519 && echo "PASS: SSH key backup present"
ansible-vault view group_vars/prod/vault.yml > /dev/null && echo "PASS: Vault decryption OK"
test -f /backups/awx/awx-backup-$(date -d yesterday +%F).json && echo "PASS: AWX backup found"
```

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

participant "Source\n(Ansible)" as SRC
participant "Backup Engine" as ENG
participant "Target / Vault" as TGT

SRC -> ENG: Verify
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done

@enduml
```

## Before you begin

- **Access:** SSH key or service account with sudo on managed hosts; Ansible control node
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Ansible — Procedures](../procedures/)
- [Ansible — Health Checks](../health-checks/)
- [Ansible — Common Issues](../../troubleshooting/common-issues/)
