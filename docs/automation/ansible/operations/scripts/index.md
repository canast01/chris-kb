---
tags:
  - ansible
  - operations
description: "Tested playbooks and scripts for Ansible: check all servers, rolling update that really stops, find open secrets, and check servers after a change."
---
# Ansible — Scripts

<div class="kb-summary">
Four small tools. We tested each one with a good result and with a bad one.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
b: "Before\ncheck-servers\nfind-plain-secrets"
d: "Change\nrolling-update"
a: "After\npost-change"
b -> d -> a
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** the control node, in the project folder
- **Changes:** `rolling-update.yml` changes servers. The other three only read
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory

!!! danger "Did you use the old scripts from this page?"
    We removed them. Two of them could give a **false OK**:

    - The old **inventory check** couldn't report a server that didn't answer. It also left out problems with packages, time and DNS
    - The old **validation script** said "4 PASS, 0 FAIL" in a test, although SSH didn't run on one server. If you used it to approve a change, check the servers again

    The old **password script** could put the old password back in the file after the database had the new one, and it gave the password to a command. Use [this way](../procedures/index.md#change-a-password-in-an-app).

## Check All Servers

`check-servers.yml` only reads. It fails if a server is missing, doesn't answer, or has a full disk.

```yaml
# check-servers.yml: read only. Fails if one server does not answer or a check is bad.
- name: Is the list of servers right?
  hosts: localhost
  connection: local
  gather_facts: false
  tasks:
    - name: Compare the inventory with your own number
      ansible.builtin.assert:
        that: found | int == expected_hosts | int
        fail_msg: "Expected {{ expected_hosts }} servers, the inventory has {{ found }}"
      vars:
        found: "{{ query('ansible.builtin.inventory_hostnames', target | default('all')) | length }}"

- name: Check every server
  hosts: "{{ target | default('all') }}"
  gather_facts: false
  ignore_unreachable: true
  tasks:
    - name: Can Ansible sign in and run Python?
      ansible.builtin.ping:
      register: signin
      ignore_errors: true

    - name: How full is the root disk?
      ansible.builtin.command: df -P /
      register: disk
      changed_when: false
      ignore_errors: true

    - name: Show the result, and fail if something is wrong
      ansible.builtin.assert:
        that:
          - ansible_play_hosts_all | length == expected_hosts | int
          - bad | length == 0
        fail_msg: "Expected {{ expected_hosts }}, found {{ ansible_play_hosts_all | length }}. Problems: {{ bad | join(', ') or 'none' }}"
        success_msg: "All {{ ansible_play_hosts_all | length }} servers are fine"
      vars:
        limit: "{{ max_disk | default(85) | int }}"
        bad: >-
          {%- set out = [] -%}
          {%- for h in ansible_play_hosts_all -%}
          {%-   set s = hostvars[h].signin | default({}) -%}
          {%-   set d = hostvars[h].disk | default({}) -%}
          {%-   if s.ping | default('') != 'pong' -%}
          {%-     set _ = out.append(h ~ ' (no answer)') -%}
          {%-   elif d.rc | default(1) != 0 -%}
          {%-     set _ = out.append(h ~ ' (disk check failed)') -%}
          {%-   elif d.stdout_lines[-1].split()[4] | replace('%', '') | int > limit | int -%}
          {%-     set _ = out.append(h ~ ' (disk ' ~ d.stdout_lines[-1].split()[4] ~ ')') -%}
          {%-   endif -%}
          {%- endfor -%}
          {{ out }}
      run_once: true
      delegate_to: localhost
```

```bash
ansible-playbook check-servers.yml -i inventory/prod -e expected_hosts=<number>
ansible-playbook check-servers.yml -i inventory/prod -e expected_hosts=<number> -e target=web -e max_disk=90
```

- **Take the number from your own list**, not from the inventory
- It's for Linux and macOS, and checks only the disk `/`

| Tested with | Result |
|---|---|
| Two good servers | `All 2 servers are fine`, code 0 |
| One server that doesn't answer, first or last | `web2 (no answer)`, code 2 |
| No server answers | Both are in the list, code 2 |
| A group that doesn't exist, or no inventory file | `Expected 2 servers, the inventory has 0`, code 2 |
| A disk above the limit | `web1 (disk 10%)` with limit 0, code 2 |

## Rolling Update

`rolling-update.yml` **changes servers.** It updates one server, then 25% at a time. It stops at the first problem.

```yaml
# rolling-update.yml: one server first, then a few at a time. Stops at the first problem.
- name: Update the app, a few servers at a time
  hosts: "{{ target }}"
  become: true
  serial: [1, "25%"]
  max_fail_percentage: 0
  gather_facts: false
  pre_tasks:
    - name: Remember which servers are in this group
      ansible.builtin.set_fact:
        group_now: "{{ ansible_play_batch }}"

    - name: Stop if a value is missing
      ansible.builtin.assert:
        that:
          - app_package is defined
          - app_version is defined
          - app_service is defined
          - health_url is defined
        fail_msg: "Give app_package, app_version, app_service and health_url"

  tasks:
    - name: Install the version
      ansible.builtin.dnf:
        name: "{{ app_package }}-{{ app_version }}"
        state: present
        allow_downgrade: true
      notify: Restart the app

    - name: Restart now, not at the end
      ansible.builtin.meta: flush_handlers

    - name: Wait until the app answers
      ansible.builtin.uri:
        url: "{{ health_url }}"
        status_code: 200
      register: health
      until: health.status == 200
      retries: 12
      delay: 5

    - name: Stop if a server of this group was lost
      ansible.builtin.assert:
        that: lost | length == 0
        fail_msg: "Stopped. No answer from {{ lost | join(', ') }}"
      vars:
        lost: "{{ group_now | difference(ansible_play_batch) }}"

  handlers:
    - name: Restart the app
      ansible.builtin.systemd_service:
        name: "{{ app_service }}"
        state: restarted
```

```bash
ansible-playbook rolling-update.yml -i inventory/test --ask-become-pass \
  -e target=web -e app_package=myapp -e app_version=2.3.1 \
  -e app_service=myapp -e health_url=http://localhost:8080/health
```

- **`group_now` is the important part.** Without it, Ansible goes on to the next servers when one becomes unreachable, also with `any_errors_fatal`
- `health_url` is read **on each server**. Choose a page that shows if the app really works, not only if it runs
- With a load balancer, take the server out before the update and put it back after the health check. Use the module for your load balancer. **Don't ignore errors there**
- To go back, run it again with the old version

We tested the order and the stops with eight made-up servers. The installation itself was replaced with a harmless command:

| Tested with | Result |
|---|---|
| All good | 8 of 8 servers |
| The app on the third server doesn't answer | Stops. Servers 4 to 8 aren't touched |
| The third server becomes unreachable during the update | Stops. Servers 4 to 8 aren't touched |
| The first server is bad | Stops after one server |
| A value is missing | Stops before the first change |

## Find Secrets That Are Not Encrypted

`find-plain-secrets.sh` only reads. It looks at files with `vault` or `secret` in the name. It shows only names, never the content.

```bash
#!/usr/bin/env bash
# find-plain-secrets.sh: read only. Lists vault files that are NOT encrypted.
# It shows file names, never the content. Exit: 0 = fine, 1 = found one, 2 = could not check.
set -u
dir="${1:?Usage: find-plain-secrets.sh <project folder>}"
[ -d "$dir" ] || { echo "Not a folder: $dir"; exit 2; }
list=$(find "$dir" -name .git -prune -o -type f \( -name '*vault*.yml' -o -name '*vault*.yaml' \
        -o -name '*secret*.yml' -o -name '*secret*.yaml' \) -print) || { echo "Could not read every folder"; exit 2; }
[ -n "$list" ] || { echo "No files with 'vault' or 'secret' in the name. Is this the right folder?"; exit 2; }
total=0; bad=0
while IFS= read -r f; do
  total=$((total + 1))
  first=$(head -n 1 "$f") || { echo "CANNOT READ  $f"; exit 2; }
  case "$first" in
    '$ANSIBLE_VAULT;'*) ;;
    *) echo "NOT ENCRYPTED  $f"; bad=$((bad + 1)) ;;
  esac
done <<< "$list"
echo "$total files checked, $bad not encrypted"
[ "$bad" -eq 0 ]
```

```bash
chmod +x find-plain-secrets.sh
./find-plain-secrets.sh inventory
```

Codes: 0 = all encrypted, 1 = found an open file, 2 = couldn't check. **It can't find a password in a file with another name.** For that, use a secret scanner such as `gitleaks`.

## Check Servers After a Change

`post-change.sh` only reads. It checks that SSH and systemd are fine on the exact number of servers that you expect.

```bash
#!/bin/bash
# Read-only checks. Set the inventory file and the exact number of servers you expect.
inventory="${INVENTORY_FILE:?Set INVENTORY_FILE}"
expected="${EXPECTED_HOSTS:?Set EXPECTED_HOSTS to your approved server count}"
failed=0

[[ "$expected" =~ ^[1-9][0-9]*$ ]] || { echo "CHECK FAILED: EXPECTED_HOSTS must be a whole number above 0"; exit 2; }
if ! list=$(ansible all -i "$inventory" --list-hosts); then
  echo "CHECK FAILED: couldn't read the inventory"; exit 2
fi
count=$(sed -n 's/^ *hosts (\([0-9][0-9]*\)):.*/\1/p' <<< "$list")
if [[ "$count" != "$expected" ]]; then
  echo "CHECK FAILED: expected $expected servers, found ${count:-none}"; exit 2
fi

run_check() {
  local label="$1"; shift
  if ansible all -i "$inventory" -m command -a "$*"; then
    echo "[OK] $label"
  else
    echo "[CHECK FAILED] $label"; failed=1
  fi
}

run_check "sshd is active" systemctl is-active sshd
run_check "systemd reports a running system" systemctl is-system-running

if [[ "$failed" -ne 0 ]]; then
  echo "CHECKS FAILED: review every server above."; exit 1
fi
echo "All commands worked on $count servers. Check the apps separately."
```

```bash
INVENTORY_FILE=inventory/prod EXPECTED_HOSTS=<number> bash post-change.sh
```

- Change `sshd` if your servers use another name, for example `ssh` on Ubuntu
- `is-system-running` also fails if a server is still starting, or if an old service failed. **Find out why** before you go on
- We tested it with real Ansible, but with a made-up `systemctl`. It doesn't show if your app works

## Run Ansible From Windows

Ansible doesn't run on Windows itself. Use WSL. Keep the project **inside** the Linux part, such as `~/project`, not under `/mnt/c`. There, everybody can write to the folder, and Ansible ignores `ansible.cfg`.

```powershell
wsl -d <distribution> --cd ~/project -- bash -lc "ansible-playbook playbooks/site.yml -i inventory/test --check"
$LASTEXITCODE
```

This command wasn't tested.

## See also

- [Health Checks](../health-checks/index.md)
- [Procedures](../procedures/index.md)
