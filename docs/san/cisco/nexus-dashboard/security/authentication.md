---
tags:
  - san
  - security
description: "Sign in to Nexus Dashboard with LDAP, TACACS, RADIUS or Microsoft Entra ID, keep a local emergency account, and protect API keys."
---
# Cisco Nexus Dashboard — Authentication

<div class="kb-summary">
How people and scripts sign in.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: down
p: "People"
s: "Scripts"
i: "LDAP, TACACS,\nRADIUS or Entra ID"
n: "Nexus Dashboard"
e: "admin,\nfor emergencies"
p -> i -> n
s -> n: "API key"
e -> n: "local"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** a Super Administrator
- **Changes:** **a mistake can lock people out.** Keep one administrator signed in while you test
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

## The Two Built-in Accounts

| Account | For | Note |
|---|---|---|
| `admin` | Web interface | Keep it for emergencies |
| `rescue-user` | SSH to a node | Normally has the **same password** as `admin` |

Put both passwords in a vault. To give `rescue-user` its own password, log in to the node as that user, and run `acs passwd`.

## Use Your Company's Accounts

It works with **LDAP**, **TACACS**, **RADIUS**, and from 4.2.1 with **Microsoft Entra ID**, which can ask for a second step.

1. In your directory, make one group for each [role](access-control.md#the-roles)
2. For LDAP, add your CA certificate first. See [Encryption](encryption.md#certificates)
3. **Admin > Users and Security**, authentication. Add a login domain
4. For LDAP, use port **636**, which is encrypted. Port 389 sends passwords in plain text
5. Test it in a **second browser**, and stay signed in as `admin` in the first
6. When it works, make it the default domain

More: [Users, roles and security](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/configuring-users-and-security.html).

!!! tip "When the directory is down"
    On the sign-in page, choose the domain **local**, and use `admin`. **Test this twice a year.**

## Use a Second Step

A password alone isn't enough for a system that can cut off storage. **Use Entra ID, or a TACACS or RADIUS server that asks for a second step.**

## API Keys

- Only local accounts can have them, and only for this cluster
- Use one account for each script, with the role **Observer** if it only reads
- Make a new key each year, and when someone leaves
- Never put a key into a script. See [Scripts](../operations/scripts.md#the-api-key)

## Verify

- A person from each group can sign in, and has the right role
- A person who isn't in a group can't
- `admin` works with the domain **local**
- Sign-ins are in **Admin > History and Logs**

## See also

- [Access Control](access-control.md)
- [Hardening](hardening.md)
- [Encryption](encryption.md)
