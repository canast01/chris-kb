---
description: "ObjectScale (formerly ECS) management, S3, Swift and STS authentication."
tags:
  - dell
  - security

---
# ObjectScale (formerly ECS) — Authentication

<div class="kb-summary">
How clients sign in to ObjectScale (formerly ECS): management users get an X-SDS-AUTH-TOKEN from port 4443, S3 clients sign with AWS Signature V2 or V4, Swift clients use v1, v2 or Keystone v3, and IAM roles use STS and SAML.

*Applies to: Dell ObjectScale (formerly ECS): ECS 3.8.x and ObjectScale 4.x (checked against the ECS 3.8.x Data Access Guide)*
</div>

## Before you begin

<!-- b1-ecs -->
Facts come from Dell's *ECS 3.8.x Data Access Guide* (Rev 1.3, June 2025) and Dell KB 000296965 (ECS rebranding to ObjectScale). Dell's ECS Administration Guide and the ObjectScale 4.x guides were not available for this rewrite, so administration steps that only those guides cover are left out; use Dell's documentation for them. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "Admin"
n_t: "X-SDS-AUTH-TOKEN"
n_a: "S3 app"
n_s: "S3 :9021"
n_u -> n_t: "GET /login :4443"
n_a -> n_s: "SigV4"
```

- Earlier versions of this page used an `ecscli` tool and put passwords in commands.

## Management REST API Token

```bash
ECS=ecs.example.com     # a node or the management load balancer
CA=ecs-ca.pem             # the CA that signed the ECS management certificate
( umask 077
  curl -s --cacert "$CA" -u admin_user -D - -o /dev/null "https://$ECS:4443/login" \
    | awk -F': ' 'tolower($1)=="x-sds-auth-token"{print $2}' | tr -d '\r' > ~/.ecs-token )
test -s ~/.ecs-token || echo "Login failed: no token returned"
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" -H "Accept: application/json" "https://$ECS:4443/user/whoami"
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" "https://$ECS:4443/logout"; rm -f ~/.ecs-token
```

```text title="What to look for"
whoami shows your user name, namespace and roles. "Login failed" means a wrong user, password or certificate.
```

| Rule | Value |
|---|---|
| Token lifetime | 8 hours |
| Idle timeout | 2 hours |
| Tokens per user | 100 at most; log out, or use `/logout?force=true` to end all of your sessions |
| Expired token | 401, or a 302 redirect to `/login` |

`curl -u admin_user` prompts for the password, so it doesn't appear in the command or shell history.

## S3

- AWS Signature V2 and V4 are both accepted. With V4, the service is always `s3` and the region can be
  any string; ECS uses the region the client sends.
- Send `x-emc-namespace`, or use a namespace base URL, when the namespace isn't the user's default.
- Large clock differences fail with `RequestTimeTooSkewed`; keep NTP working on clients.

## Swift

Swift users are created in the portal. ECS supports Swift v1 authentication, a limited Swift v2
(Keystone) identity service where only namespace-scoped tokens work, and Keystone v3 integration.

## IAM, STS and SAML

IAM roles give temporary credentials through `AssumeRole` (same or cross account), `AssumeRoleWithSAML`
with a SAML identity provider, or `GetFederationToken`.

---

## See also

- [Ecs — Access Control](../access-control/)
- [Ecs — Hardening](../hardening/)
- [Ecs — Encryption](../encryption/)
