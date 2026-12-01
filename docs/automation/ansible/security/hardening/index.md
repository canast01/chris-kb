---
tags:
  - ansible
  - security
---
# Ansible — Hardening


!!! danger "Commands that could lock people out removed"
    The old block made security, service, SSH and firewall changes all at once. It turned off SSH password sign-ins and limited who could use SSH, **without first testing an allowed key**. We also haven't confirmed that its default firewall command works with `--permanent`. **If someone used it, keep every working session open, even if sign-ins still work.** Contact the server and security teams, and check approved console access. From a **separate** session, test an allowed account, emergency access and important services. **Don't restart SSH or the system, turn off the firewall, or keep changing settings.** Keep the logs. If people or services have lost access, treat it as an outage. This is general safety guidance. It wasn't checked against a vendor guide.

```bash
# View or check only. Some commands only work on certain Linux versions
sudo sshd -t
sudo sshd -T
sudo firewall-cmd --get-active-zones
sudo firewall-cmd --list-all
sudo ufw status verbose
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**To make SSH safer without locking people out:**

1. List everyone and everything that signs in, including automation, backups and emergency accounts. Keep the security requirements, and have a tested plan for undoing the change.
2. Keep a session open and test approved console access. **Change sign-in settings and firewall rules separately.**
3. Set up and test each approved key and group from a **separate** session, with existing access still working.
4. Get approval and change one test server first. Check the settings before you reload SSH. **Settings with no errors can still lock people out.**
5. After the change, open **new** sessions for each allowed account. Make sure blocked accounts can't sign in. Test automation, backups and emergency access before changing another server.
6. If anything fails, keep the working session open and use only the tested plan. **Don't leave weaker security in place without the security team's approval.**

**To change a firewall safely:**

1. List every needed connection with its owner. Include admin access, DNS, time, monitoring, backups and apps. Check IPv4 **and** IPv6.
2. Check which zone or profile each network connection uses, and find every existing rule. Save the settings.
3. Keep a session open, and test approved console access and the plan for undoing the change.
4. Get approval. On a test server, add the exact access rules **before** you block anything. Check that the rules are active, and test them from a **new** session.
5. Make the block rule a separate, approved change. Test access that should work **and** access that should be blocked. **Don't open SSH or remote desktop to every network.**
6. If anything is wrong, stop and use only the tested plan. Check that the rules are still right after the next approved restart.

**Test each playbook on a server that isn't in use.** Review every change it could make before running it. Keep the control server and emergency access working.

```bash
# Restrict AWX ingress — only allow from known CIDRs
# Kubernetes NetworkPolicy example
cat <<EOF | kubectl apply -f -
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: awx-ingress-restrict
  namespace: awx
spec:
  podSelector:
    matchLabels:
      app.kubernetes.io/name: awx-web
  policyTypes:
    - Ingress
  ingress:
    - from:
        - ipBlock:
            cidr: 10.0.0.0/8    # internal only
      ports:
        - protocol: TCP
          port: 8052
EOF
```

```text title="Expected output"
networkpolicy.networking.k8s.io/awx-ingress-restrict created
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: unable to recognize "STDIN": no matches for kind "NetworkPolicy" in version "networking.k8s.io/v1"` | Verify the Kubernetes cluster version supports networking.k8s.io/v1 (1.16+); use `kubectl api-resources | grep networkpolicies` to confirm availability. |
    | `Error from server (Forbidden): networkpolicies.networking.k8s.io is forbidden: User "system:serviceaccount:default:deployer" cannot create resource "networkpolicies"` | Grant the service account cluster-admin or network-admin RBAC role with `kubectl create clusterrolebinding awx-netpol-admin --clusterrole=admin --serviceaccount=awx:default`. |
```bash
# Force TLS 1.2+ on AWX web service
# /etc/tower/conf.d/tls.py
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 63072000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
```
```yaml
# AWX Settings → System
# Jobs run in execution-environment containers; only paths listed here are exposed
AWX_ISOLATION_SHOW_PATHS: []      # "Paths to expose to isolated jobs" — keep empty

SESSION_COOKIE_AGE: 1800          # 30 min session timeout
OAUTH2_PROVIDER:
  ACCESS_TOKEN_EXPIRE_SECONDS: 31536000
  REFRESH_TOKEN_EXPIRE_SECONDS: 2628000
```
```yaml
# AWX job template — always assign an EE
execution_environment: "Default EE"   # or custom validated EE

# Build minimal custom EE
# execution-environment.yml
---
version: 3
images:
  base_image:
    name: registry.redhat.io/ansible-automation-platform-25/ee-minimal-rhel9:latest
options:
  package_manager_path: /usr/bin/microdnf   # ee-minimal uses microdnf

dependencies:
  galaxy:
    collections:
      - name: community.vmware
        version: ">=4.3.0"
  python:
    - PyVmomi==8.0.2

additional_build_steps:
  append_final:
    - RUN pip install --no-cache-dir hvac  # HashiCorp Vault client
```
```bash
# /etc/sudoers.d/ansible — restrict to required commands only
ansible ALL=(root) NOPASSWD: \
  /usr/bin/dnf update -y, \
  /usr/bin/dnf install -y *, \
  /usr/bin/systemctl start *, \
  /usr/bin/systemctl stop *, \
  /usr/bin/systemctl restart *, \
  /usr/bin/systemctl reload *

# Disable requiretty for ansible (needed for pipelining)
Defaults:ansible !requiretty
```

```text title="Expected output"
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `sudoers:1: syntax error near line 1` | Remove the comment line; sudoers files cannot contain comments before the first rule, place comments after the first valid entry or use a separate documentation file. |
    | `sudo: parse error in /etc/sudoers.d/ansible near line 3` | Use `visudo -f /etc/sudoers.d/ansible` to validate syntax; the wildcard `*` in dnf install requires quoting as `/usr/bin/dnf install -y \*` or replace with specific package names. |
    | `ansible: sorry, you must have a tty to run sudo` | Ensure the `Defaults:ansible !requiretty` line is present and the file is validated with `visudo -f /etc/sudoers.d/ansible` before deployment. |
```bash
# Restrict by source IP using authorized_keys options
# /home/ansible/.ssh/authorized_keys
from="10.0.50.10",no-agent-forwarding,no-X11-forwarding,no-port-forwarding ssh-ed25519 AAAA... ansible-control@prod
```
```yaml
# Enforce no_log on all credential-touching tasks
- name: Configure application secrets
  ansible.builtin.template:
    src: app-secrets.conf.j2
    dest: /etc/app/secrets.conf
    owner: app
    group: app
    mode: '0600'
  no_log: true

# Validate no plaintext secrets in playbook output
# Add to CI pipeline
- name: Scan for leaked secrets in job output
  ansible.builtin.command:
    cmd: grep -r "password\|secret\|token" /var/log/ansible/
  register: secret_scan
  failed_when: secret_scan.rc == 0
  changed_when: false
```
```yaml
# Run OpenSCAP scan as part of Ansible playbook (profile "cis" = CIS RHEL 9 Level 2 - Server)
- name: Run CIS benchmark scan
  ansible.builtin.command:
    cmd: >
      oscap xccdf eval
      --profile xccdf_org.ssgproject.content_profile_cis
      --results /tmp/oscap-results.xml
      --report /tmp/oscap-report.html
      /usr/share/xml/scap/ssg/content/ssg-rhel9-ds.xml
  register: oscap_result
  failed_when: oscap_result.rc not in [0, 2]
  changed_when: false

- name: Fetch report
  ansible.builtin.fetch:
    src: /tmp/oscap-report.html
    dest: "reports/{{ inventory_hostname }}-cis-{{ ansible_date_time.date }}.html"
    flat: true
```

```d2
direction: down

network_controls: "Network Controls" {shape: rectangle}
os_hardening: "OS Hardening" {shape: rectangle}
application_security: "Application Security" {shape: rectangle}
audit_monitoring: "Audit & Monitoring" {shape: rectangle}

network_controls -> os_hardening: hardens
os_hardening -> application_security: hardens
application_security -> audit_monitoring: hardens
```

## Before you begin

- **Access:** SSH key or service account with sudo on managed hosts; Ansible control node
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [Ansible — Authentication](../authentication/)
- [Ansible — Access Control](../access-control/)
- [Ansible — Encryption](../encryption/)
