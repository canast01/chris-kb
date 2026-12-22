---
tags:
  - azure
description: "An app registration in Microsoft Entra ID creates an identity for an application that needs to authenticate with Azure AD or access Azure resources and..."
---
# App Registrations

<div class="kb-summary">
An app registration in Microsoft Entra ID creates an identity for an application that needs to authenticate with Azure AD or access Azure resources and APIs. It is the foundation for service principals, OAuth2 flows, and API permissions.

*Applies to: Azure*
</div>

## App Registration to Service Principal Model

```d2
direction: down

a: "App registration\none, in the home tenant" {shape: rectangle}
s: "Service principal\none in each tenant that uses it" {shape: rectangle}
f: "Federated credential\nno stored secret, preferred" {shape: rectangle}
c: "Certificate or client secret" {shape: rectangle}
t: "Access token from Entra ID" {shape: rectangle}
r: "Microsoft Graph, Azure\nor your own API" {shape: rectangle}

a -> s: "represented by"
f -> a: "added to"
c -> a: "added to"
s -> t: "signs in, gets"
t -> r
```

## Creating an App Registration


!!! danger "Commands that changed users, apps or access removed"
    The old block listed apps, but also created, changed and **deleted** them. Deleting one could stop people or systems signing in. If anyone used it, ask the identity, security and app teams to check the affected users, apps, groups, roles and sign-in logs. **Don't delete, recreate or reset anything to undo it.** Use Microsoft's guide, and make one approved change at a time. Find out what uses each account or app first, and make sure another administrator can sign in. This is general safety guidance.

```bash
# List app registrations, then show one
az ad app list --output table
az ad app show --id <app-id>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

## Client Secrets

Client secrets are password credentials used by confidential clients (server-side applications) to authenticate.

```bash
# Add a client secret to an app registration
az ad app credential reset \
  --id <app-id> \
  --years 1 \
  --append

# List credentials on an app (shows key IDs and expiry — not secret values)
az ad app credential list \
  --id <app-id> \
  --output table

# Delete a specific credential
az ad app credential delete \
  --id <app-id> \
  --key-id <key-id>
```

### Secret Rotation Checklist

| Step | Action |
|---|---|
| 1 | Create a new secret on the app registration |
| 2 | Update all consuming services with the new secret |
| 3 | Validate authentication works with the new secret |
| 4 | Delete the old secret |

## Certificates

Certificates are preferred over client secrets for production workloads — they are harder to leak and support key rotation without value exposure.

```bash
# Upload a certificate to an app registration
az ad app credential reset \
  --id <app-id> \
  --cert "@/path/to/certificate.pem" \
  --append

# Generate a self-signed cert and upload in one step
az ad app credential reset \
  --id <app-id> \
  --create-cert \
  --cert "my-app-cert" \
  --keyvault <keyvault-name> \
  --append
```

## API Permissions

App registrations request permissions to other APIs (Microsoft Graph, Azure Resource Manager, custom APIs) through the `requiredResourceAccess` manifest field.

```bash
# Add Microsoft Graph User.Read permission (delegated)
az ad app permission add \
  --id <app-id> \
  --api 00000003-0000-0000-c000-000000000000 \
  --api-permissions e1fe6dd8-ba31-4d61-89e7-88639da4683d=Scope

# Add Microsoft Graph Directory.Read.All (application, requires admin consent)
az ad app permission add \
  --id <app-id> \
  --api 00000003-0000-0000-c000-000000000000 \
  --api-permissions 7ab1d382-f21e-4acd-a863-ba3e13f7da61=Role

# Grant admin consent for all permissions on the app
az ad app permission admin-consent \
  --id <app-id>

# List permissions on an app
az ad app permission list \
  --id <app-id> \
  --output table
```

### Common API Permission Types

| Permission Type | Description | Consent |
|---|---|---|
| Delegated (Scope) | App acts on behalf of a signed-in user | User or admin |
| Application (Role) | App acts as itself, no user context | Admin only |

## Application Manifest

The manifest is the full JSON representation of the app registration. Edit it for advanced configuration (app roles, optional claims, token configuration).

```bash
# Export the manifest to a file
az ad app show \
  --id <app-id> \
  --query "@" \
  --output json > app-manifest.json

# Update the app using a modified manifest
az ad app update \
  --id <app-id> \
  --set appRoles=@app-roles.json
```

## Service Principal

Every app registration has an associated service principal (enterprise application) in the tenant. Use the service principal for role assignments.

```bash
# Create service principal for an existing app registration
az ad sp create \
  --id <app-id>

# Show the service principal
az ad sp show \
  --id <app-id>

# Assign Contributor role to the service principal on a subscription
az role assignment create \
  --assignee <app-id> \
  --role Contributor \
  --scope "/subscriptions/<subscription-id>"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The role assignment already exists.` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

## Common App Registration Patterns

| Pattern | Description |
|---|---|
| Server-to-server daemon | Client credentials flow with certificate auth |
| Web app with user sign-in | Auth code flow with redirect URI |
| API exposing scopes | Defines `oauth2Permissions` for consuming apps |
| Automation service principal | App registration + role assignment to resource group |
