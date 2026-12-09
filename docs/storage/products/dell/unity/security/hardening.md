---
tags:
  - dell
  - security
description: "Unity XT hardening checklist with read-only uemcli checks: accounts, roles, password policy, TLS, FIPS, SSH, certificates, logging, SNMP, support and OE version."
---
# Unity — Hardening

<div class="kb-summary">
Hardening checklist for Unity XT, with read-only checks from Dell's Unisphere CLI guide: accounts and roles, password and lockout settings, TLS and FIPS, service SSH, certificates, NAS FTP, encryption, remote logging, alert email and SNMP, remote support and OE version.

*Applies to: Unity XT*
</div>

![Unity — Hardening](../../../../../assets/storage-dell-unity-security-hardening.svg)

## Before you begin

Commands, options and values come from Dell's **Unity Unisphere CLI User Guide** (version 5.5.5, Rev. A19, September
2026). Which controls you need is general security advice: follow your own security policy and Dell's security
configuration guide for your OE version. Nothing here was run on a real array.

- **Access:** the **Operator** role (view only) is enough for the checks. Changes need an administrator or security
  administrator account
- **Connection:** replace `<switches>` with your approved connection options, **including `-d <array>`**. See
  [CLI Reference](../operations/cli-reference.md#connect-safely)
- **Change management:** every setting change below is a change. Record the current value first, check the impact,
  and use an approved change window
- **Testing:** test outside production first where you can

## Hardening Checklist

| Area | Control | Check (after `uemcli <switches>`) |
|---|---|---|
| Accounts | One named account per person; no shared administrator accounts | `/user/account show` |
| Accounts | Least privilege: **Operator** for monitoring, **Storage Administrator** for daily storage work | `/user/account show` (`Role`) |
| Accounts | Directory (LDAP) sign-in for people, with a few local break-glass accounts kept in a vault | `/net/ldap show` |
| Passwords | Password length, reuse, expiry and lockout settings (STIG systems) | `/user/account/settings show` |
| Transport | Lowest TLS version is TLS 1.2 or higher | `/sys/security show` (`TLS mode`) |
| Transport | FIPS 140 mode where your policy needs it | `/sys/security show` (`FIPS 140 mode`) |
| Service access | Service SSH turned off when not in use | `/service/ssh show` (needs service user credentials) |
| Service access | Restricted shell for the Service account stays on | `/sys/security show` (`Restricted shell mode`) |
| Certificates | Know which certificates are installed and when they expire | `/sys/cert show` |
| NAS | FTP turned off on NAS servers that don't need it; SFTP instead | `/net/nas/ftp show` |
| Encryption | D@RE, keystore backup, CHAP, NFS Kerberos, SMB encryption | See [Encryption](encryption.md) |
| Logging | Logs sent to your log server | `/sys/rlog show` |
| Alerts | Alert email and SNMP traps go to monitored destinations | `/event/alert/conf show`, `/event/alert/conf/emailto show`, `/event/alert/snmp show` |
| Support | Remote support connection to Dell | `/sys/support/connectivityservices show` |
| Patching | A current OE version that Dell recommends | `/sys/soft/ver show` |

## Accounts and Roles

```text
uemcli <switches> /user/account show    # accounts, their type (local or LDAP) and role
uemcli <switches> /net/ldap show        # LDAP directory settings
```

Dell's guide lists these roles:

| Role | What it's for (Dell's guide) |
|---|---|
| `administrator` | Full administration |
| `storageadmin` | Storage administration |
| `operator` | **View only** |
| `securityadministrator` | Security settings |
| `vmadmin` | Only to register the system as a VASA provider in vCenter |

- Change the default `admin` password at installation. When you set a password with `/user/account`, use the
  `-passwdSecure` form so you're prompted for it. Never type a password in the command
- Keep a small number of local break-glass accounts in your password vault, and review all accounts regularly
- Give scripts and monitoring their own account with the **operator** role

### Password and lockout settings

On systems with STIG enabled, `/user/account/settings` controls password and lockout rules:

| Setting | Range (Dell's guide) | Default when enabled |
|---|---|---|
| Minimum password length (`-passwdMinSize`) | 8–64 | 15 |
| Passwords that can't be reused (`-passwdCount`) | 3–12 | 5 |
| Password lifetime in days (`-passwdPeriod`) | 1–180; not for local admin accounts | 60 |
| Failed sign-ins before lockout (`-maxFailedLogins`) | 1–10 | 3 |
| Idle session timeout in seconds (`-sessionIdleTimeout`) | 1–3600 | 600 |
| Lockout for admin users (`-defaultAdminLockoutEnabled`) | yes or no | no |

```text
uemcli <switches> /user/account/settings show
```

Dell's guide says `/user/account/settings set` isn't valid on systems without STIG enabled.

## Transport Security

```text
uemcli <switches> /sys/security show    # FIPS 140 mode, TLS mode, Restricted shell mode
```

From **Unity OE 5.5**, the default TLS mode is TLSv1.2, with TLS 1.0 and 1.1 disabled. On older OE versions, check it.
Raising it (`/sys/security set -tlsMode TLSv1.2`) is a change. Dell's guide warns it can break replication with
systems on OE versions earlier than 4.3, Unisphere in browsers limited to older TLS, and Unisphere CLI clients 5.0.2 and
earlier. See [Encryption](encryption.md#management-channel-encryption-tls) for an outside check with OpenSSL.

### Certificates

```text
uemcli <switches> /sys/cert show                  # all certificates
uemcli <switches> /sys/cert -type CA show         # trusted CA certificates
```

`/sys/cert` covers certificates for LDAP, KMIP, VASA, vSphere and remote syslog. Replacing the management (Unisphere)
certificate with one from your CA is general good practice; do it in Unisphere, following Dell's documentation for
your OE version.

## Service Access

- **Service SSH:** Dell's guide says `/service/ssh` must be run with **service user credentials**. Keep SSH turned off
  (`/service/ssh set -enabled no`) unless Dell Support or an approved task needs it, and turn it off again afterwards
- **Restricted shell:** `Restricted shell mode` (default `enabled`) limits what the Service account can run over SSH.
  Leave it on

## NAS Protocols

FTP and SFTP in Dell's guide are **NAS server** file services, not management protocols:

```text
uemcli <switches> /net/nas/ftp show    # FTP and SFTP settings per NAS server
```

FTP sends passwords and data in clear text. Turn it off on NAS servers that don't need it
(`/net/nas/ftp -server <nas_id> set -ftpEnabled no`) and use SFTP instead. That's a change: check who uses it first.

## Host Ports

Unused FC and Ethernet ports add exposure. Keep a list of ports in use, check them with `/net/port/fc show` and
`/net/port/eth show`, and leave unused ports unconnected and unzoned. This is general advice.

## Logging and Alerts

```text
uemcli <switches> /sys/rlog show                      # remote logging: Host, Port (default 514), Protocol, Severity
uemcli <switches> /event/alert/conf show              # alert settings
uemcli <switches> /event/alert/conf/emailto show      # alert email recipients
uemcli <switches> /event/alert/snmp show              # SNMP trap destinations
```

- Send logs to your central log server, and include the `audit` and `authentication` categories
- Use **SNMP v3** with `sha` authentication and `aes` privacy rather than v2c community strings. Use the
  `-authPasswordSecure` and `-privPasswordSecure` forms so you're prompted for passwords
- Send `critical` and `error` alerts to a monitored mailbox or on-call system

## Remote Support

```text
uemcli <switches> /sys/support/connectivityservices show   # Dell Technologies Connectivity Services
```

Remote support lets Dell receive alerts and service data. Check the network rules against Dell's connectivity
documentation for your OE version.

## OE Patching

```text
uemcli <switches> /sys/soft/ver show    # installed and candidate versions
```

Check Dell's release notes and the Unity OE version matrix for the version Dell currently recommends, and plan
upgrades through change management. See [Install and Upgrade](../operations/install-upgrade.md).

## Verify

- Every control in the checklist was checked on the right array (`/sys/general show` shows its name and serial number)
- Differences from your security policy are recorded, with an owner and a date
- No password was typed on a command line while checking or changing settings

---

## See also

- [Unity — Authentication](../authentication/)
- [Unity — Access Control](../access-control/)
- [Unity — Encryption](../encryption/)
