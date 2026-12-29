---
tags:
  - ansible
  - security
description: "How Ansible signs in: SSH keys and certificates, changing keys safely, Windows with Kerberos or SSH, and sign-in to Ansible Automation Platform."
---
# Ansible — Authentication

<div class="kb-summary">
How Ansible signs in to Linux, Windows and the platform, and how to change a key without locking yourself out.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
c: "Control node"
l: "Linux\nSSH key or certificate"
k: "Windows in a domain\nKerberos, port 5985"
h: "Windows, local account\nHTTPS, port 5986"
s: "Windows\nSSH, port 22"
c -> l
c -> k
c -> h
c -> s
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** the control node, and an administrator account on one test server
- **Changes:** changing a key can lock you out. Keep an open session until the new key works
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory

## Linux With an SSH Key

```bash
ssh-keygen -t ed25519 -f ~/.ssh/ansible -C "ansible control node"
eval "$(ssh-agent)"
ssh-add ~/.ssh/ansible
ansible web -i inventory/test -m ansible.builtin.ping
```

The key has a **passphrase**. The agent keeps it open for your session. A pipeline gets its key from a secret store instead.

For many servers, **SSH certificates** are better. They end by themselves, for example after eight hours, and you don't need to put keys on each server.

## Change the Key

**Add the new key first, test it, and only then remove the old one.**

1. Make a new key, `~/.ssh/ansible_new`
2. Add it next to the old one:

    ```yaml
    - name: Add the new key
      hosts: all
      tasks:
        - name: Add it, and keep the others
          ansible.posix.authorized_key:
            user: ansible
            key: "{{ lookup('ansible.builtin.file', '~/.ssh/ansible_new.pub') }}"
            state: present
    ```

3. Test **only** the new key, on **every** server:

    ```bash
    ansible all -i inventory/prod -m ansible.builtin.ping \
      --private-key ~/.ssh/ansible_new \
      --ssh-common-args '-o IdentitiesOnly=yes -o IdentityAgent=none -o ControlPath=none'
    ```

4. Is every server fine? Then remove the old key with `state: absent`, and with the new key as `--private-key`

!!! danger "Don't use exclusive: true for this"
    `exclusive: true` deletes **all other keys** of the account. If the new key is wrong, nobody can sign in with this account any more.

The extra SSH options in step 3 are important. Without them, SSH can use the old key from the agent, or a connection that's still open. The test is then green, although the new key doesn't work.

## Windows

| Way | Use it for | Settings |
|---|---|---|
| **Kerberos** | Servers in a domain | `ansible_connection: psrp`, `ansible_psrp_auth: kerberos` |
| **HTTPS with NTLM** | Local accounts | `ansible_connection: psrp`, `ansible_psrp_auth: ntlm`, port 5986 |
| **SSH** | Windows Server 2022 and newer | `ansible_connection: ssh`, `ansible_shell_type: powershell` |

For Kerberos over port 5985:

```yaml
# group_vars/windows/vars.yml
ansible_connection: psrp
ansible_psrp_auth: kerberos
ansible_psrp_protocol: http
ansible_port: 5985
ansible_user: svc-ansible@EXAMPLE.COM
```

```bash
pipx inject ansible "pypsrp[kerberos]<=1.0.0"
kinit svc-ansible@EXAMPLE.COM
klist
ansible windows -i inventory/test -m ansible.windows.win_ping
```

- **Kerberos encrypts the messages, also over HTTP.** Ansible [recommends this](https://docs.ansible.com/projects/ansible/latest/os_guide/windows_winrm.html) in a domain
- **Don't use Basic or NTLM over HTTP.** The protection is missing or weak
- **Avoid CredSSP.** It gives your password to the server
- Use the server's full name, not its IP address. Kerberos needs the name
- Don't write `ansible_psrp_cert_validation: ignore`. Give Ansible your CA certificate instead

For SSH, set PowerShell as the default shell on the server. See [Ansible's page](https://docs.ansible.com/projects/ansible/latest/os_guide/windows_ssh.html).

## Network Devices

Use `ansible_connection: ansible.netcommon.network_cli`, and the right `ansible_network_os`. See [Integrations](../../architecture/integrations/index.md#network-devices).

## Ansible Automation Platform

- **People:** connect your directory with SAML, OpenID Connect or LDAP, in **Access Management > Authentication Methods**. Ask for a second factor there
- **Emergency account:** keep one local administrator with a long password in a safe. Test it twice a year
- **Pipelines:** use a token of a service account that can start only the jobs that it needs
- **Old tokens:** a token is now valid for one year. **Tokens from version 2.4, or from 2.5 before June 2025, are [valid for 1000 years](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.6/secure-assembly_gw_token_based_authentication).** Look for them and delete them. Red Hat suggests 8 hours for users from a directory

Read the token without showing it, and give it to `curl` without putting it in the command:

```bash
read -rsp 'Token: ' TOKEN; echo
curl -sS --fail -H @- https://<gateway>/api/controller/v2/me/ <<< "Authorization: Bearer $TOKEN"
unset TOKEN
```

## Verify

- [ ] Each server answers with the new key, and with the options from step 3
- [ ] The old key doesn't work any more
- [ ] Nobody has turned off host key or certificate checks

## See also

- [Ports](../../architecture/ports.md)
- [Access Control](../access-control/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
