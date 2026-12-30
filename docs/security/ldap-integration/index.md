---
tags:
  - security
  - ldap-integration
search:
  boost: 1.5
description: "The settings an application needs to use Active Directory over LDAPS, how to look after the service account and certificates, and what common errors mean."
---
# LDAP Integration

<div class="kb-summary">
The settings most applications ask for when you connect them to Active Directory, and the choices behind them. The steps are in Procedures.

*Applies to: Active Directory on Windows Server 2016 and later. Field names differ between applications*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="operations/"><strong>Procedures</strong><span>Test the connection, create the service account, set up vCenter and Aria Operations, change the password.</span></a>
<a class="kb-card" href="operations/faq/"><strong>FAQ</strong><span>Error 49, slow sign-in, missing users, nested groups and moving to another server.</span></a>
<a class="kb-card" href="release-notes/"><strong>Changes to Know About</strong><span>Windows changes that can stop an application from signing people in.</span></a>
</div>

## Is LDAP the Right Choice?

- **Ask the Active Directory team** for the server names, the Base DN and the service account. Don't guess them
- **Is LDAP the right choice?** If the application supports [SAML](../saml-configuration/index.md) or OpenID Connect, prefer that. The application then never sees the password, and you can require MFA

## How a Sign-in Works

```d2
direction: down
u: "User types a name and password"
a: "Application"
s: "1. Sign in as the service account\nand find the user"
f: "Was one user found?" {shape: diamond}
b: "2. Sign in as that user\nto check the password"
p: "Is the password right?" {shape: diamond}
g: "3. Read the user's groups\nand give the matching role"
x: "Sign-in refused"
u -> a
a -> s: "LDAPS, port 636"
s -> f
f -> b: yes
f -> x: no
b -> p
p -> g: yes
p -> x: "no: LDAP error 49"
```

## The Settings

The names are examples. Use your own.

| Setting | Example | Notes |
|---|---|---|
| Primary server | `ldaps://dc01.corp.example.com:636` | Use the full name, not an IP address. It must be in the server's certificate |
| Secondary server | `ldaps://dc02.corp.example.com:636` | Test that the application really switches to it |
| Base DN | `DC=corp,DC=example,DC=com` | Where searches start |
| Service account | `svc-app-ldap@corp.example.com` | One for each application. Some applications want the full DN instead |
| User search base | `OU=Staff,DC=corp,DC=example,DC=com` | Smaller is faster |
| Group search base | `OU=Groups,DC=corp,DC=example,DC=com` | Must contain every group you give a role to |
| User name attribute | `sAMAccountName` | Unique in one domain only. Use `userPrincipalName` if you have several domains |
| Name and email | `displayName`, `mail` | `mail` can be empty |
| Group membership | `member` on the group, `memberOf` on the user | Neither shows the user's primary group, normally Domain Users |

### Which Port

| Port | Use |
|---|---|
| 636 | LDAPS to one domain. The usual choice |
| 3269 | LDAPS to the global catalog, which covers all domains in the forest but holds only some of the attributes |
| 389 | Plain LDAP. Passwords can be read on the network, unless the application turns on encryption with StartTLS |

## The Service Account

- **One account for each application.** Then one mistake can't lock out the others
- **No admin rights.** Reading users and groups normally needs no extra rights at all
- **Never an admin or domain controller group,** such as Domain Admins or Read-only Domain Controllers
- **No local or remote desktop sign-in,** set by Group Policy
- **Password in a vault,** with an owner and a date for the next change. Use the [two-account method](operations/index.md#change-the-service-account-password), so nobody is locked out

## Certificates

- **What does the application need?** Usually the root CA certificate, and any intermediate ones. **vCenter is different:** it wants the certificate of each domain controller
- **Never turn off certificate checking** to make an error go away. Someone could then pretend to be your domain controller and collect passwords
- **Watch the end dates** of the domain controller certificates. Tell the application owners before one is replaced

## Copying Users on a Schedule

Some applications copy users and groups every hour or so, instead of looking them up each time.

- **Someone who leaves can keep access until the next copy.** For urgent cases, also disable the user in the application
- **Large results:** Active Directory returns at most 1,000 entries at a time by default. If the application stops at exactly 1,000 users, turn on **paging**
- **"Only changes" copies:** if they use `uSNChanged`, they must always ask the same domain controller. Its values differ on each one. After a switch to another, run a full copy

## Common Problems

| What you see | Likely cause | What to do |
|---|---|---|
| Error 49 | Wrong password, or a locked, disabled or expired account | Look up the `data` code in [LDAP Errors](../troubleshooting/authentication-failures/index.md#ldap-errors) |
| Certificate or TLS error | Expired certificate, wrong name, or a CA the application doesn't trust | Run the [connection test](operations/index.md#test-the-connection) |
| No such object (error 32) | Wrong Base DN, or the OU was moved or renamed | Ask the Active Directory team for the current DN |
| Connection timeout | Firewall or wrong server name | `nc -zv dc01.corp.example.com 636` |
| User signs in but has no role | Group outside the search base, or a nested group | See [nested groups](operations/faq.md#nested-groups) |
| Referral error (error 10) | The data is in another domain | Search in that domain, or use the global catalog |

## Set Up Your Product

- [vCenter](../../virtualization/vmware/products/vcenter/security/authentication.md)
- [NSX](../../virtualization/vmware/products/nsx/security/authentication.md)
- [ONTAP](../../storage/products/netapp/ontap/security/authentication.md)
- [Veeam](../../backup/products/veeam/security/authentication/index.md)
- [Jira](../../itsm/jira/security/authentication/index.md)
- [Confluence](../../itsm/confluence/security/authentication/index.md)
- [ServiceNow](../../itsm/servicenow/security/authentication/index.md)

## See also

- [LDAP Integration Procedures](operations/index.md)
- [SAML Configuration](../saml-configuration/index.md)
- [Multi-Factor Authentication](../mfa/index.md)
- [Active Directory](../../compute/windows-server/active-directory/index.md)
