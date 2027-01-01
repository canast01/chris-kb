---
description: "Aria Operations authentication: admin and local users, authentication sources (Active Directory, OpenLDAP, VMware Identity Manager, VMware SSO, SAML) and API tokens, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - security
  - vmware

---
# Aria Operations — Authentication

<div class="kb-summary">
How users sign in to VMware Aria Operations 8.18: the built-in admin account and local users, or users and groups imported from an authentication source such as Active Directory, OpenLDAP, VMware Identity Manager, VMware SSO or SSO SAML.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_l: "Local users\n(including admin)"
n_o: "Aria Operations"
n_d: "Directory"
n_s: "Authentication\nsource"
n_l -> n_o
n_d -> n_s
n_s -> n_o
```

## Authentication Sources

Add them under **Administration > Control Panel > Authentication Sources**. Source types in the guide:

| Type | Use |
|---|---|
| Active Directory | Import users and groups from AD |
| Open LDAP | Import from an LDAP directory |
| VMware Identity Manager | Users and groups managed in VMware Identity Manager |
| VMware SSO | Browser sign-in through vCenter's SSO |
| SSO SAML | Browser single sign-on with a SAML identity provider |
| Other | Other LDAP-based directories |

## Accounts and API

- The **admin** account is created at installation; keep it for break-glass use.
- API clients get a token from `/suite-api/api/auth/token/acquire`, naming the authentication source in the request.

---

## See also

- [Aria Operations — Access Control](../access-control/)
- [Aria Operations Security Hardening](../hardening/)
