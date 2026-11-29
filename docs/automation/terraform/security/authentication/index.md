---
tags:
  - security
  - terraform
description: "Authentication reference covering Provider Credential Flow — CI/CD, CI/CD Credential Injection, Credential Management Reference."
---
# Terraform — Authentication

<div class="kb-summary">
Authentication reference covering Provider Credential Flow — CI/CD, CI/CD Credential Injection, Credential Management Reference.

*Applies to: Terraform CLI 1.x (checked against 1.17.2, released 2026-11-11)*
</div>

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "User / Service" as USR
participant "Authentication" as SVC
participant "Identity Provider\n(LDAP / OIDC / AD)" as IDP
participant "Token / Session Store" as TOKEN

USR -> SVC: Authentication request
SVC -> IDP: Validate credentials
IDP --> SVC: Identity confirmed
SVC -> TOKEN: Issue session token
TOKEN --> SVC: Token granted
SVC --> USR: Access allowed

note over SVC
  Provider Credential Flow  CI/CD
  CI/CD Credential Injection
  Credential Management Reference
end note

@enduml
```

## Before you begin

- **Access:** Provider credentials configured (env vars or credential files; `terraform login` only stores an HCP Terraform / Terraform Enterprise API token)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Provider Credential Flow — CI/CD

```d2
direction: right

ciPipeline: "CI/CD Pipeline\n(GitHub Actions / GitLab" {shape: rectangle}
ciSecrets: "CI/CD Secrets\n(repository secrets" {shape: rectangle}
oidcToken: "OIDC Token\n(short-lived" {shape: rectangle}
iamRole: "Cloud IAM Role\n(assume via OIDC" {shape: rectangle}
envVars: "Environment Variables\n(AWS_ / ARM_ / GOOGLE_" {shape: rectangle}
tfProvider: "Terraform Provider\n(aws / azurerm / google" {shape: rectangle}
cloudAPI: "Cloud API\n(EC2 / ARM / GCP" {shape: rectangle}

ciPipeline -> ciSecrets
ciPipeline -> oidcToken
oidcToken -> iamRole
ciSecrets -> envVars
iamRole -> envVars
envVars -> tfProvider
tfProvider -> cloudAPI
```

### Google Cloud

```bash
# Application Default Credentials
gcloud auth application-default login

# Or via service account key (CI/CD)
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
```


```text title="Expected output"
Output varies; see https://cloud.google.com/sdk/gcloud/reference/auth/application-default/login
The command opens a browser sign-in and saves Application Default Credentials to the well-known ADC location; the export prints nothing.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: (gcloud.auth.application-default.login) User cancelled the web authorization flow.` | Re-run the command and complete the browser authentication flow, or use a service account key instead. |
    | `ERROR: Could not open browser. Please visit the URL above manually.` | Copy the provided URL into your browser manually, then paste the verification code back into the terminal. |
    | `gcloud: command not found` | Install the Google Cloud SDK by following https://cloud.google.com/sdk/docs/install or add it to your PATH. |
## CI/CD Credential Injection

Credentials should be stored as CI/CD secrets and injected at runtime — never committed to source control.

```yaml
# GitHub Actions example — inject AWS credentials as secrets
- name: Configure AWS credentials
  uses: aws-actions/configure-aws-credentials@v4
  with:
    aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
    aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
    aws-region: eu-west-1
```

## Credential Management Reference

| Provider | Recommended method | CI/CD approach |
|---|---|---|
| AWS | IAM role (EC2/ECS) or OIDC | GitHub OIDC → IAM role (no static keys) |
| Azure | Managed Identity | Service principal via env vars |
| GCP | Workload Identity | Service account via OIDC |
| HashiCorp Vault | Vault agent | Vault token via CI secret |

---

## See also

- [Terraform — Access Control](../access-control/)
- [Terraform — Hardening](../hardening/)
- [Terraform — Encryption](../encryption/)
