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

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to find a match: ansible-core` | Run `dnf install -y epel-release` first to enable the EPEL repository. |
    | `Error: Package dnf-plugins-core-4.0.21-1.el9.noarch requires python3-dnf(x86-64) = 4.0.21-1.el9, but none of the providers can be installed` | Run `dnf update -y` to resolve dependency conflicts before installing packages. |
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

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR! Unexpected failure during module execution.` | Ensure WinRM is enabled on the target Windows host with `Enable-PSRemoting -Force` and verify the firewall allows port 5985 (HTTP) or 5986 (HTTPS). |
    | `fatal: [winhost]: UNREACHABLE! => {"msg": "ntlm: HTTPSConnectionPool(host='winhost', port=5986): Max retries exceeded"}` | Verify DNS resolution for the hostname, check network connectivity to the Windows host, and confirm the correct `ansible_host` IP address in your inventory file. |
    | `ERROR! the playbook: inventory/ does not exist` | Ensure the inventory directory path is correct and contains valid inventory files (e.g., `hosts.ini` or `hosts.yml`). |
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

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR! Unexpected Exception: No module named 'jinja2'` | Run `pip install jinja2` in the venv before upgrading ansible-core. |
    | `fatal: [web-staging-01]: FAILED! => {"msg": "Timeout waiting for privilege escalation prompt."}` | Ensure staging inventory has correct `ansible_become_pass` or SSH key permissions for the staging user. |
```bash
grep -r "include:"          playbooks/ roles/   # → include_tasks
grep -r "always_run:"       playbooks/ roles/   # → check_mode: false
grep -r "sudo:"             playbooks/ roles/   # → become
grep -rE "^\s+\w+:\s*\|"   roles/              # bare module names
```

```text title="Expected output"
playbooks/deploy.yml:5:    - include: tasks/pre-flight.yml
playbooks/deploy.yml:12:    - include: common/setup.yml
roles/webserver/tasks/main.yml:8:    - include: ssl-config.yml
roles/database/handlers/main.yml:3:    - include: restart-db.yml
playbooks/legacy/bootstrap.yml:22:    - include: roles/monitoring/tasks/check.yml
playbooks/deploy.yml:18:      always_run: yes
roles/webserver/tasks/main.yml:45:      always_run: true
playbooks/maintenance.yml:9:      always_run: no
roles/app/tasks/deploy.yml:33:        sudo: yes
roles/database/tasks/main.yml:7:        sudo: no
roles/webserver/tasks/ssl.yml:12:        sudo: true
roles/app/handlers/main.yml:28:      shell: |
roles/monitoring/tasks/check.yml:15:      command: |
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `grep: roles/: No such file or directory` | Ensure you run this command from the Ansible project root directory where both `playbooks/` and `roles/` directories exist. |
    | `No matches found` | If the grep returns no output, your playbooks may already be using Ansible 2.3+ syntax (include_tasks, check_mode, become); verify by checking a sample playbook manually. |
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

```text title="Expected output"
namespace/awx created
serviceaccount/awx-operator-controller-manager created
role.rbac.authorization.k8s.io/awx-operator-leader-election-role created
rolebinding.rbac.authorization.k8s.io/awx-operator-leader-election-rolebinding created
clusterrole.rbac.authorization.k8s.io/awx-operator-manager-role created
clusterrolebinding.rbac.authorization.k8s.io/awx-operator-manager-rolebinding created
deployment.apps/awx-operator-controller-manager created
awx.awx.ansible.com/awx-prod created
ansible-admin-p4s9w2k1x7
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: the server doesn't have a resource type "awx" in group "awx.ansible.com"` | Ensure the AWX Operator CRD is fully deployed by waiting for the operator pod to be ready with `kubectl -n awx rollout status deployment/awx-operator-controller-manager` (config/default installs into namespace `awx`). |
    | `Error from server (NotFound): secrets "awx-prod-admin-password" not found` | Wait for the AWX instance to finish initializing (typically 2-3 minutes) before retrieving the secret; check status with `kubectl get awx -n awx`. |
    | `error: unable to recognize "STDIN": no matches for kind "AWX" in version "awx.ansible.com/v1beta1"` | Verify the operator deployment completed successfully and the CRD is registered with `kubectl get crd | grep awx`. |
```bash
# Update operator version — instance CR stays unchanged
kubectl apply -k github.com/ansible/awx-operator/config/default?ref=<new_version>
kubectl rollout status deployment/awx-prod-web -n awx
kubectl rollout status deployment/awx-prod-task -n awx
```

```text title="Expected output"
Output varies; see https://github.com/ansible/awx-operator/blob/devel/docs/upgrade/upgrading.md (back up first; upgrading the operator upgrades the AWX deployment)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: unable to recognize "github.com/awx-operator/config/default?ref=<new_version>": no matches for kind "Kustomization" in version "kustomize.config.k8s.io/v1beta1"` | Ensure the kustomization.yaml file exists in the remote repository and the ref parameter points to a valid git tag or branch. |
    | `error: timed out waiting for the condition` | Check pod events with `kubectl describe pod -n awx` and verify sufficient cluster resources; the rollout may be blocked by image pull errors or resource constraints. |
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
