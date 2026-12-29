---
tags:
  - ansible
  - architecture
description: "How Ansible works: control node, inventory, playbooks, modules, variable order, facts, exit codes, and what happens when a server fails."
---
# Ansible — How It Works

<div class="kb-summary">
What happens when you run a playbook, and which variable wins.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
c: "Control node\nAnsible is installed here"
i: "Inventory\nthe list of servers"
p: "Playbook\nwhat to do"
l: "Linux server\nSSH and Python"
w: "Windows server\nWinRM or SSH"
i -> c
p -> c
c -> l: "sends a small program"
c -> w: "sends a small program"
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- You need to know what SSH and YAML are
- Nothing on this page changes anything

## The Parts

| Part | What it is |
|---|---|
| **Control node** | The computer where Ansible is installed. Linux, macOS, or Windows with WSL |
| **Managed node** | A server that Ansible changes. It needs **no agent**. Linux needs SSH and Python, Windows needs PowerShell |
| **Inventory** | The list of servers, in groups. A file, or a plugin that asks vCenter or a cloud |
| **Playbook** | A YAML file with one or more *plays*. A play says: do these tasks on this group |
| **Module** | A ready-made tool for one job, such as `ansible.builtin.dnf` |
| **Role** | A folder with tasks, templates and defaults that you can use again |
| **Collection** | A package of modules and roles, with a name such as `community.general` |

## What Happens in a Run

1. Ansible reads the inventory and the playbook
2. It collects *facts* about each server, such as the Linux version
3. For each task, it copies a small program to the server, runs it, reads the answer, and deletes it
4. It runs one task on **all** servers of the play, then the next task. By default, it works on **5 servers at a time** (`forks`)
5. At the end of the play, it runs the *handlers*: tasks that run only if something changed, such as a restart

A good task changes something only when it's needed. Run the playbook a second time: it should show `changed=0`.

## Which Variable Wins

From weak to strong, with the ones that you meet most:

1. Role `defaults/`
2. Inventory: `group_vars/all`, then other groups, then `host_vars`
3. Facts
4. `vars` in the play, then `vars_files`
5. Role `vars/`
6. `vars` on a block, then on a task
7. `include_vars`
8. `set_fact` and `register`
9. **`-e` on the command line. It always wins**

The full list has [22 levels](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_variables.html). To avoid surprises, set each variable in **one** place.

## When a Server Fails

| Result | What it means | What Ansible does |
|---|---|---|
| `failed` | The task ran, and it didn't work | Stops for this server. The others go on |
| `unreachable` | No connection | Drops this server. The others go on |
| `rescued` | It failed, and your `rescue` part handled it | Goes on |
| `ignored` | It failed, and `ignore_errors` is set | Goes on |

!!! warning "An unreachable server doesn't stop a rolling update"
    In our test with `serial`, both `max_fail_percentage: 0` and `any_errors_fatal: true` let the update **go on to the next group** when a server became unreachable. This matters if the update itself broke the server. Our [rolling update](../../operations/scripts/index.md#rolling-update) has an extra check for this.

## Exit Codes

| Code | Meaning |
|---|---|
| 0 | No task failed. **Also when no server matched** |
| 2 | A task failed on at least one server |
| 4 | A server was unreachable, or the playbook couldn't be read |

**Code 0 doesn't prove that something ran.** With an empty group, or a wrong inventory path, Ansible shows only a warning, and ends with 0 (tested). A pipeline is then green. Check the number of servers with [this playbook](../../operations/scripts/index.md#check-all-servers).

## Facts

Write `ansible_facts['distribution']`, not `ansible_distribution`. The short form gives a warning now, and ansible-core 2.24 will remove it.

## See also

- [Design Standards](../design-standards/index.md)
- [Ports](../ports.md)
- [Integrations](../integrations/index.md)
