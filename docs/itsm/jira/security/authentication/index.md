---
tags:
  - jira
  - security
---
# Jira — Authentication

```xml
<!-- atlassian-user.xml snippet for LDAP (Data Center) -->
<directory type="com.atlassian.crowd.directory.ActiveDirectory">
  <attribute name="ldap.url" value="ldaps://dc.corp.example.com:636"/>
  <attribute name="ldap.userdn" value="CN=jira-svc,OU=ServiceAccounts,DC=corp,DC=example,DC=com"/>
  <attribute name="ldap.password" value="ENCRYPTED_PASSWORD"/>
  <attribute name="ldap.basedn" value="DC=corp,DC=example,DC=com"/>
  <attribute name="ldap.usersdn" value="OU=Users,DC=corp,DC=example,DC=com"/>
  <attribute name="ldap.groupsdn" value="OU=Groups,DC=corp,DC=example,DC=com"/>
  <attribute name="ldap.usessl" value="true"/>
</directory>
```

```properties
# jira-config.properties — require SAML, disable local login
jira.saml.sso.loginpath.exclude=/rest/,/secure/Dashboard.jspa
jira.saml.sso.force=true
```
```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Generate at: https://id.atlassian.com/manage-profile/security/api-tokens

# Test API token authentication
curl -u user@corp.example.com \
  -H "Accept: application/json" \
  "https://your-org.atlassian.net/rest/api/3/myself"

# List Jira projects
curl -u user@corp.example.com \
  "https://your-org.atlassian.net/rest/api/3/project/search" | jq '.values[].key'
```

```text title="Expected output"
{
  "self": "https://your-org.atlassian.net/rest/api/3/user?accountId=557058%3A12a4c8f9-3e2b-41d0-9c7a-8f2e1b3d5c9a",
  "accountId": "557058:12a4c8f9-3e2b-41d0-9c7a-8f2e1b3d5c9a",
  "emailAddress": "user@corp.example.com",
  "displayName": "John Smith",
  "active": true,
  "timeZone": "America/New_York",
  "accountType": "atlassian"
}
PROJ
INFRA
SECOPS
DEVOPS
PLATFORM
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to your-org.atlassian.net port 443: Connection refused` | Replace `your-org` with your actual Jira instance subdomain (e.g., `mycompany` in `mycompany.atlassian.net`). |
    | `{"errorMessages":["Authentication failed. Invalid username, password, or API token."]}` | Verify the API token is valid and not expired by regenerating it at https://id.atlassian.com/manage-profile/security/api-tokens. |
    | `jq: command not found` | Install jq with `apt-get install jq` (Debian/Ubuntu) or `brew install jq` (macOS), or pipe to `grep` instead. |
```bash
read -rsp 'admin password or API token: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s -K <(printf 'user = "admin:%s"\n' "$PW") "$@"; }
# Create a PAT via REST API
api \
  -H "Content-Type: application/json" \
  -X POST \
  "https://jira.corp.example.com/rest/pat/latest/tokens" \
  -d '{
    "name": "CI Pipeline Token",
    "expirationDuration": 90
  }'

# List all tokens for a user
api \
  "https://jira.corp.example.com/rest/pat/latest/tokens"

# Revoke a token by ID
api \
  -X DELETE \
  "https://jira.corp.example.com/rest/pat/latest/tokens/{tokenId}"
unset PW
```
```xml
<!-- web.xml session configuration -->
<session-config>
  <session-timeout>480</session-timeout>
  <cookie-config>
    <http-only>true</http-only>
    <secure>true</secure>
  </cookie-config>
  <tracking-mode>COOKIE</tracking-mode>
</session-config>
```

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "User / Service" as USR
participant "Jira" as SVC
participant "Identity Provider\n(LDAP / OIDC / AD)" as IDP
participant "Token / Session Store" as TOKEN

USR -> SVC: Authentication request
SVC -> IDP: Validate credentials
IDP --> SVC: Identity confirmed
SVC -> TOKEN: Issue session token
TOKEN --> SVC: Token granted
SVC --> USR: Access allowed

@enduml
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [Jira — Access Control](../access-control/)
- [Jira — Hardening](../hardening/)
- [Jira — Encryption](../encryption/)
