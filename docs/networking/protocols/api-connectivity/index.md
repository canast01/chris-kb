---
tags:
  - networking
---
# Integration — API Connectivity

```bash
# HTTP status check
curl -o /dev/null -sw "%{http_code} %{time_total}s\n" https://api.example.com/health

# Full response headers (useful for auth debugging)
curl -v -I https://api.example.com/endpoint

# Test with Bearer token
curl -s -H "Authorization: Bearer <token>" https://api.example.com/v1/resource | jq .

# Test with API key header
curl -s -H "X-API-Key: <key>" https://api.example.com/v1/resource

# Test POST with JSON body
curl -s -X POST \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{"key":"value"}' \
  https://api.example.com/v1/resource | jq .
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: unable to get local issuer certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# OAuth2 — obtain token via client credentials flow
curl -s -X POST https://auth.example.com/oauth/token \
  -d "grant_type=client_credentials&client_id=<id>&client_secret=<secret>&scope=read" | jq .access_token

# Azure — get bearer token via managed identity
curl -s "http://169.254.169.254/metadata/identity/oauth2/token?api-version=2018-02-01&resource=https://management.azure.com/" \
  -H "Metadata: true" | jq .access_token

# AWS — call API via IAM role (SigV4 — use AWS CLI)
aws sts get-caller-identity    # verify identity before API calls

# Check token expiry (JWT)
echo "<jwt-payload-base64>" | base64 -d | jq .exp | xargs -I {} date -d @{}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: unable to get local issuer certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# Azure Resource Manager API
az rest --method get --url "https://management.azure.com/subscriptions?api-version=2022-12-01" | jq '.value | length'

# AWS — test API reachability
aws sts get-caller-identity --region eu-west-1

# Kubernetes API
kubectl get --raw /healthz
kubectl get --raw /readyz

# Vault (HashiCorp)
curl -s http://vault:8200/v1/sys/health | jq '{sealed:.sealed,initialized:.initialized}'
```

```bash
# Check rate limit headers in response
curl -v https://api.example.com/endpoint 2>&1 | grep -i "x-rate-limit\|retry-after\|x-ratelimit"

# Test with retry on 429
curl --retry 5 --retry-delay 10 --retry-max-time 120 https://api.example.com/endpoint
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (35) OpenSSL SSL_connect: SSL: CERTIFICATE_VERIFY_FAILED` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
#!/bin/bash
# Quick health check across multiple endpoints
declare -A ENDPOINTS=(
  ["azure-mgmt"]="https://management.azure.com/subscriptions?api-version=2022-12-01"
  ["app-api"]="https://api.example.com/health"
  ["vault"]="http://vault:8200/v1/sys/health"
)

for name in "${!ENDPOINTS[@]}"; do
  code=$(curl -o /dev/null -sw "%{http_code}" "${ENDPOINTS[$name]}" 2>/dev/null)
  echo "$name: HTTP $code"
done
```

```d2
direction: down

component_a: "Component A" {shape: rectangle}
component_b: "Component B" {shape: rectangle}
component_c: "Component C" {shape: rectangle}

component_a -> component_b: uses
component_b -> component_c: uses
```
