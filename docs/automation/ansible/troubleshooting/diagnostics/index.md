---
tags:
  - ansible
  - troubleshooting
search:
  boost: 1.5
description: "Find the cause of an Ansible problem step by step: settings, inventory, connection, sudo, variables, and logs of Ansible Automation Platform."
---
# Ansible — Diagnostics

<div class="kb-summary">
Find the cause step by step, from the settings to the task.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: down
a: "1. Which Ansible\nand which settings?"
b: "2. Which servers?"
c: "3. Can it connect?"
d: "4. Can it become root?"
e: "5. Which task\nand which value?"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** the control node, as the **same user** that runs the playbook
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory
- **Output can have secrets in it**, above all with `-vvv` and `--diff`. Keep it private
- **A test in your own session can look better than the real run.** A pipeline has another user, another key and another folder

## 1. Which Ansible, Which Settings?

```bash
type -a ansible
ansible --version
ansible-config dump --only-changed
```

Look at `config file`. If it says `None`, or shows another file, you're in the wrong folder. Ansible takes the **first** one that it finds:

1. The file in `ANSIBLE_CONFIG`
2. `ansible.cfg` in the current folder. **It's ignored if everybody can write to this folder**
3. `~/.ansible.cfg`
4. `/etc/ansible/ansible.cfg`

## 2. Which Servers?

```bash
ansible-inventory -i inventory/prod --graph
ansible-playbook playbooks/site.yml -i inventory/prod --list-hosts
```

A message such as `Unable to parse … as an inventory source` means that Ansible couldn't read the file. It then goes on **with no servers, and ends with code 0**.

## 3. Can It Connect?

```bash
ansible <server> -i inventory/prod -m ansible.builtin.ping -vvv
```

The line with `SSH: EXEC` shows the exact command: user, port and key. Try this command by hand.

| Result | Go to |
|---|---|
| `UNREACHABLE` | [Connection problems](../common-issues/index.md#unreachable) |
| `The module interpreter … was not found` | Install Python on the server, or set `ansible_python_interpreter` |
| `pong` | Step 4 |

## 4. Can It Become Root?

```bash
ansible <server> -i inventory/prod -b --ask-become-pass -m ansible.builtin.command -a "id -un"
```

The answer must be `root`.

## 5. Which Task, Which Value?

```bash
ansible-playbook playbooks/site.yml -i inventory/prod --limit <server> --list-tasks
ansible-playbook playbooks/site.yml -i inventory/prod --limit <server> --check --diff -v
```

Read the **first** error. The later ones often come from it. Newer versions also show the file and the line.

To see a value during the run, add a task for a short time:

```yaml
- name: What is the value?
  ansible.builtin.debug:
    msg: "{{ web_port }} has the type {{ web_port | type_debug }}"
```

With `strategy: debug` in the play, Ansible stops at the error, and you can look at values there. Type `p task_vars['web_port']`, and `q` to leave.

## Which Servers Had a Problem?

Read the summary at the end. It has one line for each server:

```text
web01 : ok=12  changed=2  unreachable=0  failed=0  skipped=3  rescued=0  ignored=1
```

- `ignored` above 0: a task failed, and somebody chose to go on. Look at which one
- `rescued` above 0: something failed, and the `rescue` part ran
- **Is a server missing?** Then it wasn't in the inventory or in the pattern

## Ansible Automation Platform

First open the job. The output and the tab **Details** show most problems.

| The job | Look at |
|---|---|
| Stays *pending* | Is there free capacity under **Automation Execution > Infrastructure > Instances**? Does the same job already run? |
| Stays *waiting* | Can the controller reach the execution node on port 27199? |
| Fails at once with an image error | Can the node reach the registry? Is the credential for it right? |
| *Error*, without output | The logs below |
| Works by hand, but not here | Other version, other collections: it's another execution environment |

In containers, as the user who installed the platform:

```bash
podman ps --all --format "{{.Names}} {{.Status}}"
journalctl CONTAINER_NAME=automation-controller-task --since "1 hour ago"
journalctl CONTAINER_NAME=automation-gateway --since "1 hour ago"
journalctl CONTAINER_NAME=receptor --since "1 hour ago"
systemctl --user status automation-controller-task
```

On OpenShift:

```bash
oc get pods -n <namespace>
oc logs -n <namespace> <pod> --all-containers --since=1h
oc get events -n <namespace> --sort-by=.lastTimestamp
```

## See also

- [Common Issues](../common-issues/index.md)
- [Known Issues](../known-issues.md)
- [What to collect for support](../escalation/index.md#what-to-collect)
