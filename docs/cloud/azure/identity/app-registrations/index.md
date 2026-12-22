---
tags:
  - azure
  - identity
description: "App registrations: when you need one, federated credentials instead of secrets, change a secret without downtime, permissions and admin consent, clean-up."
---
# App Registrations

<div class="kb-summary">
An app registration is the account of an application that runs outside Azure, or that signs in people. If the application runs in Azure and only needs access itself, use a managed identity instead.

*Applies to: Microsoft Entra ID*
</div>

```d2
direction: right

r: "App registration\n(what the app is)"
sp: "Service principal\n(the app in your tenant)"
ro: "Azure roles"
p: "Permissions,\nfor example Graph"

r -> sp
sp -> ro
sp -> p
```

## Two things with similar names

| | App registration | Enterprise application (service principal) |
|---|---|---|
| Is | The description of the app | The app in your directory |
| Has | Secrets, permissions, addresses for the answer | Roles, assigned people, sign-in logs |
| ID | Application (client) ID | The same client ID, but its own **object ID** |

Azure roles need the object ID of the **enterprise application**.

## How does the app prove who it is?

| Method | Assessment |
|---|---|
| **Managed identity** | Best, if the app runs in Azure |
| **Federated credential** | Best outside Azure: GitHub Actions, Azure DevOps, Kubernetes, AWS, Google Cloud. No secret |
| Certificate | Good, if the private key is well protected |
| Client secret | Only if nothing else works. At most 6 months, and stored in Key Vault |

Example for GitHub Actions:

```bash
APP_ID=$(az ad app create --display-name github-shop-deploy --query appId --output tsv)
az ad sp create --id "$APP_ID"

cat > credential.json <<'EOF'
{
  "name": "github-main",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<organization>/<repository>:environment:production",
  "audiences": ["api://AzureADTokenExchange"]
}
EOF
az ad app federated-credential create --id "$APP_ID" --parameters credential.json
```

Then give the service principal a role on **one resource group**. In GitHub, protect the environment `production` with approvals. Otherwise everybody who can push can deploy.

## Which secrets expire?

```bash
az ad app list --all --query "[?passwordCredentials].{name:displayName, appId:appId, ends:passwordCredentials[].endDateTime | join(', ', @)}" --output table
```

An expired secret is one of the most frequent reasons for "suddenly nothing works". Create a reminder 30 days before.

## Change a secret without downtime

An app can have two secrets at the same time.

1. Create a **second** one in the portal: **Certificates & secrets** → **New client secret**. Put it straight into Key Vault. You see it only once.
2. Change the application, and restart it.
3. Look in the sign-in logs of the service principal. They show the **key ID** that was used.
4. Only when the old key ID hasn't appeared for some days, delete the old secret.

!!! danger "`az ad app credential reset` deletes the others"
    Without `--append`, this command **removes all existing secrets**, and the application stops at once. It also shows the new secret on the screen.

If a secret has leaked, don't wait: create a new one, delete the old one, and check the sign-in logs.

## Permissions

| Kind | The app acts | Example |
|---|---|---|
| Delegated | For the signed-in person, with at most their rights | Read my calendar |
| Application | By itself, for **everybody** | Read all mailboxes |

- Application permissions need an administrator to agree (**admin consent**).
- Read what you agree to. `RoleManagement.ReadWrite.Directory` or `AppRoleAssignment.ReadWrite.All` make the app as strong as a Global Administrator.
- Let users agree only to harmless permissions of verified publishers, and turn on the request process for administrators. Attackers send links to apps that ask for access to the mailbox.

## Clean up

Which apps haven't been used? Entra admin center → **Usage & insights** → **Service principal sign-in activity**.

Before you delete an app: ask the owner, turn off sign-in of the enterprise application (**Properties** → **Enabled for users to sign-in: No**), wait some weeks, then delete it. A deleted app registration can be restored for 30 days.

## Common problems

| Code | Meaning | Solution |
|---|---|---|
| `AADSTS7000222` | Secret has expired | See above |
| `AADSTS7000215` | Wrong secret | Often the **ID** of the secret was copied instead of the value |
| `AADSTS700016` | App isn't in this directory | Wrong tenant or client ID |
| `AADSTS50011` | Address for the answer doesn't match | Enter exactly the same address under **Authentication** |
| `AADSTS65001` | Nobody has agreed | Admin consent |
| `AADSTS700213` | Subject of the federated credential doesn't match | Compare it letter by letter |

## Sources

- [Apps and service principals](https://learn.microsoft.com/entra/identity-platform/app-objects-and-service-principals)
- [Federated credentials](https://learn.microsoft.com/entra/workload-id/workload-identity-federation)
- [GitHub Actions and Azure](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Error codes](https://learn.microsoft.com/entra/identity-platform/reference-error-codes)

## See also

- [Managed Identities](../managed-identities/index.md)
- [Enterprise Applications](../enterprise-applications/index.md)
