---
description: "ObjectScale (formerly ECS) daily health checks."
tags:
  - dell
  - operations

---
# ObjectScale (formerly ECS) — Health Checks

<div class="kb-summary">
Daily ObjectScale (formerly ECS) checks through the Management REST API on port 4443: local VDC status, alerts, capacity, temporary failed zones and nodes.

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
n_l: "GET /login"
n_d: "/dashboard/zones/localzone"
n_a: "/vdc/alerts"
n_c: "/object/capacity"
n_t: "/tempfailedzone/"
n_l -> n_d
n_d -> n_a
n_a -> n_c
n_c -> n_t
```

- Earlier versions of this page used an `ecscli` tool and REST paths that aren't in Dell's guide.
- You need a management user and the CA certificate that signed the ECS management certificate.

## Run This Routine

```bash
ECS=ecs.example.com     # a node or the management load balancer
CA=ecs-ca.pem             # the CA that signed the ECS management certificate
( umask 077
  curl -s --cacert "$CA" -u admin_user -D - -o /dev/null "https://$ECS:4443/login" \
    | awk -F': ' 'tolower($1)=="x-sds-auth-token"{print $2}' | tr -d '\r' > ~/.ecs-token )
test -s ~/.ecs-token || echo "Login failed: no token returned"
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" -H "Accept: application/json" "https://$ECS:4443/dashboard/zones/localzone" | python3 -m json.tool > localzone.json
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" -H "Accept: application/json" "https://$ECS:4443/vdc/alerts" | python3 -m json.tool > alerts.json
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" -H "Accept: application/json" "https://$ECS:4443/object/capacity" | python3 -m json.tool > capacity.json
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" -H "Accept: application/json" "https://$ECS:4443/tempfailedzone/" | python3 -m json.tool > tempfailedzone.json
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" -H "Accept: application/json" "https://$ECS:4443/vdc/nodes" | python3 -m json.tool > nodes.json
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" "https://$ECS:4443/logout"; rm -f ~/.ecs-token
```

```text title="What to look for"
Each file holds one API's JSON. A python3 error means the call didn't return JSON: log in again.
```

| Call | What it returns (Data Access Guide) | Look for |
|---|---|---|
| `/dashboard/zones/localzone` | The local VDC, with replication groups, storage pools, nodes and disks | Nodes or disks that aren't healthy |
| `/vdc/alerts` | Audit alerts | New alerts since yesterday |
| `/object/capacity` | Current managed capacity | Free space trend |
| `/tempfailedzone/` | Temporary failed zones (sites in an outage) | Any entry |
| `/vdc/nodes` | Nodes configured in the cluster | A node missing from the list |

The guide doesn't document the response fields, so compare today's files with a known good day. The
[Scripts](scripts.md) page saves the same calls to dated files.

## Verify

- Every call returned JSON
- No temporary failed zone is listed

---

## See also

- [Ecs — Procedures](../procedures/)
- [Ecs — CLI Reference](../cli-reference/)
- [Ecs — Common Issues](../../troubleshooting/common-issues/)
