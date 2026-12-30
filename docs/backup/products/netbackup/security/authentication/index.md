---
tags:
  - netbackup
  - security
description: "Sign-in to NetBackup: AD and LDAP, single sign-on, multifactor, API keys, session limits, and the certificates between hosts."
---
# NetBackup — Authentication

<div class="kb-summary">
How people, scripts and hosts prove who they are.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: down
u: "People"
s: "Scripts"
h: "Hosts"
p: "Primary server"
u -> p: "password + code,\nor single sign-on"
s -> p: "API key"
h -> p: "certificate"
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a NetBackup role for security. Root on the hosts, for certificates
- **Changes:** **a mistake can lock people out.** Keep one administrator signed in while you test
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

## People: AD or LDAP

NetBackup knows the users of the primary server's operating system. For company users, add your AD or LDAP domain first. See [Add AD or LDAP domains](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v134302600-173916263).

Then give a **group** a [role](../access-control/index.md). Without a role, people can't do anything.

## Multifactor

A second step at sign-in: a code from an app on the phone. **Turn it on for everybody.**

1. First, ask people to set it up for themselves: profile icon, **Configure multifactor authentication**. See [the steps](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v162562653-174078201)
2. **Settings > Global security > Security controls**
3. **Enforce multifactor authentication**, and confirm

It isn't for people who sign in with SAML or a smart card, nor for API keys. With SAML, turn on the second step in your identity provider. More: [Enforce multifactor](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v162562656-174078201).

## Single Sign-On

NetBackup can use a SAML 2.0 identity provider. It needs your AD or LDAP behind it. See [Single sign-on](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v141689691-174078201).

**Keep one local administrator** for the day when the identity provider is down. Store its password in a vault.

## Scripts: API Keys

- One user has **one** key at a time. So give each script its own user
- The key can do what its user can do. Give this user a small role
- You see the key only once. Put it in a vault, not in the script
- When it has expired: **Reissue**. The old key is then useless

More: [Your own key](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v145672982-173916263), [keys for others](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v136359337-173916263), and our [scripts](../../operations/scripts/index.md).

## Sessions and Locked Accounts

**Hosts > Host properties**, primary server, **Edit primary server > User account settings**:

| Setting | A good start (our advice) |
|---|---|
| Session idle timeout | 15 minutes |
| Maximum concurrent sessions | 3 |
| User account lockout | After 5 wrong tries |
| Sign-in banner | The text from your legal team |

More: [User account settings](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v114673881-173916263).

## Certificates Between Hosts

Each NetBackup host has a certificate from the primary server. Without it, backups fail.

**Look at it,** on the host:

```bash
/usr/openv/netbackup/bin/nbcertcmd -listCertDetails
/usr/openv/netbackup/bin/nbcertcmd -hostSelfCheck
```

**A new host:**

```bash
/usr/openv/netbackup/bin/nbcertcmd -getCACertificate
/usr/openv/netbackup/bin/nbcertcmd -getCertificate
```

The first command shows a **fingerprint**. Compare it with **Security > Certificates > Certificate Authority** in the web UI. If it isn't the same, stop.

**Does it ask for a token?** Make one in **Security > Tokens > Add**. Give it one use and a short life. Then run `nbcertcmd -getCertificate -token`, and type the token when it asks.

**The host lost its certificate, or it has expired or was revoked:** a normal token isn't enough. You need a **reissue token**:

1. **Security > Certificates**, menu of the host, **Generate reissue token**
2. On the host:

```bash
/usr/openv/netbackup/bin/nbcertcmd -getCertificate -token -force
```

More: [Deploy certificates](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v121744015-174078201), [reissue tokens](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v120724185-174078201).

**When does a host need a token?** The security level decides:

| Level | Who needs a token |
|---|---|
| Very high | Every new host |
| High (default) | New hosts that the primary doesn't know yet |
| Medium | Nobody. **Not for production** |

You find it in **Settings > Global security > Secure communication**. More: [Security levels](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v120724179-174078201).

**Certificates from your own CA** are possible too. See the [Security and Encryption Guide](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0).

## See also

- [Access Control](../access-control/index.md)
- [Encryption](../encryption/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
