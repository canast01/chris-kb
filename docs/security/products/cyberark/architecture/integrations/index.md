---
tags:
  - architecture
  - security
description: "Connect CyberArk (Idira) PAM with Active Directory, MFA, a SIEM, VMware, Linux, Ansible and Terraform: which part does it, and where to set it up."
---
# CyberArk — Integrations

<div class="kb-summary">
What can CyberArk connect to, and which of its parts does the work?

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
ad: "Active Directory,\nMFA"
v: "Vault"
s: "SIEM"
c: "CPM and PSM"
t: "Servers, VMware,\nnetwork devices"
a: "Ansible, scripts"
p: "Central Credential\nProvider"
ad -> v: "sign-in"
v -> s: "events"
v -> c -> t
a -> p: "ask for a password"
p -> v
```
## Before you begin

- **Access:** a Vault administrator, and the team of the other system
- **Way back:** save the old settings. Keep the built-in `Administrator` password in a real safe: if Active Directory or MFA fails, it's the only way in
- **Test:** one test account in one test safe first

## Which Part Does What?

| You want to connect | Done by | Steps |
|---|---|---|
| Active Directory | **Vault**, with LDAPS | [Authentication](../../security/authentication/index.md#connect-active-directory) |
| MFA with RADIUS | **Vault** and DR Vault | [RADIUS](../../security/authentication/index.md#radius) |
| MFA with SAML | the website (PVWA) | [SAML](../../security/authentication/index.md#saml) |
| SIEM, such as Splunk | **Vault** | [below](#siem) |
| Linux, Windows, VMware accounts | CPM changes passwords, PSM records sessions | [below](#servers-and-vmware) |
| Ansible and scripts | Central Credential Provider | [below](#ansible) |
| Terraform | Secrets Manager (Conjur) | [below](#terraform) |
| Tickets, such as ServiceNow | the website (PVWA) checks the ticket number | vendor guide |

Firewall openings: [Ports](../ports.md).

## SIEM

The Vault sends its events itself. The settings are in `DBParm.ini` on the Vault, in the part `[SYSLOG]`:

```ini
[SYSLOG]
SyslogServerIP=siem.corp.example.com
SyslogServerPort=6514
SyslogServerProtocol=TLS
SyslogTrustedCAPath=<full-path-of-the-CA-certificate>
SyslogTranslatorFile=Syslog\<file-for-your-siem>.xsl
SyslogMessageCodeFilter=<codes-that-you-need>
UseLegacySyslogFormat=No
```

- **Use TLS.** Without it, the Vault uses UDP, and everybody on the way can read along
- The name must be the same as in the certificate of the SIEM
- **Only the codes that you need.** Everything (`0-999`) puts load on the Vault
- It counts only after a **restart of the Vault**. Plan a time: nobody gets a password during it. Make sure that the **DR Vault doesn't take over by itself**
- Do the same on the **DR Vault**
- No events? Look in `italog.log`

More about safe settings: [Hardening](../../security/hardening/index.md).

## Servers and VMware

The CPM signs in to the system and sets a new password. Each kind of system needs a **platform**, a set of rules.

1. Look if the platform is already there. If not, get it from the CyberArk Marketplace
2. Add **one test account**: [Add an Account](../../operations/procedures/index.md#add-an-account)
3. Run *Verify*, then *Change*. Does the password still work afterwards?
4. Only then add the others

!!! danger "First find out who uses the account"
    Backup, monitoring or a script may use the same password. After the first change, **they all stop**. So don't start with service accounts.

**Linux with SSH keys:** the platform is called *Unix via SSH Keys*. The CPM makes a new key pair, and writes the public key into `authorized_keys`. It needs SFTP on the server. Look at the result:

```bash
# For root the folder is /root, not /home/root
sudo ls -l /root/.ssh/authorized_keys
sudo sshd -T | grep -iE 'pubkeyauthentication|authorizedkeysfile|permitrootlogin'
```

Keep a second way into the server until the new key works.

## Ansible

The module asks the **Central Credential Provider**, a web service that you install separately:

```yaml
- name: Get the password
  cyberark.pas.cyberark_credential:
    api_base_url: "https://ccp.corp.example.com"
    app_id: "Ansible-Automation"
    query: "Safe=<safe>;Object=<account-name>"
    client_cert: /etc/ansible/certs/ccp-client.pem
    client_key: /etc/ansible/certs/ccp-client.key
    reason: "Ansible job"
  register: cred
  no_log: true
  delegate_to: localhost
```

- **`no_log: true`** also on every task that **uses** the password. Otherwise it's in the log
- The application needs more than an address as proof: use a **client certificate**
- It should see only the safes that it needs

Source: [CyberArk on GitHub](https://github.com/cyberark/ansible-security-automation-collection/blob/master/docs/cyberark_credential.md).

## Terraform

The CyberArk provider `cyberark/conjur` reads from **Secrets Manager (Conjur)**, not from the Vault. So you need that product too.

```hcl
terraform {
  required_providers {
    conjur = { source = "cyberark/conjur" }
  }
}

# Terraform 1.10 or later. The value is not stored in the state
ephemeral "conjur_secret" "db" {
  name = "data/<path>/<secret>"
}
```

!!! warning "With `data` instead of `ephemeral`, the password is in the state file"
    Everybody who can read the state can read it, **in plain text**. Did you do this before? Protect the state, and change the password. Source: [provider guide](https://registry.terraform.io/providers/cyberark/conjur/latest/docs/ephemeral-resources/secret).

!!! note "The old example on this page didn't work"
    It used `provider "cyberark"` and `cyberark_secret`. We found neither in the provider's guide.

## Verify

- A test user from Active Directory can sign in, with MFA
- The SIEM shows this sign-in
- *Verify* and *Change* work for the test account
- No password is in an Ansible log or in the Terraform state

## See also

- [CyberArk — How It Works](../how-it-works/index.md)
- [CyberArk — Ports](../ports.md)
- [CyberArk — Procedures](../../operations/procedures/index.md)
