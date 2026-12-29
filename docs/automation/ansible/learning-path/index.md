---
tags:
  - ansible
  - learning-path
description: "Learn Ansible step by step: first run, playbooks, roles, secrets, safe changes and repair, with a small exercise for each step."
---
# Ansible — Learning Path

<div class="kb-summary">
Learn Ansible in six steps. Each step has something to do and a way to know that you can do it.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
a: "1. First run"
b: "2. Playbooks"
c: "3. Roles"
d: "4. Secrets"
e: "5. Safe changes"
f: "6. Repair"
a -> b -> c -> d -> e -> f
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- You need two or three **test** servers that may break. Virtual machines are fine
- You should be able to use the Linux command line, SSH and Git

## The Steps

| Step | Read | Do | You can do it if |
|---|---|---|---|
| 1 | [How It Works](../architecture/how-it-works/index.md), [Setup](../deploy/index.md) | Install Ansible, and ping your servers | You can explain why no agent is needed |
| 2 | [CLI Reference](../operations/cli-reference/index.md) | Write a playbook that installs and starts a web server | The second run shows `changed=0` |
| 3 | [Design Standards](../architecture/design-standards/index.md) | Turn the playbook into a role, with a test and a prod inventory | A run without `-i` goes to test |
| 4 | [Encryption](../security/encryption/index.md), [Access Control](../security/access-control/index.md) | Put a password in a vault, and use it in a template | The password isn't in Git or in the output |
| 5 | [Procedures](../operations/procedures/index.md), [Scripts](../operations/scripts/index.md) | Run the rolling update on test servers. **Turn one off in the middle** | You can explain why the update stopped |
| 6 | [Diagnostics](../troubleshooting/diagnostics/index.md), [Known Issues](../troubleshooting/known-issues.md) | Break the SSH key, the inventory path and a variable, and repair each | You know the difference between `failed` and `unreachable` |

## After That

- **With a team:** learn about [execution environments](../architecture/design-standards/index.md#execution-environments) and Ansible Automation Platform
- **With pipelines:** see [Integrations](../architecture/integrations/index.md) and [GitHub Actions](../../github-actions/index.md)
- **With Windows:** see [Authentication](../security/authentication/index.md#windows)

## Three Mistakes That Everybody Makes

1. **Too many places for one variable.** Set it once
2. **`shell` for everything.** Then Ansible can't know if a change is needed
3. **Turning off host key checks** to make a message go away. Fix the key instead

## See also

- [FAQ](../operations/faq.md)
- [Ansible's own getting started guide](https://docs.ansible.com/projects/ansible/latest/getting_started/index.html)
