---
title: LDAP over TLS
tags:
  - networking
description: "Protect LDAP in Active Directory: certificates for domain controllers, trust on clients, LDAP signing and channel binding, and how to turn them on safely."
---

# LDAP over TLS

<div class="kb-summary">
Protecting LDAP takes three things: a certificate on every domain controller, LDAP signing, and channel binding. Find the old clients first, then turn on the requirements.

*Applies to: Active Directory (Windows Server 2019 to 2025) · Linux clients with OpenLDAP*
</div>

```d2
direction: down

c: "1. Certificate on\nevery domain controller"
t: "2. Clients trust the CA\nand use LDAPS or Kerberos"
l: "3. Watch the events\n2887, 2889, 3039, 3074, 3075"
q: "Old clients left?" {shape: diamond}
f: "Fix them one by one"
r: "4. Require signing\nand channel binding"

c -> t -> l -> q
q -> f: "Yes"
f -> l
q -> r: "No"
```

## What protects against what

| Protection | Works on | Stops |
|---|---|---|
| TLS (636, or StartTLS) | Everything | Reading along and changing data |
| Signing | Kerberos and NTLM sign-ins **without** TLS | Changing data on the way |
| Channel binding | Kerberos and NTLM sign-ins **inside** TLS | Passing on a sign-in to another connection (relay) |

A simple bind inside TLS isn't affected by either requirement and keeps working.

## Certificate for a domain controller

It needs all of these:

- The full server name, such as `dc01.corp.example.com`, in the subject alternative name
- The purpose **Server Authentication** (1.3.6.1.5.5.7.3.1)
- A private key, in the **computer's** personal certificate store
- A CA that the clients trust

With an enterprise CA and auto-enrollment, domain controllers get and renew it by themselves. If clients use an alias such as `ldap.corp.example.com`, that name has to be in the certificate too.

```powershell
# On the domain controller
Get-ChildItem Cert:\LocalMachine\My |
  Where-Object { $_.EnhancedKeyUsageList.ObjectId -contains "1.3.6.1.5.5.7.3.1" } |
  Select-Object Subject, NotAfter, HasPrivateKey, Thumbprint
```

If several certificates fit, the one that Windows picks may surprise you. Remove old ones after you've checked that nothing else uses them.

```bash
# What clients really get
openssl s_client -connect dc01.corp.example.com:636 -servername dc01.corp.example.com </dev/null 2>/dev/null |
  openssl x509 -noout -subject -issuer -enddate -ext subjectAltName
```

## Trust on Linux clients

```bash
# RHEL
sudo cp corp-root-ca.crt /etc/pki/ca-trust/source/anchors/
sudo update-ca-trust

# Ubuntu and Debian. The file name must end with .crt
sudo cp corp-root-ca.crt /usr/local/share/ca-certificates/
sudo update-ca-certificates
```

If `ldapsearch` still doesn't trust it, look for `TLS_CACERT` in `/etc/openldap/ldap.conf` (RHEL) or `/etc/ldap/ldap.conf` (Ubuntu).

!!! danger "Don't turn the check off"
    `TLS_REQCERT never`, or "ignore certificate errors" in an application, removes the protection: anyone in between can pretend to be your server and collect passwords. It's all right for one test with a test account. Never leave it that way.

## Signing

| Version | Default on a domain controller |
|---|---|
| Windows Server 2022 and earlier | Not required |
| Windows Server 2025, new forest | **Required** |
| Upgrade to Windows Server 2025 | An existing policy stays. Without one, signing is required |

Set it by Group Policy on the domain controllers, not in the registry, or the policy overwrites it:

1. Open the **Default Domain Controllers Policy** or your own policy for them.
2. Go to **Computer Configuration > Policies > Windows Settings > Security Settings > Local Policies > Security Options**.
3. Set **Domain controller: LDAP server signing requirements** to **Require signing**.
4. On Windows Server 2025, look at **LDAP server signing requirements enforcement** too. It takes precedence over the first one.

After that, domain controllers refuse simple binds without TLS, and Kerberos or NTLM binds without signing. [Find those clients first](../binds/index.md#find-clients-with-unsafe-binds).

## Channel binding

Policy **Domain controller: LDAP server channel binding token requirements**:

| Value | Meaning |
|---|---|
| Never (0) | Not checked. Default up to Windows Server 2022 |
| When supported (1) | Clients that can do it must do it. Default in new Windows Server 2025 forests |
| Always (2) | Everyone must do it |

Go to **When supported** first. Watch the events for a few weeks, and only then choose **Always**.

## Events

All are in the log **Directory Service** on the domain controllers.

| Event | Meaning |
|---|---|
| 2886 | Reminder: signing isn't required |
| 2887 | Number of unsafe binds in 24 hours that were **allowed** |
| 2888 | Number in 24 hours that were **refused** |
| 2889 | One unsafe bind, with address and account. Needs logging level 2 |
| 3039 | A client failed the channel binding check |
| 3074, 3075 | A client **would** fail, or sends nothing. Needs logging level 2 |

## Test

```bash
# Encrypted: must work
ldapsearch -x -H ldaps://dc01.corp.example.com -D "svc-ldap@corp.example.com" -W -b "" -s base
```

To test that signing is enforced, use a throwaway account in a lab: a simple bind on port 389 has to fail with "Strong(er) authentication required (8)". Its password crosses the network as readable text, so never use a real account for this.

## Sources

- [Microsoft: LDAP signing overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/ldap-signing)
- [Microsoft: LDAP channel binding](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/ldap-channel-binding)
- [Microsoft: Configure LDAP signing](https://learn.microsoft.com/en-us/windows-server/identity/manage-ldap-signing-group-policy)

## See also

- [Binds](../binds/index.md)
- [Ports](../ports/index.md)
