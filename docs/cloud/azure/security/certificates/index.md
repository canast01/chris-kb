---
tags:
  - azure
  - security
description: "Azure certificates: free ones that renew themselves, Key Vault with DigiCert or your own CA, import, Application Gateway, shorter lifetimes, and find what expires soon."
---
# Azure — Certificates

<div class="kb-summary">
Expired certificates are one of the most common reasons for an outage. Let Azure renew them wherever possible.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

ca: "Certificate authority"
kv: "Key Vault"
gw: "Application Gateway"
app: "App Service"
ev: "Warning before\nthe end"

ca -> kv: "renews"
kv -> gw: "checks every\n4 hours"
kv -> app
kv -> ev
```

## Before you begin

- **Key Vault Certificates Officer** for the vault.
- You can change DNS records of the domain, because the authority checks that it's yours.
- Public certificates get shorter: since March 2026 at most **200 days**, from March 2027 on **100**, from March 2029 on **47**. Renewing by hand no longer works in the long run.

## Which one?

| Case | Use | Renewal |
|---|---|---|
| App Service with an own domain | *App Service managed certificate*, free | By itself |
| Front Door | Managed certificate, free | By itself |
| Application Gateway, VMs, others | Key Vault with **DigiCert** or **GlobalSign** | By itself, needs a contract |
| Let's Encrypt | Own program that writes into the vault | By your program |
| Internal names | Own authority (AD CS) | Usually by hand |
| Test | Self-signed | By itself, but nobody trusts it |

## With an authority that's connected

After you've connected the account under **Certificates** → **Certificate Authorities**:

```bash
az keyvault certificate get-default-policy > policy.json
```

In the file, change:

- `issuerParameters.name`: name of the connected authority
- `x509CertificateProperties.subject`: `CN=www.example.com`
- `x509CertificateProperties.subjectAlternativeNames`: `{"dnsNames": ["www.example.com"]}`. Browsers look only here
- `lifetimeActions`: `AutoRenew` with `daysBeforeExpiry: 30`

```bash
az keyvault certificate create --vault-name <vault> --name www-example-com --policy @policy.json
```

## With any other authority

1. In the policy, set the issuer to `Unknown`, and create the certificate as above. It stays in the state *in progress*.
2. Fetch the request:

```bash
az keyvault certificate pending show --vault-name <vault> --name www-example-com --query csr --output tsv
```

3. Put `-----BEGIN CERTIFICATE REQUEST-----` and the end line around it, and send it to the authority.
4. Bring back the answer, with the intermediate certificates:

```bash
az keyvault certificate pending merge --vault-name <vault> --name www-example-com --file signed-chain.pem
```

The private key never leaves the vault. Vaults don't renew such certificates; they only warn.

## Import one that you have

```bash
az keyvault certificate import --vault-name <vault> --name www-example-com --file www.pfx
```

If the file has a password, the portal is safer than the command line. A PEM file must contain the key in the form *PKCS#8* and the whole chain. **Delete the file afterwards.**

## Application Gateway

Use the address of the secret **without a version**: `https://<vault>.vault.azure.net/secrets/www-example-com`. Then the gateway looks every 4 hours for a new one. It needs a *user-assigned identity* with the role **Key Vault Secrets User**.

If the gateway loses its access to the vault, it turns off the affected listeners. So look at **Advisor** and resource health after each change to the vault.

## What expires soon?

```bash
for v in $(az keyvault list --query "[].name" --output tsv); do
  az keyvault certificate list --vault-name "$v" --query "[].{vault:'$v', name:name, until:attributes.expires}" --output tsv
done | sort -k3
```

That shows only what's in vaults. What visitors really get:

```bash
echo | openssl s_client -connect www.example.com:443 -servername www.example.com 2>/dev/null | openssl x509 -noout -subject -enddate
```

In each certificate, enter a mail address of the team under **Certificate Contacts**.

## Common errors

| Problem | Cause | Solution |
|---|---|---|
| New certificate in the vault, old one on the website | Address contains a version, or the service hasn't looked yet | Without a version; wait 4 hours or change something at the gateway |
| Some devices don't trust it | Intermediate certificate is missing | Import the whole chain |
| Renewal failed | Contract, account or domain check at the authority | **Certificate Operation** shows the reason |
| App Service managed certificate isn't renewed | The CNAME must point directly to `<app>.azurewebsites.net`. A step in between, for example a CDN, prevents it | Repair DNS, or use Key Vault |

## Sources

- [Certificates in Key Vault](https://learn.microsoft.com/azure/key-vault/certificates/about-certificates)
- [Connected authorities](https://learn.microsoft.com/azure/key-vault/certificates/how-to-integrate-certificate-authority)
- [Application Gateway](https://learn.microsoft.com/azure/application-gateway/key-vault-certs)
- [App Service](https://learn.microsoft.com/azure/app-service/configure-ssl-certificate)
- [Shorter lifetimes](https://cabforum.org/working-groups/server/baseline-requirements/requirements/)

## See also

- [TLS Validation](../tls-validation/index.md)
- [Key Vault](../key-vault/index.md)
