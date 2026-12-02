---
tags:
  - dell
  - security
description: "Authentication reference covering Authentication Overview, Unisphere — Active Directory Integration, NAS Server — Active Directory Domain Join, NAS Server..."
---
# Unity — Authentication

<div class="kb-summary">
Authentication reference covering Authentication Overview, Unisphere — Active Directory Integration, NAS Server — Active Directory Domain Join, NAS Server — NFS with Kerberos, LDAP for NFS UID/GID Mapping and 4 more sections.

*Applies to: Unity XT*
</div>

!!! danger "Don't rely on the Unity commands on this page"
    Some of the commands use paths that **aren't in Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19, September 2026)**. Other versions weren't checked. Even when a path is in the guide, the options and sample output here may be wrong. If a health check or script ignores an error, a problem can look healthy. **Don't copy commands or scripts from this page.** Use Unisphere or Dell's guide for your version.

![Unity — Authentication](../../../../../assets/storage-dell-unity-security-authentication.svg)

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Authentication Overview

Dell Unity supports two authentication pathways that serve distinct purposes:

![Authentication Overview](../../../../../assets/storage-dell-unity-security-authentication-mermaid-svg.svg)

| Authentication Target | Mechanism | Purpose |
|---|---|---|
| Unisphere management access | Local accounts or LDAP/AD group mapping | Administrators log in to Unisphere GUI, REST API, and uemcli |
| NAS server (CIFS/SMB) | Active Directory domain join per NAS server | Kerberos / NTLM authentication for SMB shares |
| NAS server (NFS with Kerberos) | AD domain join + NFS Kerberos configuration | Secure NFS v4 with identity verification |
| iSCSI initiator authentication | CHAP (one-way or mutual) | Authenticate iSCSI hosts before LUN access is granted |

## Unisphere — Active Directory Integration

Integrate Unisphere with Active Directory to allow AD users to log in to Unisphere using their domain credentials. Users are mapped to Unity roles based on their AD group membership.

### Configuration (Unisphere GUI)

1. Navigate to **Settings > Access > Directory Services**.
2. Click **Add Directory Service**.
3. Enter the LDAP/AD server address, base DN, bind account credentials, and role group mappings.
4. Click **Test Connection** to verify reachability and bind authentication.
5. Save the configuration.

### Configuration (UEMCLI)


!!! danger "Commands with a sample password removed"
    A password typed in a command can be saved in shell history. Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19, September 2026) lists options that prompt for it instead, such as `-passwdSecure` for `/user/account`. Check the exact command and options for your version, or use Unisphere. Before any sign-in change, make sure another administrator can sign in. If you used a real password in the old command, or the sample password on a real system, change it and tell the security team. The safety advice is general guidance, not a Dell procedure.

### Protocol Recommendations

| Protocol | Port | Notes |
|---|---|---|
| LDAP | 389 | Clear-text; acceptable only on isolated management networks |
| LDAPS | 636 | Encrypted LDAP over TLS; recommended for all environments |
| LDAP + StartTLS | 389 | Upgrades plain LDAP to TLS; use if LDAPS is not supported |

Use LDAPS (LDAP over TLS, port 636) or StartTLS for all directory service connections. Plain LDAP transmits bind credentials unencrypted and must not be used on shared networks.

## NAS Server — Active Directory Domain Join

Each NAS server on Unity must be individually joined to the Active Directory domain to enable CIFS/SMB authentication (Kerberos and NTLM). The NAS server creates a computer account in AD at the specified OU.


!!! danger "Commands that could remove access or logging removed"
    They mixed setup commands with ones that removed accounts, roles, the Active Directory connection or security logging. **Don't put passwords in commands**, because they can be saved in shell history. Before any change, record the current settings, make sure another administrator can sign in, and have a tested way to undo it. Get approval from the security team, then use Unisphere or Dell's guide for your version. If you used a real password in one of the old commands, or a sample password on a real system, change it and tell the security team. The safety advice is general guidance, not a Dell procedure.

### Pre-requisites for AD Domain Join

- The NAS server must have a file interface IP configured and reachable.
- DNS on the NAS server must resolve the AD domain name and domain controllers.
- The bind account must have permission to create computer objects in the specified OU. A dedicated delegated account with only `Create Computer Objects` in the target OU is preferred over using a Domain Admin account.
- Time synchronisation: the NAS server must have NTP configured and synchronised. Kerberos requires clock skew to be under 5 minutes between the NAS server and domain controllers.

```bash
# Confirm NTP is configured on the array
uemcli -d <ip> -u admin /sys/ntp show

# Confirm DNS resolves the AD domain from the NAS server perspective
# (done via NAS server network configuration — check DNS settings on the NAS server)
uemcli -d <ip> -u admin /net/nas/if show -detail | grep -i dns
```


```text title="Expected output"
NTP Server:             ntp.company.local
NTP Server IP:          10.20.30.40
NTP Status:             SYNCHRONIZED
Last Update:            2024-01-15 14:32:18
Stratum:                2
Offset (ms):            0.234

DNS Server 1:           10.20.1.10
DNS Server 2:           10.20.1.11
DNS Domain:             corp.internal
DNS Search Domains:     corp.internal, subsidiary.local
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Connection refused` | Verify the Unity array IP address is correct and the management interface is reachable with `ping <ip>`. |
    | `Error: Authentication failed for user 'admin'` | Confirm the admin credentials are correct and the user has sufficient privileges to query system settings. |
## NAS Server — NFS with Kerberos

NFS v4 with Kerberos provides strong identity verification for NFS mounts — the NFS client is authenticated by the KDC (AD domain controller) before access is granted. This is required for environments where NFS traffic crosses untrusted networks or where NFS root squash alone is insufficient.

```bash
# Configure Kerberos on an NFS export
# First: ensure the NAS server is joined to AD (see above)
# Then create the NFS export with Kerberos security

uemcli -d <ip> -u admin /prot/nfs create \
    -server <nas_id> \
    -fs <fs_id> \
    -path / \
    -securityFlavors krb5i    # Options: sys, krb5, krb5i, krb5p

# Security flavour reference:
# sys    — AUTH_SYS (UID/GID mapping, no Kerberos)
# krb5   — Kerberos authentication only (no integrity or privacy)
# krb5i  — Kerberos authentication + data integrity (recommended)
# krb5p  — Kerberos authentication + integrity + encryption (highest security)
```


```text title="Expected output"
Creation of NFS export started.
NFS export created successfully.
Export path: /
Security flavors: krb5i
NAS Server ID: nas_001
File System ID: fs_pool_01
Export ID: nfs_export_12847
Status: Ready
Kerberos realm: CORP.LOCAL
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: NAS server <nas_id> is not joined to Active Directory` | Verify the NAS server is domain-joined by running `uemcli -d <ip> -u admin /sys/domain show` and join to AD if needed before creating the export. |
    | `Error: File system <fs_id> does not exist or is not accessible` | Confirm the file system exists and is online using `uemcli -d <ip> -u admin /stor/pool show -pool <pool_id>` before attempting export creation. |
    | `Error: Kerberos keytab not configured on NAS server` | Generate and import the Kerberos keytab on the NAS server using `uemcli -d <ip> -u admin /prot/nfs/krb5 create -server <nas_id> -realm <realm_name>` before creating the export. |
On the Linux NFS client side, install `krb5-user` and `nfs-common`, configure `/etc/krb5.conf` to point to the AD domain controllers, and obtain a Kerberos TGT (`kinit`) before mounting:

```bash
# Linux client — mount NFS export with Kerberos integrity
mount -t nfs4 -o sec=krb5i <nas-ip>:/export/path /mnt/target
```


```text title="Expected output"
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `mount.nfs4: access denied by server while mounting <nas-ip>:/export/path` | Verify the NFS export permissions on the Dell Unity array and ensure the client's Kerberos principal is listed in the export ACL. |
    | `mount.nfs4: No such file or directory` | Confirm the export path exists on the NAS and the mount target directory (`/mnt/target`) exists on the client with `mkdir -p /mnt/target`. |
    | `GSSAPI: Credentials have expired` | Renew the Kerberos ticket on the client using `kinit <username>` before attempting the mount. |
## LDAP for NFS UID/GID Mapping

For NFS environments without Active Directory, Unity NAS servers can use LDAP for UID/GID resolution. This maps NFS client UIDs and GIDs to directory service identities.


!!! danger "Commands with a sample password removed"
    A password typed in a command can be saved in shell history. Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19, September 2026) lists options that prompt for it instead, such as `-passwdSecure` for `/user/account`. Check the exact command and options for your version, or use Unisphere. Before any sign-in change, make sure another administrator can sign in. If you used a real password in the old command, or the sample password on a real system, change it and tell the security team. The safety advice is general guidance, not a Dell procedure.

## Local Authentication

For environments without LDAP or AD, Unity management uses local accounts. Local authentication is always available as a fallback even when directory services are configured.


!!! danger "Commands with a sample password removed"
    A password typed in a command can be saved in shell history. Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19, September 2026) lists options that prompt for it instead, such as `-passwdSecure` for `/user/account`. Check the exact command and options for your version, or use Unisphere. Before any sign-in change, make sure another administrator can sign in. If you used a real password in the old command, or the sample password on a real system, change it and tell the security team. The safety advice is general guidance, not a Dell procedure.

## Audit Logging

Unity OE records all administrative actions — login, logout, configuration changes, and alert acknowledgements — in an audit log available in the Unisphere event viewer and via syslog.

### Viewing the Audit Log (Unisphere)

Navigate to **System > Events** in Unisphere. Filter by:
- **Type**: Administrative (shows all config changes) or Security (shows authentication events).
- **Time range**: narrow to the window of interest.
- **User**: filter by a specific user account to review their actions.

### Audit Log via UEMCLI

```bash
# View recent audit events
uemcli -d <ip> -u admin /event/audit show

# View all system events including authentication
uemcli -d <ip> -u admin /event/syslog show

# Filter alerts by severity for security events
uemcli -d <ip> -u admin /prac/alert show | grep -i "auth\|login\|fail"
```


```text title="Expected output"
Event ID: 12847
Timestamp: 2024-01-15 14:32:18
User: admin
Action: Login
Source IP: 192.168.1.105
Status: Success

Event ID: 12846
Timestamp: 2024-01-15 14:28:52
User: service_account
Action: Configuration Change
Source IP: 10.0.50.22
Status: Success

Event ID: 12845
Timestamp: 2024-01-15 13:45:10
User: readonly_user
Action: Login
Source IP: 192.168.1.110
Status: Success

---

Alert ID: SEC-4521
Severity: Warning
Message: Failed login attempt detected
Timestamp: 2024-01-15 12:15:33
Source: 192.168.1.200

Alert ID: SEC-4519
Severity: Critical
Message: Authentication service restart
Timestamp: 2024-01-15 11:02:47
Source: Local

Alert ID: SEC-4518
Severity: Warning
Message: Login timeout threshold exceeded
Timestamp: 2024-01-15 10:30:15
Source: 192.168.1.205
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Connection refused on <ip>:443` | Verify the storage array IP is reachable and the management interface is responding with `ping <ip>` and check firewall rules. |
    | `Error: Authentication failed for user admin` | Confirm the admin credentials are correct and the account is not locked by running `uemcli -d <ip> -u admin /user show`. |
    | `Error: Command not found: uemcli` | Install the EMC CLI tools or verify the installation path is in your system PATH environment variable. |
### Syslog Forwarding for SIEM Integration

Forward Unity audit events to a central SIEM for long-term retention, correlation, and alerting:


!!! danger "Commands that could remove access or logging removed"
    They mixed setup commands with ones that removed accounts, roles, the Active Directory connection or security logging. **Don't put passwords in commands**, because they can be saved in shell history. Before any change, record the current settings, make sure another administrator can sign in, and have a tested way to undo it. Get approval from the security team, then use Unisphere or Dell's guide for your version. If you used a real password in one of the old commands, or a sample password on a real system, change it and tell the security team. The safety advice is general guidance, not a Dell procedure.

### Audit Retention Requirements

| Standard | Minimum Retention |
|---|---|
| PCI DSS | 1 year (3 months immediately accessible) |
| SOX | 7 years |
| HIPAA | 6 years |
| General best practice | 90 days online, 1 year archived |

Ensure the syslog destination retains data for the required period. Unity's internal event log has limited storage and should not be relied upon as the sole audit record.

## REST API Authentication

The Unisphere REST API supports two authentication methods:

**Basic Authentication** — Suitable for single requests:

```bash
CA=/path/to/sp-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# GET with Basic auth (authenticate on every request)
curl --cacert "$CA" -u admin \
    -H "X-EMC-REST-CLIENT: true" \
    "https://<sp-ip>/api/types/system/instances"
```


```text title="Expected output"
{
  "content": [
    {
      "id": "0",
      "name": "UNITY-SP-001",
      "model": "Unity 380",
      "serialNumber": "APM00123456789",
      "softwareVersion": "5.1.0.0.5.007",
      "health": {
        "value": 0,
        "descriptionIds": [
          "ALRT_SYSTEM_OK"
        ]
      },
      "currentPower": 2847,
      "avgPower": 2756,
      "isEULAAccepted": true,
      "isUpgradeComplete": true
    }
  ]
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (401) Unauthorized` | Verify the admin password is correct; use `-u admin:$(echo -n 'password' | jq -sRr @uri)` for special chars. |
    | `curl: (7) Failed to connect to <sp-ip> port 443: Connection refused` | Confirm the Storage Processor IP is correct and reachable; test with `ping <sp-ip>` or verify the management network is configured. |
**Session Authentication** — Recommended for scripts making multiple requests:

```bash
CA=/path/to/sp-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Step 1 — authenticate and save session cookie
curl -c cookie.txt --cacert "$CA" \
    -u admin \
    -H "X-EMC-REST-CLIENT: true" \
    "https://<sp-ip>/api/types/loginSessionInfo/instances"

# Step 2 — extract CSRF token from cookie and use for subsequent requests
CSRF=$(grep "EMC-CSRF-TOKEN" cookie.txt | awk '{print $7}')

curl -b cookie.txt --cacert "$CA" \
    -H "X-EMC-REST-CLIENT: true" \
    -H "EMC-CSRF-TOKEN: $CSRF" \
    "https://<sp-ip>/api/types/pool/instances?fields=name,sizeTotal,health"
```


```text title="Expected output"
{
  "content": [
    {
      "id": "0",
      "username": "admin",
      "isPasswordChangeRequired": false,
      "sessionId": "5f8c3a2b-9e1d-47f6-8b2c-1a4d6e9f3c5b",
      "creationTime": 1699564823000,
      "expirationTime": 1699568423000
    }
  ]
}
{
  "content": [
    {
      "id": "pool_1",
      "name": "SAS_Pool_01",
      "sizeTotal": 109951162777600,
      "health": {
        "value": 0
      }
    },
    {
      "id": "pool_2",
      "name": "NL_SAS_Pool_02",
      "sizeTotal": 219902325555200,
      "health": {
        "value": 0
      }
    },
    {
      "id": "pool_3",
      "name": "SSD_Pool_03",
      "sizeTotal": 54975581388800,
      "health": {
        "value": 0
      }
    }
  ]
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `grep: EMC-CSRF-TOKEN: No such file or directory` | Verify the cookie.txt file was created successfully in Step 1 by checking `cat cookie.txt` and confirm the login credentials are correct. |
    | `"error": "The CSRF token is invalid or expired"` | Ensure the CSRF token extraction uses the correct field position with `awk '{print $7}'` and re-run Step 1 to obtain a fresh token if the session has expired. |
REST API sessions expire after the configured session timeout (default 30 minutes of inactivity). Service accounts used for automation should use session authentication to avoid repeated credential transmission.
---

## Related Reference

- [Standard LDAP Integration](../../../../../security/ldap-integration/index.md) — field reference, service account standards, TLS requirements, and connectivity testing

---

## See also

- [Unity — Access Control](../access-control/)
- [Unity — Hardening](../hardening/)
- [Unity — Encryption](../encryption/)
