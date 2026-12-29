---
tags:
  - ansible
  - troubleshooting
search:
  boost: 1.5
description: "Fix common Ansible problems: unreachable servers, sudo, variables, handlers, slow runs, vault, Windows, and jobs that never start."
---
# Ansible — Common Issues

<div class="kb-summary">
Find your problem, and fix the cause.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: down
s: "What do you see?"
u: "UNREACHABLE\nconnection"
f: "FAILED\ntask, sudo, variable"
g: "Green, but\nnothing changed"
s -> u
s -> f
s -> g
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** the control node, in the project folder
- **Changes:** the checks only read. A fix can change servers: try it on one server
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory

## UNREACHABLE

Ansible couldn't connect. Try the same thing without Ansible, **from the control node and with the same user**:

```bash
nc -vz -w 5 <server> 22
ssh -i <key> <user>@<server> true
```

| Message | Cause | Fix |
|---|---|---|
| `Connection refused` | SSH doesn't run, or another port | Start SSH on the console, or set `ansible_port` |
| `Connection timed out` | Firewall, wrong address, server is off | Check the [ports](../../architecture/ports.md) |
| `Permission denied (publickey)` | Wrong key or user, or wrong rights on the files | On the server: `~/.ssh` needs mode `700`, `authorized_keys` needs `600` |
| `Host key verification failed` | New or changed host key | See below |
| `Could not resolve hostname` | DNS, or a typing mistake | `ansible-inventory -i inventory/prod --graph` |

!!! warning "Host key verification failed"
    **Don't turn off the check.** Was the server really installed again? Compare the key on its console with `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub`. If it's right, run `ssh-keygen -R <server>`, connect once, and compare again. If nobody changed the server, **tell the security team**.

## Sudo

| Message | Fix |
|---|---|
| `sudo: a password is required` | Add `--ask-become-pass`, or give the password from a vault |
| `Incorrect sudo password` | Check the password. Too many tries can lock the account |
| `... is not in the sudoers file` | The account has no sudo rule. See [Access Control](../../security/access-control/index.md) |
| `Failed to set permissions on the temporary files` | You change from one normal user to another. Install the package `acl` on the server |

## Variables

**`'<name>' is undefined`:** where do you set it, and is the server in this group?

```bash
ansible-inventory -i inventory/prod --graph
ansible <server> -i inventory/prod -m ansible.builtin.debug -a "var=<name>"
```

**The value is wrong:** another place wins. See [which variable wins](../../architecture/how-it-works/index.md#which-variable-wins). Look for all places with `grep -rn '<name>' inventory roles playbooks`.

**`Recursive loop detected`:** a variable uses itself, such as `app_version: "{{ app_version }}"`. Delete that line.

**`Conditionals must have a boolean result`:** since 2.19, `when: name` works only for true or false. Write `when: name | length > 0`, or `when: name | bool`.

## It's Green, but Nothing Changed

1. Look for `no hosts matched` or `Could not match supplied host pattern`. Ansible ends with code 0
2. Is the tag right? With a tag that doesn't exist, no task runs, and the code is 0 too
3. Look for `skipping`: a `when` was false

## A Task Changes Something Every Time

- `command` and `shell` always say `changed`. For a command that only reads, add `changed_when: false`
- A template with a date or a random value is different each time
- Two tasks change the same line, one after the other

## A Handler Didn't Run

Handlers run only after a change, and at the end of the play. If a task failed before that, they don't run, **and the next run sees no change**. The service then still uses the old settings. Restart it by hand, and add `meta: flush_handlers` after the change.

## It's Slow

| Do this | Effect |
|---|---|
| `gather_facts: false`, if you don't use facts | Saves some seconds for each server |
| `forks = 20` | More servers at once. Watch the memory of the control node |
| `pipelining = True` | Fewer connections. Needs sudo without `requiretty` |
| Give a list of packages to `dnf`, not a loop | One call and not twenty |

To see which tasks are slow: `ANSIBLE_CALLBACKS_ENABLED=ansible.posix.profile_tasks ansible-playbook …`

## Vault

| Message | Cause |
|---|---|
| `Attempting to decrypt but no vault secrets found` | You didn't give a vault password |
| `Decryption failed (no vault secrets were found that could decrypt)` | Wrong password, or a [password change that stopped halfway](../../security/encryption/index.md#change-the-vault-password) |
| `Input is not vault encrypted data` | The file isn't encrypted |

## Windows

1. Does Kerberos work? `kinit <user>@<REALM>`, then `klist`. The realm is in **capital letters**
2. Do you use the full name of the server, not the IP address?
3. Is the time the same on both sides? More than 5 minutes is too much
4. On the server: `winrm enumerate winrm/config/Listener`

**Don't turn on Basic, and don't allow unencrypted messages.** Use [Kerberos or HTTPS](../../security/authentication/index.md#windows).

## See also

- [Known Issues](../known-issues.md)
- [Diagnostics](../diagnostics/index.md)
- [Escalation](../escalation/index.md)
