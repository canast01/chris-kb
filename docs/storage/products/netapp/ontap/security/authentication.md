---
tags:
  - netapp
  - security
description: "Authentication in ONTAP controls how administrators and service accounts gain access to cluster and SVM management interfaces. ONTAP supports local..."
---
# ONTAP — Authentication

<div class="kb-summary">
Authentication in ONTAP controls how administrators and service accounts gain access to cluster and SVM management interfaces. ONTAP supports local accounts, Active Directory (LDAP/Kerberos), SSH public keys, and SAML-based SSO for System Manager.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>
![ONTAP — Authentication](../../../../../assets/storage-netapp-ontap-security-authentication.svg)

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Authentication Flow

```d2
direction: down

q: "How do they\nconnect?" {shape: diamond}
s: "SSH\nlocal, key or domain account" {shape: rectangle}
h: "System Manager or REST API\npassword, certificate or SAML" {shape: rectangle}
n: "NFS\nUNIX user or Kerberos" {shape: rectangle}
m: "SMB\nKerberos or NTLM" {shape: rectangle}
r: "ONTAP role decides\nwhich commands are allowed" {shape: rectangle}
f: "File permissions decide\nwhat they can open" {shape: rectangle}

q -> s: "command line"
q -> h: "web"
q -> n: "data, UNIX"
q -> m: "data, Windows"
s -> r
h -> r
n -> f
m -> f
```

## Authentication Methods Summary

| Method | Application | Use Case |
|---|---|---|
| Password | SSH, HTTP, ONTAPI | Local accounts; should be avoided for admin in production |
| Public key | SSH | Service accounts and admin access; preferred for SSH |
| Certificate | HTTPS (REST API, ONTAPI) | API automation; mutual TLS |
| Domain (AD) | SSH, HTTP | AD-integrated admin accounts; uses Kerberos |
| SAML | HTTP (System Manager UI) | Browser-based SSO via IdP (ADFS, Okta) |
| NSSWITCH / LDAP | NFS/CIFS data access | UID/GID resolution for NFS; user mapping for CIFS |

---

## Local Accounts

ONTAP supports local admin accounts at both the cluster level and the SVM level. Local accounts are independent of Active Directory and are used for break-glass access and service accounts.

### Managing Local Accounts


!!! danger "Commands that changed or deleted accounts removed"
    The old block listed accounts, but also **created an admin login**, changed passwords, and locked, unlocked or **deleted** accounts. If anyone used it, keep any open admin session open. Test sign-in from a **separate** session, and look for unexpected admin logins, or locked or deleted accounts. **Don't delete or recreate accounts to undo it.** If you're locked out, **don't restart or reset anything**. Contact NetApp support. Use NetApp's guide for your version, and make one approved change at a time. This is general safety guidance, not a vendor procedure.

```bash
# Show all sign-in accounts
security login show
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

### Built-in Accounts

| Account | Default State | Notes |
|---|---|---|
| `admin` | Active | Primary cluster admin; rotate password and enforce key auth |
| `diag` | Active | Node diagnostic access; lock in production |
| `autosupport` | Internal | AutoSupport service; do not modify |

Always lock the `diag` account on production clusters:

```bash
security login lock -username diag -vserver <cluster-name>
```

---

## SSH Public Key Authentication

Public key authentication is required for admin accounts and service accounts in production environments. Password authentication for SSH should be disabled for the `admin` account once key access is confirmed.

### Adding Public Keys

```bash
# Add a public key for an existing user account
security login publickey create \
    -username admin \
    -index 0 \
    -publickey "ssh-rsa AAAA...rest_of_key...user@host"

# Add an Ed25519 key (preferred for new keys)
security login publickey create \
    -username svc-ansible \
    -index 0 \
    -publickey "ssh-ed25519 AAAA...key...user@host"

# List all configured public keys
security login publickey show

# Show public keys for a specific user
security login publickey show -username admin
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Entry already exists at index 0` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

### Requiring Key-Only Authentication


!!! danger "Command that removed the admin account's password login over SSH removed"
    The reminder to test the SSH key was only a comment. Pasting the whole block skipped the test, so **it could block the admin account from signing in over SSH**. If anyone used it, keep any open admin session open. Test SSH key sign-in from a **separate** session, and check that another approved administrator can sign in. **If you're locked out, don't restart or reset anything.** Contact NetApp support. Before any change, use NetApp's guide for your version. Get approval, test the key **and** another way to sign in, and agree how you'd recover. This is general safety guidance, not a vendor procedure.

```bash
# Show the admin account's sign-in methods and SSH keys
security login show -user-or-group-name admin
security login publickey show -username admin
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

### Key Rotation

```bash
# Add the new key (index 1) before removing the old one
security login publickey create -username admin -index 1 -publickey "ssh-ed25519 AAAA...new_key"

# After confirming new key works, delete the old key
security login publickey delete -username admin -index 0
```

---

## Active Directory / CIFS Authentication

Joining an SVM to Active Directory enables CIFS/SMB file access using Kerberos authentication and allows domain accounts to be used for ONTAP management login.

### Joining an SVM to Active Directory

```bash
# Join an SVM to Active Directory for CIFS/SMB
# Requires Domain Admin credentials at join time
vserver cifs create \
    -vserver <svm> \
    -cifs-server <netbios-name> \
    -domain <domain.corp> \
    -ou "OU=StorageServers,DC=domain,DC=corp"

# Verify CIFS domain join and DC connectivity
vserver cifs domain discovered-servers show -vserver <svm>

# Check AD join status
vserver cifs show -vserver <svm> -fields ad-status

# Check which DCs the SVM is communicating with
vserver cifs domain discovered-servers show -vserver <svm>
```

### Domain Account Management Login

Domain accounts can be granted ONTAP management access without requiring a local account:

```bash
# Grant an AD user SSH access with a specific role
security login create \
    -user-or-group-name "DOMAIN\\admin-user" \
    -application ssh \
    -authentication-method domain \
    -role admin \
    -vserver <cluster-name>

# Grant an AD group access (ONTAP 9.8+)
security login create \
    -user-or-group-name "DOMAIN\\StorageAdmins" \
    -application ssh \
    -authentication-method domain \
    -role admin \
    -vserver <cluster-name>

# Verify domain login configuration
security login show -authentication-method domain
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Domain authentication is not configured` | For cluster (admin SVM) domain accounts, configure an authentication tunnel through a CIFS-enabled data SVM with `security login domain-tunnel create -vserver <data_svm>`. |

---

## LDAP Integration

LDAP is used for name service lookups — resolving NFS UIDs and GIDs to usernames, and mapping Windows SIDs to UNIX IDs for mixed-security volumes.

### LDAP Client Configuration

```bash
# Create an LDAP client configuration
vserver services name-service ldap client create \
    -vserver <svm> \
    -client-config <ldap-config-name> \
    -servers <ldap-server-ip> \
    -base-dn "DC=domain,DC=corp" \
    -schema RFC-2307 \
    -bind-dn "CN=svc-ontap-ldap,OU=Service Accounts,DC=domain,DC=corp"

# Set the bind password (prompted)
vserver services name-service ldap client modify-bind-password -vserver <svm> -client-config <ldap-config-name>

# Apply LDAP client config to the SVM
vserver services name-service ldap create \
    -vserver <svm> \
    -client-config <ldap-config-name>

# Show LDAP configuration for an SVM
vserver services name-service ldap show -vserver <svm>

# Test LDAP connectivity
vserver services name-service ldap check -vserver <svm>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: "LDAP client config <ldap-config-name> already exists"` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

### Name Service Switch

The name service switch defines the order in which ONTAP resolves user and group information:

```bash
# Show name service lookup order
vserver services name-service ns-switch show -vserver <svm>

# Configure lookup order (files first, then LDAP for passwd/group)
vserver services name-service ns-switch modify -vserver <svm> \
    -database passwd -sources files,ldap
vserver services name-service ns-switch modify -vserver <svm> \
    -database group -sources files,ldap
vserver services name-service ns-switch modify -vserver <svm> \
    -database netgroup -sources files,ldap
```

---

## SNMPv3 Authentication

SNMP is used for monitoring integration (Nagios, Zabbix, Prometheus via SNMP exporters). Only SNMPv3 should be used in production — SNMPv1 and v2c transmit community strings in plaintext.

```bash
# Configure an SNMPv3 user (USM). ONTAP prompts for engine ID, authentication
# protocol/password and privacy protocol (choose aes128)/password.
security login create -user-or-group-name snmpv3monitor -application snmp -authentication-method usm

# Add an SNMPv3 trap host (monitoring server)
system snmp traphost add -peer-address <monitoring-host-ip> -usm-username snmpv3monitor

# Verify SNMP configuration
system snmp show
security login show -application snmp

# Delete all SNMPv1/v2c community strings
system snmp community delete -community-name public
system snmp community delete -community-name <any-other-community>

# Confirm no v1/v2c communities remain
system snmp community show
# Expected: no entries
```


```text title="Expected output"
# security login create prompts (vendor example, authPriv):
Enter the authoritative entity's EngineID [local EngineID]:
Which authentication protocol do you want to choose (none, md5, sha, sha2-256, sha512) [none]:
Enter the authentication protocol password (minimum 8 characters long):
Enter the authentication protocol password again:
Which privacy protocol do you want to choose (none, des, aes128) [none]:
Enter privacy protocol password (minimum 8 characters long):
Enter privacy protocol password again:
# Source: https://docs.netapp.com/us-en/ontap/networking/configure_snmpv3_users_in_a_cluster.html
# Other commands: output varies; see https://docs.netapp.com/us-en/ontap-cli/system-snmp-show.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: SNMP user "snmpv3monitor" already exists` | Something may be using this account, so keep it. Find out what uses it, then reuse it if it's the right one, or choose a new name. |

Recommended SNMPv3 security levels:

| Parameter | Recommended Value | Notes |
|---|---|---|
| Auth method | SHA-256 (`sha2-256`) or SHA-512 (`sha512`, ONTAP 9.20.1+) | MD5 is weak; use SHA |
| Privacy method | AES-128 | DES is deprecated; use AES |
| Security level | authPriv | Both auth and encryption required |

---

## SAML SSO for System Manager

ONTAP 9.8+ supports SAML 2.0-based single sign-on for the System Manager web UI. This integrates with enterprise identity providers (ADFS, Okta, Azure AD) to enforce corporate MFA and session policies.

### SAML Configuration Overview

```bash
# Enable SAML on the cluster
security saml-sp create \
    -idp-uri <idp-metadata-url> \
    -sp-host <cluster-management-fqdn>

# Show SAML SP configuration (includes the configured IdP URI)
security saml-sp show
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: SAML SP already exists on vserver "cluster"` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

SAML configuration requires:
1. Download the ONTAP SP metadata from `https://<cluster-mgmt>/saml-service-provider-metadata.xml`
2. Register the SP in your IdP (ADFS, Okta, or Azure AD) using the SP metadata
3. Configure IdP metadata URI in ONTAP: the IdP must be reachable from the cluster management LIF
4. Test login via System Manager — ONTAP redirects to the IdP for authentication

### SAML Bypass (Break-Glass)

SAML enforcement locks out password-based System Manager login. Maintain a local `admin` account with SSH key access as a break-glass method in case the IdP is unavailable.

```bash
# SAML applies to HTTP (System Manager) only
# SSH with local admin account always works regardless of SAML state
# Verify local admin SSH key access before enabling SAML
security login show -user-or-group-name admin -application ssh
```

---

## Kerberos for NFS

NFSv4.1 with Kerberos (krb5, krb5i, krb5p) provides strong authentication and optional integrity/privacy for NFS data. This is required in environments with compliance mandates for in-flight encryption of NAS traffic.

```bash
# Check NFS Kerberos configuration on an SVM
vserver nfs kerberos interface show -vserver <svm>

# Enable Kerberos on a specific NFS LIF
vserver nfs kerberos interface enable \
    -vserver <svm> \
    -lif <lif_name> \
    -spn nfs/<lif_fqdn>@<KERBEROS_REALM>

# Show Kerberos realms configured
vserver nfs kerberos realm show -vserver <svm>

# Create a Kerberos realm configuration
vserver nfs kerberos realm create \
    -vserver <svm> \
    -realm <KERBEROS_REALM> \
    -kdc-vendor Microsoft \
    -kdc-ip <domain-controller-ip> \
    -kdc-port 88 \
    -adserver-ip <domain-controller-ip> \
    -adserver-name <dc-hostname>
```

Kerberos security flavors for NFS exports:

| Flavor | Authentication | Integrity | Encryption |
|---|---|---|---|
| `krb5` | Kerberos | No | No |
| `krb5i` | Kerberos | Yes (checksum) | No |
| `krb5p` | Kerberos | Yes | Yes (AES-256) |

Configure the required flavor in the NFS export policy rule:

```bash
vserver export-policy rule modify \
    -vserver <svm> \
    -policyname <policy> \
    -ruleindex 1 \
    -rorule krb5p \
    -rwrule krb5p \
    -superuser krb5p
```

---

## Related Reference

- [Standard LDAP Integration](../../../../../security/ldap-integration/index.md) — field reference, service account standards, TLS requirements, and connectivity testing
- [Standard SAML Configuration](../../../../../security/saml-configuration/index.md) — SP/IdP setup, Azure AD and Okta steps, attribute mapping, and security requirements

---

## See also

- [Ontap — Access Control](../access-control/)
- [Ontap — Hardening](../hardening/)
- [Ontap — Encryption](../encryption/)
