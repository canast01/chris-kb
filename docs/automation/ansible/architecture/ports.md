---
tags:
  - ansible
  - automation
  - networking
  - firewall
  - ports
description: "Ports for Ansible and Ansible Automation Platform: SSH, WinRM, Receptor, PostgreSQL, Redis, and the addresses on the internet."
---
# Ansible — Ports and Network Requirements

<div class="kb-summary">
Which ports must be open, from where to where.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
u: "Users\nand pipelines"
g: "Platform gateway"
c: "Automation controller"
x: "Execution node"
l: "Linux and\nnetwork devices"
w: "Windows"
d: "PostgreSQL"
u -> g: "443"
g -> c: "8443 or 443"
c <-> x: "27199"
x -> l: "22"
x -> w: "5985, 5986 or 22"
c -> d: "5432"
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- With **Ansible on the command line**, you need only the first table
- The second table is for **Ansible Automation Platform**. The ports can change with your setup. Red Hat's list for your version decides

## Ansible to Your Servers

| Port | For | Note |
|---|---|---|
| 22/TCP | Linux, network devices, Windows with SSH | Windows with SSH is supported since ansible-core 2.18 |
| 5985/TCP | Windows, WinRM over HTTP | **Only with Kerberos.** It then encrypts the messages |
| 5986/TCP | Windows, WinRM over HTTPS | For local accounts |
| 443/TCP | Devices, vCenter and clouds with an API | |

**5985 isn't always unencrypted, and Kerberos doesn't need 5986.** Ansible's guide recommends Kerberos over HTTP in a domain, and HTTPS for local accounts. Never use Basic or NTLM over 5985. See [Ansible's WinRM guide](https://docs.ansible.com/projects/ansible/latest/os_guide/windows_winrm.html).

## Ansible Automation Platform

| From | To | Port | For |
|---|---|---|---|
| Users, pipelines | Platform gateway | 443 | Website and API |
| Platform gateway | Controller | 80, 443 or 8443 | Inside the platform |
| Platform gateway | Automation hub | 443 or 8444 | Inside the platform |
| Platform gateway | Event-Driven Ansible | 80, 443, 8443 or 8445 | Inside the platform |
| Platform gateway | Platform gateway | 8443 | More than one gateway |
| Controller, Event-Driven Ansible, execution nodes | Automation hub | 80, 443 | Collections and images |
| Event-Driven Ansible | Controller | 80, 443 | Starts jobs |
| Controller and execution nodes | Each other | 27199 | Receptor. The direction depends on your *peers* |
| Gateway, controller, hub, Event-Driven Ansible | PostgreSQL | 5432 | Database |
| Gateway, Event-Driven Ansible, and others | Redis | 6379 | Cache and messages |
| Redis | Redis | 16379 | Redis cluster |
| Installer | All platform servers | 22 | Install and update |
| Controller | OpenShift | 6443 | Only for jobs in container groups |

Source: [Red Hat's port list for 2.6](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.6/plan-assembly_network_ports_protocols). Open PostgreSQL **only** to the platform's own servers.

## Addresses on the Internet

| Address | For |
|---|---|
| `galaxy.ansible.com` | Collections from the community |
| `pypi.org`, `files.pythonhosted.org` | Python packages |
| `console.redhat.com` | Red Hat's collections |
| `registry.redhat.io` | Red Hat's container images |

This isn't a full list. For the platform, ask Red Hat's documentation for your version.

## Test a Port

```bash
nc -vz -w 5 <server> 22
nc -vz -w 5 <windows_server> 5986
```

An open port proves only that. To test the sign-in too, run `ansible <server> -i inventory/prod -m ansible.builtin.ping`, or `ansible.windows.win_ping` for Windows.

## See also

- [Authentication](../security/authentication/index.md)
- [Diagnostics](../troubleshooting/diagnostics/index.md)
- [Hardening](../security/hardening/index.md)
