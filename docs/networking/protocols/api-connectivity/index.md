---
tags:
  - networking
description: "Test and use REST APIs with curl: find where a request fails, status codes, sign-in with tokens and OAuth 2.0, retries, limits and pages."
---
# API Connectivity

<div class="kb-summary">
When an API call fails, first find the layer: name, connection, TLS, sign-in, or the request itself. The status code tells you most of it.

*Applies to: REST APIs over HTTPS · curl 7.76 and later · jq*
</div>

```d2
direction: right

d: "DNS"
t: "TCP 443"
s: "TLS"
a: "Sign-in\n401, 403"
r: "Request\n400, 404, 422"
l: "Limit\n429"
ok: "200"

d -> t -> s -> a -> r -> l -> ok
```

## Where does it stop?

```bash
curl -sS -o /dev/null -w 'dns %{time_namelookup}s | tcp %{time_connect}s | tls %{time_appconnect}s | first byte %{time_starttransfer}s | code %{http_code}\n' https://api.example.com/health
```

The times add up from the start. If "first byte" is much later than "tls", the server itself is slow.

| curl error | Meaning |
|---|---|
| 6 | Name isn't found |
| 7 | Connection refused, or no route |
| 28 | Timeout, often a firewall |
| 35 | TLS handshake failed |
| 60 | The certificate isn't trusted. Correct it, don't use `-k`. See [TLS](../tls/troubleshooting/index.md) |

Behind a proxy, set `HTTPS_PROXY`. A **407** comes from the proxy, not from the API.

## Status codes

| Code | Meaning | Try again? |
|---|---|---|
| 400, 422 | The request is wrong. The reason is often in the answer | No |
| 401 | Not signed in, or the token has expired | Only with a new token |
| 403 | Signed in, but not allowed | No |
| 404 | Wrong path. Some APIs also say this if you may not see it | No |
| 409 | Conflict with the present state | Read the state first |
| 429 | Too many requests | Yes, after the time in `Retry-After` |
| 500, 502, 503, 504 | Problem on the server | Yes, with longer and longer pauses |

## Sign in

Don't write tokens into the command. Others can see it in the list of processes, and it stays in your history. Put the header into a file that only you can read:

```bash
umask 077
read -rs TOKEN && printf 'Authorization: Bearer %s\n' "$TOKEN" > ~/.api-header
curl -sS --fail-with-body -H @"$HOME/.api-header" https://api.example.com/v1/items | jq .
```

`--fail-with-body` makes the command fail for codes from 400 on, and still shows the answer.

| Kind | Note |
|---|---|
| API key | Simple, but often valid forever. Change it regularly, and limit its rights |
| OAuth 2.0 (client credentials) | A short-lived token. The best choice between two services |
| mTLS | Both sides show a certificate |
| Managed identity (Azure), role (AWS) | No password at all. Best inside a cloud |

### OAuth 2.0

```bash
# The file contains: client_secret=<secret>
curl -sS --fail-with-body https://login.example.com/oauth2/token \
  -d grant_type=client_credentials -d client_id=my-app -d scope=read \
  -d @"$HOME/.api-secret" | jq -r '.expires_in'
```

Use the token until shortly before it expires. Don't ask for a new one for each request.

To see what's in a token (JWT), decode it on your own computer. Never paste real tokens into a website:

```bash
jq -R 'split(".")[1] | gsub("-";"+") | gsub("_";"/") | @base64d | fromjson | {iss, aud, scope, exp: (.exp | todate)}' <<< "$TOKEN"
```

This only reads it. It doesn't check the signature.

## Write robust scripts

```bash
curl -sS --fail-with-body --connect-timeout 5 --max-time 30 \
  --retry 4 --retry-max-time 120 \
  -H @"$HOME/.api-header" https://api.example.com/v1/items
```

- **Always set a timeout.** Without one, a script can hang forever.
- `--retry` covers timeouts and 408, 429, 500, 502, 503 and 504. It follows `Retry-After`.
- **Take care with POST.** If the answer gets lost, the order may still have been carried out. Repeating it creates a second one. Use an idempotency key, if the API has one.
- **Get all pages.** Most APIs only return part of a long list. Look for `next`, a `Link` header or a token, and go on until there are no more.
- **Give the version**, for example `/v1/` or `api-version=`. Read the announcements about versions that end.

## Common tests

```bash
# Kubernetes
kubectl get --raw '/readyz?verbose'

# AWS and Azure: who am I?
aws sts get-caller-identity
az account show --query '{user:user.name, subscription:name}'

# Vault: 200 is active, 429 a standby, 503 sealed
curl -sS -o /dev/null -w '%{http_code}\n' https://vault.example.com:8200/v1/sys/health
```

## Sources

- [curl manual](https://curl.se/docs/manpage.html)
- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110)
- [RFC 6749: OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749)
- [Vault: /sys/health](https://developer.hashicorp.com/vault/api-docs/system/health)

## See also

- [TLS](../tls/index.md)
- [Service integrations](../service-integrations/index.md)
