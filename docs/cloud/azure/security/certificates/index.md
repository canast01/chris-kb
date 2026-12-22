---
tags:
  - azure
  - security
description: "Azure Key Vault manages X.509 certificates, providing lifecycle management including creation, import, auto-renewal, and expiry alerting. Key Vault..."
---
# Azure — Certificates

<div class="kb-summary">
Azure Key Vault manages X.509 certificates, providing lifecycle management including creation, import, auto-renewal, and expiry alerting. Key Vault integrates with App Gateway, API Management, App Service, and other services for SSL/TLS offloading.

*Applies to: Azure*
</div>

```d2
direction: down

creating_a_key_vault_certificate: "Creating a Key Vault Certificate" {shape: rectangle}
importing_certificates: "Importing Certificates" {shape: rectangle}
certificate_versions_and_rotation: "Certificate Versions and Rotation" {shape: rectangle}
autorotation_with_lifetime_actions: "Auto-Rotation with Lifetime Actions" {shape: rectangle}
app_gateway_integration: "App Gateway Integration" {shape: rectangle}
certificate_expiry_monitoring: "Certificate Expiry Monitoring" {shape: rectangle}

creating_a_key_vault_certificate -> importing_certificates: uses
importing_certificates -> certificate_versions_and_rotation: uses
certificate_versions_and_rotation -> autorotation_with_lifetime_actions: uses
autorotation_with_lifetime_actions -> app_gateway_integration: uses
app_gateway_integration -> certificate_expiry_monitoring: uses
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Creating a Key Vault Certificate

```bash
# Generate a self-signed certificate in Key Vault
az keyvault certificate create \
  --vault-name myKeyVault \
  --name myCert \
  --policy "$(az keyvault certificate get-default-policy)"

# Create with a custom policy (CA-issued, auto-renewal)
cat > cert-policy.json <<'EOF'
{
  "issuerParameters": {"name": "DigiCert"},
  "keyProperties": {"exportable": true, "keySize": 2048, "keyType": "RSA"},
  "lifetimeActions": [{"action": {"actionType": "AutoRenew"}, "trigger": {"daysBeforeExpiry": 30}}],
  "secretProperties": {"contentType": "application/x-pkcs12"},
  "x509CertificateProperties": {
    "subject": "CN=example.com",
    "subjectAlternativeNames": {"dnsNames": ["example.com", "www.example.com"]},
    "validityInMonths": 12
  }
}
EOF

az keyvault certificate create \
  --vault-name myKeyVault \
  --name my-ca-cert \
  --policy @cert-policy.json
```

## Importing Certificates

```bash
# Import a PFX certificate
read -rsp 'PFX password: ' PFX_PW; echo   # typed, not saved in shell history
az keyvault certificate import \
  --vault-name myKeyVault \
  --name imported-cert \
  --file mycert.pfx \
  --password "$PFX_PW"
unset PFX_PW

# Import a PEM certificate
az keyvault certificate import \
  --vault-name myKeyVault \
  --name imported-pem-cert \
  --file mycert.pem

# List certificates in a vault
az keyvault certificate list \
  --vault-name myKeyVault \
  --output table

# Show certificate details including expiry
az keyvault certificate show \
  --vault-name myKeyVault \
  --name myCert \
  --output json
```

## Certificate Versions and Rotation

Each update to a certificate creates a new version. The current version is the default unless a specific version is referenced.

```bash
# List all versions of a certificate
az keyvault certificate list-versions \
  --vault-name myKeyVault \
  --name myCert \
  --output table

# Download the certificate as a PEM file
az keyvault certificate download \
  --vault-name myKeyVault \
  --name myCert \
  --file downloaded-cert.pem \
  --encoding PEM

# Get the secret (includes private key) as base64 PFX
az keyvault secret download \
  --vault-name myKeyVault \
  --name myCert \
  --file cert-with-key.pfx \
  --encoding base64
```

## Auto-Rotation with Lifetime Actions

| Action Type     | Trigger                  | Effect                                   |
|-----------------|--------------------------|------------------------------------------|
| AutoRenew       | daysBeforeExpiry / pct   | Requests a new certificate automatically |
| EmailContacts   | daysBeforeExpiry / pct   | Sends email to vault contacts            |

```bash
# Update lifetime actions on an existing certificate policy
az keyvault certificate get-default-policy | \
  jq '.lifetimeActions = [{"action":{"actionType":"AutoRenew"},"trigger":{"daysBeforeExpiry":45}}]' > updated-policy.json

az keyvault certificate set-attributes \
  --vault-name myKeyVault \
  --name myCert \
  --policy @updated-policy.json
```

## App Gateway Integration

App Gateway can reference Key Vault certificates directly via a managed identity, avoiding manual certificate uploads.

```bash
# Assign managed identity to the App Gateway
az network application-gateway identity assign \
  --resource-group myRG \
  --gateway-name myAppGW \
  --identity /subscriptions/<sub-id>/resourceGroups/myRG/providers/Microsoft.ManagedIdentity/userAssignedIdentities/myAppGWIdentity

# Grant the identity access to Key Vault secrets (for certificate retrieval)
az keyvault set-policy \
  --name myKeyVault \
  --object-id <identity-object-id> \
  --secret-permissions get list

# Add SSL cert to App Gateway referencing KV secret URI
az network application-gateway ssl-cert create \
  --gateway-name myAppGW \
  --resource-group myRG \
  --name kv-cert \
  --key-vault-secret-id "https://myKeyVault.vault.azure.net/secrets/myCert"
```

## Certificate Expiry Monitoring

```bash
# Query Log Analytics for certificates expiring within 30 days
az monitor log-analytics query \
  --workspace /subscriptions/<sub-id>/resourceGroups/myRG/providers/Microsoft.OperationalInsights/workspaces/myWorkspace \
  --analytics-query "AzureDiagnostics | where ResourceType == 'VAULTS' | where OperationName == 'CertificateNearExpiry' | project TimeGenerated, requestUri_s, ResultDescription" \
  --output table

# Set up email contact for expiry alerts
az keyvault certificate contact add \
  --vault-name myKeyVault \
  --email ops@example.com
```
