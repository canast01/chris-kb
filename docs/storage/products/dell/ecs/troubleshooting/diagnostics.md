---
description: "ObjectScale (formerly ECS) diagnostic steps."
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5

---
# ObjectScale (formerly ECS) — Diagnostics

<div class="kb-summary">
Collecting ObjectScale (formerly ECS) diagnostics without changing anything: check your management identity, save alerts, audit events and temporary failed zones, and read S3 error codes and replication status.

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
n_w: "whoami"
n_a: "Alerts and events"
n_t: "Temporary failed zones"
n_s: "S3 error code"
n_w -> n_a
n_a -> n_t
n_t -> n_s
```

- Earlier versions of this page used an `ecscli` tool, REST paths that aren't in Dell's guide, and long node command lists that couldn't be verified.

## Collect

```bash
ECS=ecs.example.com     # a node or the management load balancer
CA=ecs-ca.pem             # the CA that signed the ECS management certificate
( umask 077
  curl -s --cacert "$CA" -u admin_user -D - -o /dev/null "https://$ECS:4443/login" \
    | awk -F': ' 'tolower($1)=="x-sds-auth-token"{print $2}' | tr -d '\r' > ~/.ecs-token )
test -s ~/.ecs-token || echo "Login failed: no token returned"
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" -H "Accept: application/json" "https://$ECS:4443/user/whoami" | python3 -m json.tool > whoami.json
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" -H "Accept: application/json" "https://$ECS:4443/vdc/alerts" | python3 -m json.tool > alerts.json
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" -H "Accept: application/json" "https://$ECS:4443/tempfailedzone/" | python3 -m json.tool > tempfailedzone.json
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" -H "Accept: application/json" "https://$ECS:4443/dashboard/zones/localzone" | python3 -m json.tool > localzone.json
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" "https://$ECS:4443/logout"; rm -f ~/.ecs-token
```

```text title="What to look for"
whoami confirms your roles; alerts show what happened and when; any temporary failed zone means a site is down.
```

Audit events for a namespace come from `/vdc/events`; Dell's REST API reference lists its parameters.

## S3 Requests

- Record the S3 error code and HTTP status, then look it up in
  [Known Issues and Error Codes](known-issues.md).
- For one object's copy status across sites, send `GET /bucket/key?replicationInfo`.

## Verify

- You have the error code, time and namespace for the escalation

---

## See also

- [ECS — Common Issues](../common-issues/)
- [ECS — Escalation](../escalation/)
- [ECS — Health Checks](../../operations/health-checks/)
