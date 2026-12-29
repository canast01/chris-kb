---
tags:
  - san
  - security
description: "Set up LDAP, Active Directory or SAML sign-in for Brocade SANnav 3.0.x, choose a fallback, and keep a local account that works."
---
# Brocade SANnav — Authentication

<div class="kb-summary">
Set up LDAP, Active Directory or SAML sign-in, and keep a way in if the login server fails.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: down
u: "Someone logs in"
q: "Does the login server answer?" {shape: diamond}
r: "Check the role and AOR"
l: "Local account"
ok: "They're in"
u -> q
q -> r: "Yes"
q -> l: "No"
r -> ok
l -> ok
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** a **local** SANnav account with User Management rights. Accounts from the login server can't see this page
- **Storage traffic:** SANnav manages the switches. If it's down, storage traffic normally keeps going
- **Changes:** keep one session open while you test, so that you can undo a mistake

!!! warning "Old commands and menus were removed"
    Older versions of this page had folders, commands and menu names that we couldn't find in Broadcom's guides. **Don't use saved copies.**

## Pick a Method

| Method | Good to know |
|---|---|
| Local accounts | Keep at least one, for emergencies |
| Active Directory, CA LDAP or OpenLDAP | Up to three servers, tried in order |
| AD Global Catalog | One server only |
| SAML 2.0 | Single sign-on. Needs HTTPS. **It doesn't work with the REST API** |

Broadcom tested SAML with Okta, Microsoft ADFS, Microsoft Azure and Keycloak. RADIUS and TACACS+ aren't in SANnav's list. The switches have [their own settings](../../fabric-os/security/authentication.md).

## Set Up LDAP or Active Directory

1. Go to **SANnav > Security > SANnav Authentication and Authorization**
2. Choose the type, and add the servers. **Use SSL**, on port 636
3. Under **Secondary Authentication**, choose **Local Database**
4. Under **Failover Option**, choose the one for servers that are **not reachable**. The other option also tries the local password after a **wrong** password
5. Choose where the roles come from. See the next section
6. Save. **Keep this session open**, and test a login in another browser

| Server | What people type |
|---|---|
| Active Directory with SSL | `name@domain` |
| Active Directory without SSL | `name` |
| Global Catalog | `name@domain` |
| CA LDAP or OpenLDAP | The common name (CN) |

## Choose Where the Roles Come From

| Setting | What it means |
|---|---|
| **Local Database** | Create each person in SANnav with the **same user name**, and give them a role and an AOR |
| **Primary Authentication Server** | The login server gives them. The names must match the ones in SANnav exactly. It isn't available for every method |

A person needs **at least one role and one area of responsibility (AOR)**. Without them, they can't log in. See [Access Control](access-control.md).

Don't use the same name for a local account and one on the login server, such as `Administrator`. SANnav can block it.

## Set Up SAML

1. Create the group in your login provider, and a group with the **same name** in SANnav. Give it a role and an AOR
2. Import the provider's details (metadata) into SANnav
3. Export SANnav's details, and import them into the provider
4. Test with **Continue with SSO**, in another browser

- Logging out of SANnav doesn't log you out of the provider. **To stop someone, disable them in both places**
- After you restore a backup, add SANnav's details to the provider again

## Set the Password Rules

Go to **SANnav > Security > SANnav Password and Lockout Policy**. These rules only apply to **local** accounts:

| Setting | Default | Suggestion |
|---|---|---|
| Minimum length | 8 | 14 or more |
| Capitals, small letters, digits, symbols | 0 | At least 1 of each |
| Password history | 1 | 10 |
| Lock after failed logins | 3 | Keep 3 |
| Lockout time | 15 minutes | 30 to 60 minutes |
| Log out when inactive | 30 minutes | 15 to 30 minutes |

The suggestions are general advice, so follow your company's rules if they differ. To unlock someone sooner, open **SANnav User Management** and choose **Unlock** next to their name.

## Verify

- A person from the login server gets in, with the right role
- Someone who shouldn't have access is refused
- The local emergency account still works

## See also

- [Brocade SANnav — Access Control](access-control.md)
- [Brocade SANnav — Hardening](hardening.md)
- [Broadcom — External authentication](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal/3-0-1x/v23724104/v26083712.html)
