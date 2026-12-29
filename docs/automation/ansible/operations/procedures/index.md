---
tags:
  - ansible
  - operations
description: "Step-by-step tasks with Ansible: safe production runs, adding servers, patching, passwords, new collections, schedules and rollback."
---
# Ansible — Procedures

<div class="kb-summary">
The tasks that come up most, step by step.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
l: "Which servers?\n--list-hosts"
c: "What changes?\n--check --diff"
o: "One server\n--limit"
a: "The rest"
v: "Check"
l -> c -> o -> a -> v
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** the control node, in the project folder
- **Changes:** **most tasks here change servers.** Run them on test first, and get approval for production
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory

## Run a Playbook in Production

1. Get the approved code, and make sure that nothing else is in the folder:

    ```bash
    git switch main
    git pull --ff-only
    git status --short
    ```

2. Look at the list of servers. **Is the number right?**

    ```bash
    ansible-playbook playbooks/site.yml -i inventory/prod --list-hosts
    ```

3. See what would change, on one server:

    ```bash
    ansible-playbook playbooks/site.yml -i inventory/prod --limit <one_server> --check --diff
    ```

4. Run it on this server. Test the app
5. Run it on the rest. For a risky change, use the [rolling update](../scripts/index.md#rolling-update)
6. Look at the summary: `failed=0` and `unreachable=0` for **every** server, and every server is in the list

## Add a Server

1. [Check its host key](../../deploy/index.md#3-check-the-host-keys)
2. Create the Ansible account with the key and the sudo rule. Your server template should do this
3. Add the server to the right group in the inventory
4. Test, then run your main playbook only for this server:

    ```bash
    ansible <new_server> -i inventory/prod -m ansible.builtin.ping
    ansible-playbook playbooks/site.yml -i inventory/prod --limit <new_server>
    ```

5. Raise the number of servers in your [health check](../health-checks/index.md)

## Remove a Server

1. Take the server out of the load balancer, monitoring and backup
2. Remove the Ansible key from the server, **while Ansible can still reach it**
3. Delete it from the inventory, and look for its name in `host_vars`
4. Lower the number of servers in the health check

## Install Updates and Restart

```yaml
- name: Update Linux, a few servers at a time
  hosts: "{{ target }}"
  become: true
  serial: [1, "25%"]
  max_fail_percentage: 0
  tasks:
    - name: Remember which servers are in this group
      ansible.builtin.set_fact:
        group_now: "{{ ansible_play_batch }}"

    - name: Install all updates
      ansible.builtin.dnf:
        name: "*"
        state: latest

    - name: Is a restart needed?
      ansible.builtin.command: dnf needs-restarting -r
      register: restart
      changed_when: false
      failed_when: restart.rc not in [0, 1]

    - name: Restart, and wait
      ansible.builtin.reboot:
        reboot_timeout: 900
      when: restart.rc == 1

    - name: Stop if a server of this group was lost
      ansible.builtin.assert:
        that: lost | length == 0
        fail_msg: "Stopped. No answer from {{ lost | join(', ') }}"
      vars:
        lost: "{{ group_now | difference(ansible_play_batch) }}"
```

- `dnf needs-restarting` comes with the package `dnf-plugins-core`. Code 1 means that a restart is needed
- Make a snapshot or a backup first. Add a test of your app before the last task
- For servers that work together, such as a cluster, use the update steps of that product

## Change a Password in an App

**The order matters.** A script that changes the file first and the database second can leave the app with a wrong password. We removed such a script.

The safe way uses **two accounts**, for example `app_a` and `app_b`:

1. The app uses `app_a`. Give `app_b` a new password in the database
2. Test the sign-in with `app_b`
3. Put `app_b` and its password in the vault, and commit
4. Roll it out with the [rolling update](../scripts/index.md#rolling-update), one server first
5. When all servers use `app_b`, change the password of `app_a`

If something goes wrong, `app_a` still works. The next time, change the roles.

With only one account, the app stops for a short time. Plan this, change the database first, and keep the old password in the secret manager until the app works.

## Go Back After a Bad Change

Ansible has **no undo**. A playbook only makes the state that's written in it.

| What changed | How to go back |
|---|---|
| A file from Git | `git revert <commit>`, review, run again |
| A package | Install the old version, with `allow_downgrade: true` |
| A line in a file, with `backup: true` | Copy the backup file back. It's next to the original |
| Deleted data | From the backup |

A `git revert` doesn't delete a file that the bad version made. Add a task with `state: absent` for it.

## Start a Job at a Fixed Time

In the platform, use a *schedule*. On the command line, use a systemd timer or cron, with a **lock** so that two runs can't overlap:

```text
15 2 * * * flock -n /srv/ansible/site.lock /home/ansible/.local/bin/ansible-playbook -i /srv/ansible/inventory/prod /srv/ansible/playbooks/site.yml >> /var/log/ansible/site.log 2>&1
```

Cron uses only a short `PATH`, so write the full path of `ansible-playbook`. **Watch the result**: a job that never starts doesn't send an error.

## Move a Task Into a Role

1. Make the folders: `ansible-galaxy role init --init-path roles <name>`
2. Move the tasks. Put values that others may change in `defaults/main.yml`
3. Start names with the name of the role, such as `web_port`
4. Run the old and the new version with `--check` on test. Both should show `changed=0`

## Verify

- [ ] The summary has every server, with `failed=0` and `unreachable=0`
- [ ] A second run shows `changed=0`
- [ ] The app works. **Ansible can't know that by itself**
- [ ] The change is in Git, and the ticket is closed

## See also

- [Scripts](../scripts/index.md)
- [CLI Reference](../cli-reference/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
