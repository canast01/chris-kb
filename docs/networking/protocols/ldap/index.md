---
title: LDAP
tags:
  - networking
description: "LDAP explained: how applications look up users and check passwords in a directory such as Active Directory, how to connect safely, and first tests."
---

# LDAP

<div class="kb-summary">
Applications use LDAP to look up users and groups in a directory and to check passwords. Always use it with TLS, because a simple login sends the password as readable text.

*Applies to: Active Directory (Windows Server 2019 to 2025) · OpenLDAP · Linux clients*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="binds/"><strong>Binds</strong><span>How a client signs in, and which way is safe.</span></a>
<a class="kb-card" href="ports/"><strong>Ports</strong><span>389, 636 and the global catalog.</span></a>
<a class="kb-card" href="tls/"><strong>LDAP over TLS</strong><span>Certificates, signing and channel binding.</span></a>
<a class="kb-card" href="queries/"><strong>Queries</strong><span>Filters that work, nested groups and large results.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>From the name to the login, step by step.</span></a>
</div>

## In one picture

```d2
shape: sequence_diagram

u: "User"
a: "Application"
d: "Directory (domain controller)"

u -> a: "Name and password"
a -> d: "Open TLS, then bind as service account"
a -> d: "Search: who has this name?"
d -> a: "The user's DN and groups"
a -> d: "Bind as that user with the password"
d -> a: "Success, or error 49"
a -> u: "Signed in, or refused"
```


## Terms

| Term | Meaning |
|---|---|
| DN | Full name of an object: `CN=Jane Smith,OU=Users,DC=corp,DC=example,DC=com` |
| Base DN | Where a search starts |
| Bind | Signing in to the directory |
| Filter | What to search for, such as `(sAMAccountName=jsmith)` |
| Attribute | One field of an object, such as `mail` |
| Root DSE | Information about the server itself. Readable without signing in |
| Global catalog | A part of every object in the whole forest |

## Connect an application

You need these values:

| Setting | Example | Note |
|---|---|---|
| Server | `ldaps://dc01.corp.example.com` | Use the full name, because the certificate contains it. Add a second server |
| Base DN | `DC=corp,DC=example,DC=com` | A smaller OU is faster and safer |
| Service account | `svc-ldap@corp.example.com` | Read access only. See [Binds](binds/index.md#service-account) |
| User filter | `(sAMAccountName={0})` | The placeholder depends on the application |
| CA certificate | Your root CA | Import it. Don't turn the check off |

!!! warning "An empty password can look like a successful login"
    With a name and an **empty** password, many servers answer "success", but as an anonymous user. An application has to refuse empty passwords itself. Test this with every new application.

## First tests

```bash
# Server reachable? No sign-in needed
ldapsearch -x -H ldaps://dc01.corp.example.com -s base -b "" defaultNamingContext

# Sign in and look up a user. -W asks for the password
ldapsearch -x -H ldaps://dc01.corp.example.com \
  -D "svc-ldap@corp.example.com" -W \
  -b "DC=corp,DC=example,DC=com" "(sAMAccountName=jsmith)" cn mail memberOf
```

## Linux servers with SSSD

SSSD connects Linux logins to the directory and keeps a cache.

```bash
systemctl status sssd
sssctl domain-list
sssctl domain-status corp.example.com
id jsmith@corp.example.com

# Mark the cache as old, so entries are read again
sudo sss_cache -E
```

!!! warning "Don't delete the cache as a first step"
    `sssctl cache-remove` deletes the stored logins too. If the directory can't be reached at that moment, nobody can sign in with a directory account. `sss_cache -E` is enough in most cases.

## Sources

- [OpenLDAP: ldapsearch](https://www.openldap.org/software/man.cgi?query=ldapsearch)
- [Microsoft: LDAP signing overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/ldap-signing)
- [SSSD: sss_cache](https://github.com/SSSD/sssd/blob/master/src/man/sss_cache.8.xml)
