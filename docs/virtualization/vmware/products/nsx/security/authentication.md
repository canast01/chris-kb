---
tags:
  - nsx
  - nsx-4
  - security
  - vmware
---
# NSX — Authentication

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
![NSX — Authentication](../../../../../assets/virtualization-vmware-nsx-security-authentication.svg)

## API Authentication Flow

```plantuml
@startuml
skinparam sequenceMessageAlign center

participant "API Client" as Client
participant "NSX Manager" as NSX
participant "VIDM / LDAP\n(external IdP)" as IdP

Client -> NSX: POST /api/session/create\n(Basic Auth: admin:password)
NSX -> IdP: Validate credentials + roles
IdP --> NSX: Auth OK + role assignments
NSX --> Client: 200 OK\nSet-Cookie: JSESSIONID\nX-XSRF-TOKEN: <token>

note over Client: Subsequent API calls must include\nboth Cookie and X-XSRF-TOKEN header

Client -> NSX: GET /api/v1/transport-nodes\n(Cookie + X-XSRF-TOKEN)
NSX --> Client: 200 OK + node list

Client -> NSX: POST /api/session/destroy\n(Cookie + X-XSRF-TOKEN)
NSX --> Client: 200 OK — session invalidated
@enduml
```

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  -X PUT \
  -H "Content-Type: application/json" \
  -d '{
    "api_failed_auth_lockout_period": 900,
    "api_failed_auth_reset_period": 900,
    "api_max_requests": 100,
    "cli_failed_auth_lockout_period": 900,
    "cli_max_auth_failures": 5,
    "minimum_password_length": 20
  }' \
  "https://<nsx-manager>/api/v1/node/aaa/auth-policy"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  -X POST \
  "https://<nsx-manager>/policy/api/v1/aaa/ldap-identity-sources/<ldap-source-id>/search?filter_value=nsxadmin"

# Expected: returns the matching user object from AD
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Assign Enterprise Admin role to an AD group
curl -s --cacert "$CA" -u admin \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{
    "roles": [{
      "role": "enterprise_admin"
    }],
    "name": "CN=NSX-Admins,OU=Groups,DC=corp,DC=local",
    "type": "remote_group",
    "identity_source_type": "LDAP",
    "identity_source_id": "<ldap-source-id>"
  }' \
  "https://<nsx-manager>/api/v1/aaa/role-bindings"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `{"httpStatus":400,"error_code":10001,"error_message":"Invalid identity_source_id"}` | Confirm the LDAP source ID exists by running `curl -s --cacert "$CA" -u admin https://<nsx-manager>/policy/api/v1/aaa/ldap-identity-sources` and use the correct ID. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  "https://nsx-manager.example.local/api/v1/cluster/status"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
read -rsp 'NSX admin password: ' NSX_PASS; echo   # typed, not saved in shell history
D=$(mktemp -d)   # private folder for the session cookie. Not /tmp, which other users can read
# Create session (returns Set-Cookie and X-XSRF-TOKEN headers)
printf '%s' "$NSX_PASS" | curl -s --cacert "$CA" \
  -X POST \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "j_username=admin" --data-urlencode "j_password@-" \
  -c "$D/session.txt" -D "$D/headers.txt" \
  "https://nsx-manager.example.local/api/session/create"

# Use session cookie and the X-XSRF-TOKEN value for subsequent requests
curl -s --cacert "$CA" \
  -b "$D/session.txt" \
  -H "X-XSRF-TOKEN: <X-XSRF-TOKEN value from $D/headers.txt>" \
  "https://nsx-manager.example.local/api/v1/cluster/status"

# Invalidate session when done
curl -s --cacert "$CA" \
  -X POST \
  -b "$D/session.txt" \
  -H "X-XSRF-TOKEN: <X-XSRF-TOKEN value from $D/headers.txt>" \
  "https://nsx-manager.example.local/api/session/destroy"
unset NSX_PASS; rm -rf "$D"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Generate client key and CSR
openssl req -newkey rsa:2048 -nodes \
  -keyout nsx-automation.key \
  -out nsx-automation.csr \
  -subj "/CN=nsx-automation/O=corp"

# Submit CSR to internal CA and get certificate (nsx-automation.crt)

# Register the certificate with NSX Manager
curl -s --cacert "$CA" -u admin \
  -X POST \
  -H "Content-Type: application/json" \
  -d "{
    \"pem_encoded\": \"$(cat nsx-automation.crt | awk '{printf \"%s\\\\n\", $0}')\"
  }" \
  "https://nsx-manager.example.local/api/v1/trust-management/certificates?action=import"

# Bind the certificate to a principal identity (service account)
curl -s --cacert "$CA" -u admin \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{
    "name": "automation-account",
    "node_id": "automation-host-01",
    "role": "network_engineer",
    "certificate_id": "<cert-id-from-above>",
    "is_protected": true
  }' \
  "https://nsx-manager.example.local/api/v1/trust-management/principal-identities"

# Use certificate for API calls (no password needed)
curl -s --cacert "$CA" \
  --cert nsx-automation.crt \
  --key nsx-automation.key \
  "https://nsx-manager.example.local/api/v1/cluster/status"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# Enable audit log export (NSX Manager CLI)
nsxcli
set logging-server 10.0.0.100:6514 proto tls level info serverca <siem-ca-file>
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | Duplicate logging server entry | Check existing entries with `get logging-servers`; remove an entry by repeating its host, port, proto and level in the delete command. |
    | `Error: TLS certificate validation failed for server 10.0.0.100:6514` | Copy the SIEM server's CA certificate to the node and pass it with the `serverca <filename>` option of `set logging-server`. |

```bash
# View recent auth events on NSX Manager node
tail -100 /var/log/vmware/nsx-manager/audit.log | grep -i "login\|auth\|role"
```

## Before you begin

- **Access:** vCenter Administrator role
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## See also

- [NSX — Access Control](../access-control/)
- [NSX — Hardening](../hardening/)
