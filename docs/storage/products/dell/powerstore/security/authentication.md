---
tags:
  - dell
  - security
description: "How to change PowerStore sign-in safely without locking out administrators or tools."
---
# PowerStore — Authentication

<div class="kb-summary">
How to change PowerStore sign-in safely without locking out administrators or tools.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "Check emergency access" {shape: rectangle}
s2: "List people and tools that sign in" {shape: rectangle}
s3: "Test the new sign-in method" {shape: rectangle}
s4: "Get approval for the lockout risk" {shape: rectangle}
s5: "Change it, then test again" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

CLI names, roles and version details come from Dell's **PowerStore CLI Reference Guide 5.x
(Rev. A14)** on the [Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). The rest is general safety advice. Use the Security
Configuration Guide for your version. Nothing here was run on a real array.

!!! danger "CAC/PIV smart card sign-in can't be turned off"
    Dell says turning it on is a **one-way change**. It also stops you creating or changing
    local users and LDAP accounts. SecurID and LDAP domains become **read-only**. If your
    cards or certificates don't work, **people could be locked out**. Don't turn it on as a
    test. Plan it with Dell Support and your security team.

## Protect Emergency Access

1. Make sure at least two approved people can get emergency access if your directory,
   sign-in service, network or password vault is down.
2. Keep emergency logins in a protected vault. Record and review each use.
3. Test emergency access regularly. **Don't disable or change it during another sign-in
   change.**

Use the initial login instructions for your exact model. **Don't use default passwords or
password rules from old pages.**

## Choose a Sign-in Method

| Method | What to know |
|---|---|
| Local users | Can still work if the directory is down. Limit them, and protect emergency access |
| LDAP or Active Directory | Use a trusted, encrypted connection. Check nested groups and what happens if it's down |
| Single sign-on with OIDC | Check the sign-in service, certificates, clocks, role mapping and emergency access |
| RSA SecurID | Added in 3.5. Check the service, failure plan and emergency access |
| CAC/PIV smart cards | Added in 4.1. **Can't be turned off** |

PowerStore **does have** multi-factor sign-in settings. Check which methods your version
supports. Signing in through a secure computer can help, but **doesn't prove that every way
in requires it**. Check the web page, command line, API, service access and other tools.

## Change the Sign-in Method

1. List **every person, script and tool** that signs in. Include backups, monitoring,
   VMware and support.
2. Check the directory or sign-in service, network, DNS, clocks, certificates and roles.
3. Test it in a separate environment. If you can't, work out the lockout risk with Dell.
4. Get approval. Agree who can stop the change and how you'll get back in. **For CAC/PIV,
   there may be no way back.**
5. Keep an approved administrator signed in while you test. This **doesn't replace**
   emergency access, because sessions can end.
6. Test a new sign-in for each role, every tool and emergency access. Also test someone who
   **shouldn't** get in.

## Connect Tools and Scripts

Give each tool its own account and the least access it needs. Use approved secret storage
and trusted certificates. Don't put passwords, tokens or cookies in commands, shared
temporary files or logs. Follow the API or CLI guide for your **exact version**. Make a
failed sign-in stop the script with an error.

## NAS Sign-in

NAS users and array administrators sign in separately. Before you change Active Directory,
Kerberos, LDAP or NIS, check **every NAS server, share, export and app** that uses it. A
mistake can stop users getting to their files. Join a domain with an approved account that
has only the access it needs. **Don't put a domain administrator's password in a command.**

## Verify

- Emergency access works, and at least two approved people can use it
- New sign-ins work for **every role and tool**, and blocked users can't get in
- Certificates are trusted, and sign-in failures are logged and reported
- NAS users and apps can still get to the right files

---

## See also

- [Powerstore — Access Control](../access-control/)
- [Powerstore — Hardening](../hardening/)
- [Powerstore — Encryption](../encryption/)
