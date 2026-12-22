---
tags:
  - azure
description: "Enterprise applications in Microsoft Entra ID represent the service principal for an application within your tenant. They are created automatically when..."
---
# Enterprise Applications

<div class="kb-summary">
Enterprise applications in Microsoft Entra ID represent the service principal for an application within your tenant. They are created automatically when an app registration is made or when a third-party SaaS app is added from the gallery.

*Applies to: Azure*
</div>

## Enterprise Application SSO Flow

```mermaid
sequenceDiagram
    participant user as User
    participant browser as Browser
    participant entra as Entra ID
    participant app as Enterprise Application (SaaS)

    user->>browser: Access SaaS app URL
    browser->>app: SAML / OIDC redirect
    app->>entra: Authentication request
    entra->>entra: Evaluate CA policies + MFA
    entra-->>browser: SAML Assertion / OIDC token
    browser->>app: Submit assertion / token
    app-->>user: Logged in (SSO)
```

## Viewing and Managing Enterprise Applications


!!! danger "Commands that changed users, apps or access removed"
    The old block listed enterprise applications, but also changed and **deleted** them. Deleting one could stop people or systems signing in. If anyone used it, ask the identity, security and app teams to check the affected users, apps, groups, roles and sign-in logs. **Don't delete, recreate or reset anything to undo it.** Use Microsoft's guide, and make one approved change at a time. Find out what uses each account or app first, and make sure another administrator can sign in. This is general safety guidance.

```bash
# Show one enterprise application
az ad sp show --id <app-id>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

## SSO Configuration

Single Sign-On (SSO) for enterprise applications can be configured as SAML, OIDC, or password-based. SAML SSO and OIDC are managed through the portal or Microsoft Graph.

```bash
# Get the SSO configuration for an enterprise application
az rest \
  --method GET \
  --url "https://graph.microsoft.com/v1.0/servicePrincipals/<sp-object-id>?$select=preferredSingleSignOnMode,samlSingleSignOnSettings,replyUrls"

# Set preferred SSO mode to SAML
az rest \
  --method PATCH \
  --url "https://graph.microsoft.com/v1.0/servicePrincipals/<sp-object-id>" \
  --body '{"preferredSingleSignOnMode": "saml"}'
```

### SSO Mode Comparison

| SSO Mode | Protocol | Typical Use |
|---|---|---|
| OIDC (OpenID Connect) | OAuth 2.0 / OIDC | Modern apps, first-party integrations |
| SAML | SAML 2.0 | Legacy enterprise SaaS apps |
| Password-based | Form fill | Apps without federated SSO support |
| Linked | Redirect to existing SSO URL | Apps already SSO-configured elsewhere |

## User Assignment

User assignment to enterprise applications controls who can sign in or access the application. When `assignmentRequired` is true, only assigned users and groups can use the app.

```bash
# Require user assignment for an enterprise application
az ad sp update \
  --id <app-id> \
  --set appRoleAssignmentRequired=true

# Assign a user to an enterprise application (default role)
az rest \
  --method POST \
  --url "https://graph.microsoft.com/v1.0/servicePrincipals/<sp-object-id>/appRoleAssignments" \
  --body '{
    "principalId": "<user-object-id>",
    "resourceId": "<sp-object-id>",
    "appRoleId": "00000000-0000-0000-0000-000000000000"
  }'

# List users assigned to an enterprise application
az rest \
  --method GET \
  --url "https://graph.microsoft.com/v1.0/servicePrincipals/<sp-object-id>/appRoleAssignedTo" \
  --query "value[].{User:principalDisplayName, Role:appRoleId}" \
  --output table
```

## Provisioning

Entra ID supports automatic user provisioning (SCIM) to SaaS applications. Provisioning configuration is managed through the portal but can be monitored via CLI.

```bash
# Get provisioning job status for an application
az rest \
  --method GET \
  --url "https://graph.microsoft.com/v1.0/servicePrincipals/<sp-object-id>/synchronization/jobs" \
  --query "value[].{ID:id, Status:status.code, LastSync:status.lastSuccessfulExecution.activityIdentifier}"
```

### Provisioning Modes

| Mode | Description |
|---|---|
| Automatic | Azure creates/updates/deletes users in the target app via SCIM |
| Manual | Admins manage user accounts in the target app directly |

## App Roles

App roles define the roles that can be assigned to users, groups, or other applications for a given enterprise application.

```bash
# List app roles defined on a service principal
az ad sp show \
  --id <app-id> \
  --query "appRoles[].{ID:id, DisplayName:displayName, Value:value, Enabled:isEnabled}" \
  --output table

# Add an app role via manifest update
az ad app update \
  --id <app-id> \
  --set appRoles=@app-roles.json
```

## Audit Logs

All sign-in and provisioning activity for enterprise applications is recorded in Entra ID audit logs.

```bash
# Get audit log entries for a specific application
az rest \
  --method GET \
  --url "https://graph.microsoft.com/v1.0/auditLogs/directoryAudits?\$filter=targetResources/any(t:t/id eq '<sp-object-id>')" \
  --query "value[].{Date:activityDateTime, Operation:activityDisplayName, Status:result, Actor:initiatedBy.user.userPrincipalName}" \
  --output table

# Get sign-in logs for an application
az rest \
  --method GET \
  --url "https://graph.microsoft.com/v1.0/auditLogs/signIns?\$filter=appId eq '<app-id>'" \
  --query "value[].{Date:createdDateTime, User:userPrincipalName, Status:status.errorCode, IP:ipAddress}" \
  --output table
```
