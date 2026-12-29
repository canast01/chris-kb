---
tags:
  - ansible
  - security
description: "Who can change what with Ansible: the service account, sudo, Git, the control node, and roles in Ansible Automation Platform."
---
# Ansible — Access Control

<div class="kb-summary">
Who may run what, and why the Ansible account is as powerful as root.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
g: "Git\nwho may change playbooks"
c: "Control node or platform\nwho may start them"
a: "Ansible account\nroot on the servers"
s: "Servers"
g -> c -> a -> s
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** the control node, and root on one test server
- **Changes:** a mistake in sudo settings can lock you out. Keep a second root session open
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory

## The Account on the Servers

**If Ansible can use `sudo`, treat its key like the root password.** Whoever has the key, or can change the playbooks, can do everything.

!!! warning "A short list of allowed commands doesn't work"
    Ansible copies a small program to the server and runs it with `sudo`. The file name is different each time. A sudo rule that allows only `dnf` or `systemctl` blocks Ansible's modules. It also protects less than it seems: with `dnf` or an editor, a person can become root. Ansible says it clearly: [you cannot limit privilege escalation to certain commands](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_privilege_escalation.html).

Protect the account in other ways:

| Rule | How |
|---|---|
| One account only for Ansible | No person uses it to sign in |
| Sign in only with a key or a certificate | No password for SSH |
| Only from the control node | `from="<control_node_ip>"` before the key in `authorized_keys` |
| Different keys for test and production | A stolen test key doesn't open production |
| Write down what it does | Send the sudo log to your log server |

## The sudo Rule

With a password, which Ansible asks for (`--ask-become-pass`) or reads from a vault:

```text
ansible ALL=(ALL) ALL
```

With `NOPASSWD: ALL`, the key alone is enough to become root. Many teams need this for automation. If you do, protect the key even better.

```bash
sudo visudo -cf <new_rule_file>
sudo -l -U ansible
```

Check the file with `visudo -cf` **before** you copy it to `/etc/sudoers.d/`. In a playbook, use `validate`:

```yaml
- name: Install the sudo rule
  ansible.builtin.copy:
    src: ansible.sudoers
    dest: /etc/sudoers.d/ansible
    owner: root
    group: root
    mode: "0440"
    validate: /usr/sbin/visudo -cf %s
  become: true
```

## The Project in Git

Whoever changes a playbook gets root on your servers with the next run. So:

- Protect the `main` branch, and ask for a review by a second person
- Run production only from `main`
- Look at new collections and roles before you use them. They're code from other people

## The Control Node

- Only a few people should sign in there
- Nobody else should be able to read the key, the vault password file or the project. Check with `ls -l`
- **Don't run Ansible in a folder that everybody can write to**, such as `/tmp`

## Ansible Automation Platform

The platform lets people start a job **without** seeing the key or the password. This is its biggest advantage for security.

| You want | Do this |
|---|---|
| A person can only start one job | Give a role to *execute* on that job template, nothing more |
| A person can see everything, but change nothing | Make the person an *auditor* |
| Teams don't see each other's work | One *organization* for each team |
| A second person must agree | An *approval* step in a workflow |
| Fewer accounts to manage | Give roles to **teams**, and connect them to your directory |

- **Keep the number of administrators small.** Look at the list every three months
- With *Prompt on launch* for variables, the person who starts the job can change **any** variable, because `-e` always wins. Use a *survey* with fixed choices

## Verify

- [ ] The Ansible key works only from the control node
- [ ] A test user in the platform can start the job, but not see or change the credential
- [ ] Nobody can push to `main` without a review

## See also

- [Authentication](../authentication/index.md)
- [Hardening](../hardening/index.md)
- [Encryption](../encryption/index.md)
