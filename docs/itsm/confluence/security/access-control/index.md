---
tags:
  - confluence
  - security
---
# Confluence — Access Control

```text

### Removing Default "All Logged-In Users" Access

Many spaces default to allowing all logged-in users to view and edit. Restrict this for sensitive spaces:

1. Go to **Space Settings** > **Permissions**.
2. Under **Individual Users / Groups**, find the entry for **confluence-users** or **All logged-in users**.
3. Remove or reduce their permissions to View only.
4. Add explicit group entries for editors.

```

```d2
direction: down

auth: "Access Control\nAuthentication" {shape: rectangle}
audit_space_permissions_via_rest_api: "Audit space permissions via REST API" {shape: rectangle}
check_if_any_spaces_allow_anonymous_: "Check if any spaces allow anonymous access via REST API" {shape: rectangle}
then_for_each_space_key_check_for_an: "Then for each space key, check for anonymous\npermissions:" {shape: rectangle}
trigger_manual_ldap_sync_confluence_: "Trigger manual LDAP sync (Confluence admin)" {shape: rectangle}
administration_user_directories_sync: "Administration > User Directories > Synchronise" {shape: rectangle}
or_via_api: "Or via API" {shape: rectangle}
resources: Protected Resources {shape: cylinder}

auth -> audit_space_permissions_via_rest_api: grants
audit_space_permissions_via_rest_api -> resources: access
auth -> check_if_any_spaces_allow_anonymous_: grants
check_if_any_spaces_allow_anonymous_ -> resources: access
auth -> then_for_each_space_key_check_for_an: grants
then_for_each_space_key_check_for_an -> resources: access
auth -> trigger_manual_ldap_sync_confluence_: grants
trigger_manual_ldap_sync_confluence_ -> resources: access
auth -> administration_user_directories_sync: grants
administration_user_directories_sync -> resources: access
auth -> or_via_api: grants
or_via_api -> resources: access
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
## Audit space permissions via REST API
curl -u admin \
  "https://confluence.example.local/rest/api/space/INFRA/permission" \
  | python3 -m json.tool
```
```yaml
When to use page restrictions:
- HR or salary information within a general IT space
- Security incident pages (restricted to Security team)
- Confidential customer data within a project space
- Draft pages not ready for general viewing
```
```text
Avoid over-restricting individual pages — it creates maintenance overhead.
Prefer separate restricted spaces for consistently sensitive content.
```
```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
## Check if any spaces allow anonymous access via REST API
curl -u admin \
  "https://confluence.example.local/rest/api/space?limit=50" \
  | python3 -m json.tool | grep "key"

## Then for each space key, check for anonymous permissions:
curl -u admin \
  "https://confluence.example.local/rest/api/space/SPACKEY/permission" \
  | python3 -m json.tool | grep -A5 "anonymous"
```
```yaml
AD Group Design for Confluence:
- GG-Confluence-Users          → Maps to: confluence-users (can log in)
- GG-Confluence-Admins         → Maps to: confluence-administrators
- GG-Confluence-INFRA-Editors  → Maps to: confluence-infra-editors
- GG-Confluence-HR-Viewers     → Maps to: confluence-hr-viewers

These AD groups are managed in Active Directory; membership synced to Confluence via LDAP.
```
```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
## Trigger manual LDAP sync (Confluence admin)
## Administration > User Directories > Synchronise

## Or via API
curl -u admin -X PUT \
  "https://confluence.example.local/rest/api/user-directory/1/sync" \
  -H "Content-Type: application/json"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"errorMessages":["User is not authenticated"],"statusCode":401}` | Verify admin credentials are correct; use `curl -u admin` with actual credentials or `-u admin`. |

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
## List System Administrators
curl -u admin \
  "https://confluence.example.local/rest/api/group/confluence-administrators/member?limit=200" \
  | python3 -m json.tool | grep "username"

## List users with Create Space permission
curl -u admin \
  "https://confluence.example.local/rest/api/group/confluence-space-creators/member?limit=200" \
  | python3 -m json.tool | grep "username"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
## Confluence audit log records permission changes, space creation, and admin actions
## Administration > Audit Log > Filter by category: Permissions

## Via REST API — filter for permission-related audit events
curl -u admin \
  "https://confluence.example.local/rest/api/audit?limit=100" \
  | python3 -m json.tool | grep -B2 -A5 "permission"

## Application log — space access errors (403 events)
grep -i "403\|permission denied\|access denied" \
  /var/atlassian/application-data/confluence/logs/atlassian-confluence.log | tail -20
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## See also

- [Confluence — Authentication](../authentication/)
- [Confluence — Hardening](../hardening/)
- [Confluence — Encryption](../encryption/)
