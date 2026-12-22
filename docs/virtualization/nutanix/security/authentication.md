---
tags:
  - nutanix
  - security
  - authentication
description: "Set up Nutanix sign-in with Active Directory over LDAPS or SAML, protect local accounts, set session timeouts, and fix common sign-in problems."
---
# Nutanix — Authentication

<div class="kb-summary">
Connect Prism to Active Directory or a SAML provider, keep the local accounts safe, and find out why someone can't sign in.

*Applies to: AOS 7.x · Prism Central pc.7.x*
</div>

---

## Before you begin

- **Keep a way in.** Test the local `admin` account in a second browser window before you change sign-in settings, and leave that window open.
- **Service account:** a normal domain user with read access. Its password change must be planned, because sign-in fails until you update it in Prism.
- **LDAPS:** the domain controllers need valid certificates.
- **Ports:** 636, or 3269 for several domains in one forest. See [Ports](../../architecture/ports/).

---

## How sign-in works

```d2
direction: right

u: "User"
p: "Prism"
l: "Local account"
d: "Active Directory"
s: "SAML provider\nEntra ID, Okta, ADFS"
r: "Role check"
ok: "Access"
no: "Signed in, but\nno permission"

u -> p
p -> l
p -> d: "LDAPS"
p -> s: "Prism Central only"
l -> r
d -> r
s -> r
r -> ok: "role found"
r -> no: "no role"
```

Signing in and having access are separate steps. A user with a correct password still sees nothing until a role is assigned. See [Access Control](../access-control/).

| Method | Prism Element | Prism Central |
|---|---|---|
| Local accounts | Yes | Yes |
| Active Directory, OpenLDAP | Yes | Yes |
| SAML with multi-factor sign-in | No | Yes |
| Smart card (CAC) | Yes | Yes |

Multi-factor sign-in comes from your SAML provider, so people should work in Prism Central. Limit who can sign in to Prism Element directly.

---

## Active Directory in Prism Element

1. Go to **Settings → Authentication**.
2. On **Authentication Types**, select **Directory Service**.
3. On **Directory List**, choose **New Directory** and fill in:

| Field | Value |
|---|---|
| Directory Type | Active Directory |
| Name | Any name |
| Domain | `corp.example.com` |
| Directory URL | `ldaps://dc01.corp.example.com:636`, or port `3269` for a global catalog |
| Search Type | **Non Recursive**. Choose **Recursive** only if you use groups inside groups. It can be slow |
| Service Account | `svc-nutanix@corp.example.com` |

4. Save, then add a [role mapping](../access-control/).
5. Test with a normal user in a **private browser window**.

Several forests with a trust between them aren't supported.

```bash
ncli authconfig list-directory
```

## Active Directory in Prism Central

Go to **Admin Center → IAM → IdP Configuration → Add Identity Provider → Active Directory/OpenLDAP**. The fields are the same. You can also add **secondary URLs**, so sign-in keeps working when one domain controller is down.

---

## SAML in Prism Central

Nutanix has tested ADFS, Entra ID, Okta, PingOne, Shibboleth and Keycloak.

1. Go to **Admin Center → IAM → IdP Configuration → Add Identity Provider → SAML Identity Provider**.
2. Enter a name and the attribute names for user name, email and, if you use them, groups. They must match what your provider sends.
3. Import the provider's metadata file.
4. Download the Prism Central metadata and import it at your provider. In pc.7.3 the download only appears after a provider exists. See [KB-19475](https://portal.nutanix.com/kb/000019475).
5. Create an authorization policy for the users or groups.

- The provider must send the **NameID**. Prism Central uses it as the user name.
- Sign-on uses the redirect binding only.
- Entra ID works with SAML, not with LDAP. Nutanix describes it step by step in [KB-16526](https://portal.nutanix.com/kb/16526).

---

## Local accounts

| Account | Where | Use |
|---|---|---|
| `admin` | Prism, CVM and AHV | Emergency access. Keep the password in a vault |
| `nutanix` | CVM and AHV, over SSH | Support and maintenance. It has full rights |
| `root` | AHV | Only when a Nutanix procedure asks for it |

**Change every default password** before a cluster goes into use, including the servers' own management ports (IPMI, iDRAC, iLO).

**Change passwords:**

- **`admin` on Prism Central, CVMs and hosts:** Prism Central → **Infrastructure → Network & Security → System Accounts**. Don't change the AHV `admin` password over SSH.
- **`nutanix` on the CVMs:** run `sudo passwd nutanix` on one CVM. It applies to all CVMs of that cluster.

**Password rules on the CVM:** at least 8 characters, with upper case, lower case, a digit and a special character. It must differ in at least 4 characters, not match the last 5, and not repeat a character more than twice in a row. Five wrong tries within 15 minutes lock the account for 15 minutes. Stricter rules come with [security profiles](../hardening/).

---

## Session timeout

In Prism Central, go to **Admin Center → Settings → UI Settings → Security Settings**. You can set the idle time for yourself and the default for other users. An administrator's idle time can't be longer than one hour.

To end a user's sessions on a cluster at once:

```bash
ncli cluster invalidate-sessions username=<user>
```

---

## When someone can't sign in

| Symptom | Check |
|---|---|
| Nobody from the directory can sign in | The service account: password changed, expired or locked. Update it in Prism |
| Nobody, and it started after a network change | `nc -zv <domain-controller> 636` from a CVM. Check DNS too |
| One user only | "User must change password at next logon" is set. The user has to change it on a domain computer first |
| Sign-in works, but the page is empty or denied | There is no role for the user or group. Compare the group name exactly, including spaces and capitals |
| Users in nested groups fail | The search type is Non Recursive |
| SAML: error after the provider's page | The attribute names or NameID don't match, or the metadata is out of date |
| `admin` is locked | Wait 15 minutes. Find out which script still uses the old password |

If you've lost the Prism `admin` password but still have SSH access to a CVM:

```bash
ncli user reset-password user-name=admin password='<new-password>'
```

This puts the password in the shell history. Change it again in Prism right after you sign in.

---

## Sources

- [Active Directory in Prism Element](https://portal.nutanix.com/page/documents/details?targetId=Nutanix-Security-Guide-v7_6:wc-active-directory-authentication-wc-t.html) and [in Prism Central](https://portal.nutanix.com/page/documents/details?targetId=Nutanix-Security-Guide-v7_6:mul-security-authentication-pc-t.html)
- [SAML providers](https://portal.nutanix.com/page/documents/details?targetId=Nutanix-Security-Guide-v7_5:mul-security-authentication-saml-pc-iam-t.html)
- [CVM password rules](https://portal.nutanix.com/page/documents/details?targetId=Advanced-Admin-AOS:app-nutanix-cvm-password-requirments-c.html)
- [Sign-in problems, KB-3363](https://portal.nutanix.com/kb/3363)

## See also

- [Nutanix — Access Control](../access-control/)
- [Nutanix — Hardening](../hardening/)
