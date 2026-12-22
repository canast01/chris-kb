---
tags:
  - ansible
  - operations
---
# Ansible — Install & Upgrade

```bash
dnf install -y epel-release
dnf install -y ansible-core    # minimal, no bundled collections
# or
dnf install -y ansible         # full community package

ansible --version
```


```text title="Expected output"
Output varies; see https://docs.ansible.com/ansible/latest/installation_guide/installation_distros.html (EPEL route for CentOS Stream / AlmaLinux / Rocky Linux)
```

```bash
ansible-galaxy collection install -r requirements.yml
ansible-galaxy role install -r requirements.yml

# Project-local (isolates from system installs)
ansible-galaxy collection install -r requirements.yml -p ./collections/

# Force upgrade
ansible-galaxy collection install -r requirements.yml --upgrade
```
```yaml
# requirements.yml
---
collections:
  - name: community.vmware
    version: ">=4.3.0"
  - name: amazon.aws
    version: ">=8.0.0"
  - name: community.hashi_vault
    version: ">=6.2.0"
  - name: ansible.posix
    version: ">=1.5.4"
  - name: servicenow.itsm
    version: ">=2.5.0"
roles:
  - name: geerlingguy.docker
    version: "7.1.0"
```
```bash
# Check Python exists
ansible -i inventory/ web01 -m ansible.builtin.raw -a "which python3"

# Install Python if missing (raw doesn't need Python)
ansible -i inventory/ web01 -m ansible.builtin.raw \
  -a "dnf install -y python3" --become
```
```powershell
# On Windows target — enable WinRM
# ConfigureRemotingForAnsible.ps1 is no longer in the ansible repo (URL returns 404).
# Creates the HTTP listener on 5985; for HTTPS (5986) see
# https://docs.ansible.com/ansible/latest/os_guide/windows_winrm.html
Enable-PSRemoting -Force
```
```bash
pip install pywinrm
ansible -i inventory/ winhost -m ansible.windows.win_ping \
  -e "ansible_connection=winrm ansible_winrm_transport=ntlm"
```

```text title="Expected output"
Output varies; see https://docs.ansible.com/ansible/latest/os_guide/windows_winrm.html (current pywinrm on PyPI: 0.5.0)
```

```bash
# Review release notes first
# https://github.com/ansible/ansible/blob/devel/changelogs/

# Upgrade in venv
source /opt/ansible/bin/activate
pip install --upgrade ansible-core==2.22.0   # needs Python 3.13+

# Verify collections still compatible
ansible-galaxy collection list
ansible-playbook --syntax-check site.yml

# Check for deprecated syntax
ansible-lint site.yml

# Test against staging first
ansible-playbook -i inventory/staging/ site.yml --check
ansible-playbook -i inventory/staging/ site.yml
```

```text title="Expected output"
Output varies; see https://docs.ansible.com/ansible/latest/porting_guides/porting_guides.html (review the porting guide for each core version you cross)
```

```bash
grep -r "include:"          playbooks/ roles/   # → include_tasks
grep -r "always_run:"       playbooks/ roles/   # → check_mode: false
grep -r "sudo:"             playbooks/ roles/   # → become
grep -rE "^\s+\w+:\s*\|"   roles/              # bare module names
```

```bash
# Install AWX Operator
kubectl apply -k github.com/ansible/awx-operator/config/default?ref=2.19.1

# Deploy AWX instance
cat <<EOF | kubectl apply -f -
apiVersion: awx.ansible.com/v1beta1
kind: AWX
metadata:
  name: awx-prod
  namespace: awx
spec:
  service_type: LoadBalancer
  admin_email: ansible-admin@example.com
  projects_persistence: true
  projects_storage_size: 20Gi
EOF

# Get admin password
kubectl get secret awx-prod-admin-password -n awx \
  -o jsonpath="{.data.password}" | base64 --decode
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: the server doesn't have a resource type "awx" in group "awx.ansible.com"` | Ensure the AWX Operator CRD is fully deployed by waiting for the operator pod to be ready with `kubectl -n awx rollout status deployment/awx-operator-controller-manager` (config/default installs into namespace `awx`). |

```bash
# Update operator version — instance CR stays unchanged
kubectl apply -k github.com/ansible/awx-operator/config/default?ref=<new_version>
kubectl rollout status deployment/awx-prod-web -n awx
kubectl rollout status deployment/awx-prod-task -n awx
```

```text title="Expected output"
Output varies; see https://github.com/ansible/awx-operator/blob/devel/docs/upgrade/upgrading.md (back up first; upgrading the operator upgrades the AWX deployment)
```

```bash
# Create service account
useradd -r -s /bin/bash -m -d /home/ansible ansible

# Generate key
sudo -u ansible ssh-keygen -t ed25519 \
  -C "ansible-control@$(hostname)" \
  -f /home/ansible/.ssh/ansible_ed25519 -N ""

# Distribute to managed nodes
ansible all -i inventory/ -m ansible.posix.authorized_key \
  -a "user=ansible key={{ lookup('file', '/home/ansible/.ssh/ansible_ed25519.pub') }}" \
  --become --user root
```

```d2
direction: right

plan: "Plan" {shape: oval}
verify: "Verify" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> verify
verify -> validate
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

- [Ansible — Deploy](../../deploy/)
