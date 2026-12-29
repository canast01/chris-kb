---
tags:
  - troubleshooting
  - ansible
  - automation
  - known-issues
description: "What Ansible error messages mean and how to fix them: connection, sudo, templates, modules, vault, version changes, and exit codes."
---
# Ansible / AAP — Known Issues and Error Codes

<div class="kb-summary">
Look up a message, and see what to do.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
m: "Your message"
t: "Table on this page"
c: "Cause and fix"
m -> t -> c
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** the control node, in the project folder
- **Changes:** a fix can change servers. Try it on one test server
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory
Messages marked with **T** were seen in our tests with ansible-core 2.22.1. Older versions can say it in other words.

## Silent Problems

These are the worst ones. There's no error, and the code is 0.

| What you see | What it means |
|---|---|
| `Could not match supplied host pattern, ignoring: …` **T** | The group doesn't exist. **Nothing ran, and the code is 0** |
| `No inventory was parsed, only implicit localhost is available` **T** | Wrong path. **Nothing ran, and the code is 0** |
| `skipping: no hosts matched` **T** | The group is empty |
| An empty summary **T** | No task has this tag |
| `Ansible is being run in a world writable directory` **T** | Your `ansible.cfg` is **ignored** |
| A rolling update goes on after `UNREACHABLE` **T** | `max_fail_percentage` and `any_errors_fatal` didn't stop it. [Use an extra check](../operations/scripts/index.md#rolling-update) |

## Connection

| Message | Fix |
|---|---|
| `Failed to connect to the host via ssh: … Connection refused` **T** | SSH doesn't run, or the port is wrong |
| `Host key verification failed` | [Compare the key](common-issues/index.md#unreachable). Don't turn off the check |
| `Permission denied (publickey)` | Wrong key or user |
| `The module interpreter '…' was not found` **T** | No Python there. Set `ansible_python_interpreter` |
| `winrm or requests is not installed` | On the control node: `pipx inject ansible pywinrm` |

## Sudo

| Message | Fix |
|---|---|
| `Premature end of stream waiting for become success`, then `sudo: a password is required` **T** | Add `--ask-become-pass` |
| `Missing sudo password` | The same, in older versions |
| `Failed to set permissions on the temporary files` | Install the package `acl` on the server |

## Playbook

| Message | Fix |
|---|---|
| `couldn't resolve module/action '…'` **T** | Typing mistake, or the collection is missing: `ansible-galaxy collection install -r requirements.yml` |
| `The role '…' was not found` **T** | Check `roles_path`, and that you're in the project folder |
| `YAML parsing failed` **T** | Wrong spaces. The mistake is often **one line above** |
| `'…' is undefined` **T** | [Find where it's set](common-issues/index.md#variables) |
| `object of type 'dict' has no attribute '…'` **T** | The value is there, but this part of it isn't |
| `Recursive loop detected in template` **T** | A variable uses itself |
| `Conditionals must have a boolean result` **T** | An error since 2.19. Write `\| length > 0` or `\| bool` |
| `Could not find or access '….j2'` **T** | The template must be in `templates/` of the role or next to the playbook |
| `Destination directory … does not exist` **T** | Make the folder first, with `ansible.builtin.file` |

## Vault

| Message | Fix |
|---|---|
| `Attempting to decrypt but no vault secrets found` **T** | Give the vault password: `--vault-id prod@prompt` |
| `Decryption failed (no vault secrets were found that could decrypt)` **T** | Wrong password. After a password change, some files can still have the old one |
| `Failed to rekey '…': Input is not vault encrypted data` **T** | `rekey` **stopped here**. [Files before and after it have different passwords](../security/encryption/index.md#change-the-vault-password) |

## After an Upgrade

| Message | Do this |
|---|---|
| `INJECT_FACTS_AS_VARS default to True is deprecated` **T** | Write `ansible_facts['distribution']`, not `ansible_distribution`. It stops working in 2.24 |
| `The '--one-line' argument is deprecated` **T** | Leave it out. It's gone in 2.23 |
| `$REDACTED$` in the output **T** | Normal since 2.22. Ansible hides a secret. The real value is still used |
| Error 401 from the controller's own address | In platform 2.7, use the address of the gateway |

## Exit Codes

| Code | Meaning |
|---|---|
| 0 | No task failed. **Doesn't prove that something ran** |
| 1 | General error, for example a playbook file that doesn't exist |
| 2 | A task failed |
| 4 | A server was unreachable, or the playbook couldn't be read |

## See also

- [Common Issues](common-issues/index.md)
- [Diagnostics](diagnostics/index.md)
- [Release Notes](../release-notes.md)
