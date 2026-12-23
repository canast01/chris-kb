---
tags:
  - azure
  - security
description: "Azure TLS checks: test a website from outside, set the minimum version for App Service, Application Gateway, storage and SQL, find old clients first, and certificate errors."
---
# Azure — TLS Validation

<div class="kb-summary">
TLS protects data on its way. Check two things for each service: which versions does it accept, and is the certificate right and valid?

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

c: "Browser or program"
g: "Application Gateway\nor Front Door"
b: "Server behind it"

c -> g: "1. public certificate"
g -> b: "2. second connection,\nsecond certificate"
```

## Before you begin

- For tests you need `openssl` and `curl`. Test from **outside** your network too.
- **Contributor** for the resource to change the version.
- Before you turn off an old version, find out who still uses it.

## Test

```bash
H=www.example.com

# Certificate: for whom, from whom, until when
echo | openssl s_client -connect $H:443 -servername $H 2>/dev/null | openssl x509 -noout -subject -issuer -enddate -ext subjectAltName

# Is the chain complete?
echo | openssl s_client -connect $H:443 -servername $H 2>/dev/null | grep 'Verify return code'

# Which versions?
for v in 1.0 1.1 1.2 1.3; do
  curl -s -o /dev/null --tlsv$v --tls-max $v https://$H/ && echo "TLS $v: yes" || echo "TLS $v: no"
done
```

- `Verify return code: 0 (ok)` is right. `21` or `20` means that an intermediate certificate is missing.
- New versions of OpenSSL no longer speak 1.0 and 1.1 themselves. Then "no" says nothing about the server. For public pages, [SSL Labs](https://www.ssllabs.com/ssltest/) is more reliable.

## Set the minimum version

| Service | Command or place |
|---|---|
| App Service | `az webapp config set --resource-group <rg> --name <app> --min-tls-version 1.2` |
| App Service, only HTTPS | `az webapp update --resource-group <rg> --name <app> --https-only true` |
| Storage | `az storage account update --resource-group <rg> --name <account> --min-tls-version TLS1_2 --https-only true` |
| SQL Database | `az sql server update --resource-group <rg> --name <server> --minimal-tls-version 1.2` |
| Application Gateway | `az network application-gateway ssl-policy set --resource-group <rg> --gateway-name <gw> --name AppGwSslPolicy20220101 --policy-type Predefined` |
| Front Door | At the domain: minimum TLS version |

Azure Storage accepts only 1.2 and 1.3 anyway. Application Gateways that were created with an older API may still allow 1.0; so set the policy yourself.

## Who still uses old versions?

App Service and Application Gateway write the version into the access log. For Application Gateway:

```kusto
AGWAccessLogs
| where TimeGenerated > ago(14d)
| summarize Requests = count(), Clients = dcount(ClientIp) by SslProtocol
```

If there are still 1.0 or 1.1, search for the clients with `summarize count() by ClientIp, UserAgent`. Often it's an old Java, an old Windows Server or a device.

## Behind the gateway

There are **two** connections. If the public side is fine but visitors get a 502, look at the second one:

| Cause | Solution |
|---|---|
| Certificate of the server is from your own authority | Upload its root certificate in the *backend setting* |
| Name in the certificate doesn't match | Set the host name in the backend setting and in the probe |
| Chain is incomplete | Install the intermediate certificate at the server |
| Certificate has expired | Renew it. Nobody sees this one in the browser |

`az network application-gateway show-backend-health --resource-group <rg> --name <gw>` shows the exact reason.

## Watch the end date

A simple check on a Linux server, for example every morning:

```bash
for h in www.example.com api.example.com; do
  echo | openssl s_client -connect $h:443 -servername $h 2>/dev/null | openssl x509 -noout -checkend 1209600 >/dev/null || echo "WARNING: $h ends in less than 14 days or can't be reached"
done
```

In Azure itself, *Application Insights* has **standard tests**, which also check the certificate and its remaining days. Since public certificates are now valid for only 200 days, automatic renewal is more important: [Certificates](../certificates/index.md).

## Common errors in the browser

| Message | Cause |
|---|---|
| `ERR_CERT_DATE_INVALID` | Expired, or the clock of the PC is wrong |
| `ERR_CERT_COMMON_NAME_INVALID` | Name isn't in the certificate, or the wrong one is delivered (no SNI) |
| `ERR_CERT_AUTHORITY_INVALID` | Self-signed, own authority, chain incomplete |
| `ERR_SSL_VERSION_OR_CIPHER_MISMATCH` | No common version, or no certificate at this name |

## Sources

- [TLS in App Service](https://learn.microsoft.com/azure/app-service/overview-tls)
- [Policies of Application Gateway](https://learn.microsoft.com/azure/application-gateway/application-gateway-ssl-policy-overview)
- [TLS between gateway and server](https://learn.microsoft.com/azure/application-gateway/ssl-overview)
- [Storage](https://learn.microsoft.com/azure/storage/common/transport-layer-security-configure-minimum-version)

## See also

- [Certificates](../certificates/index.md)
- [Azure Application Gateway](../../networking/application-gateway/index.md)
