---
description: "ObjectScale (formerly ECS) Management REST API paths and client tools."
tags:
  - dell
  - operations

---
# ObjectScale (formerly ECS) — Command Reference

<div class="kb-summary">
ObjectScale (formerly ECS) has no general command line in Dell's Data Access Guide. Administration uses the portal and the Management REST API on port 4443; data access uses S3, Swift, Atmos and CAS clients.

*Applies to: Dell ObjectScale (formerly ECS): ECS 3.8.x and ObjectScale 4.x (checked against the ECS 3.8.x Data Access Guide)*
</div>

## Before you begin

<!-- b1-ecs -->
Facts come from Dell's *ECS 3.8.x Data Access Guide* (Rev 1.3, June 2025) and Dell KB 000296965 (ECS rebranding to ObjectScale). Dell's ECS Administration Guide and the ObjectScale 4.x guides were not available for this rewrite, so administration steps that only those guides cover are left out; use Dell's documentation for them. Nothing was run on a real system.

```mermaid
flowchart LR
    A["Admin"] --> P["Portal"]
    A --> R["REST API :4443"]
    C["Apps"] --> S["S3 / Swift / Atmos / CAS"]
```

- Earlier versions of this page documented an `ecscli` tool, installed with `pip`, that isn't in Dell's guide. It has been removed.

## Management REST API Paths

| Area | Path |
|---|---|
| Sign in and out | `/login`, `/logout`, `/logout?force=true`, `/user/whoami` |
| Namespaces | `/object/namespaces`, `/object/namespaces/namespace` |
| Buckets | `/object/bucket` |
| Secret keys | `/object/user-secret-keys/{uid}`, `/object/secret-keys` (self-service) |
| Replication groups | `/data/data-service/vpools` |
| Base URLs | `/object/baseurl` |
| Monitoring | `/dashboard/zones/localzone`, `/dashboard/zones/hostedzone`, `/vdc/alerts`, `/vdc/events`, `/object/capacity`, `/tempfailedzone/` |
| Usage | `/object/billing` |
| Nodes and locking | `/vdc/nodes`, `/vdc/lockdown`, `/vdc/nodes/{nodename}/lockdown` |
| Certificates, license, syslog, SNMP | `/object-cert`, `/license`, `/vdc/syslog/config`, `/vdc/snmp/config` |
| Remote support | `/vdc/callhome/` |
| NFS | `/object/nfs/exports`, `/object/nfs/users` |
| Tasks | `/object/task?task_id=...` |

Dell's ECS REST API reference lists every method.

## Example

```bash
ECS=ecs.example.com     # a node or the management load balancer
CA=ecs-ca.pem             # the CA that signed the ECS management certificate
( umask 077
  curl -s --cacert "$CA" -u admin_user -D - -o /dev/null "https://$ECS:4443/login" \
    | awk -F': ' 'tolower($1)=="x-sds-auth-token"{print $2}' | tr -d '\r' > ~/.ecs-token )
test -s ~/.ecs-token || echo "Login failed: no token returned"
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" -H "Accept: application/json" "https://$ECS:4443/object/namespaces" | python3 -m json.tool
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" "https://$ECS:4443/logout"; rm -f ~/.ecs-token
```

```text title="What to look for"
A list of namespaces. Nothing changes on the system.
```

## S3 Tools

The guide uses the AWS Java SDK, the ECS Java SDK and `s3curl`. ECS-specific S3 headers include
`x-emc-namespace` and the `x-emc-retention-*` headers.

---

## See also

- [Ecs — Procedures](../procedures/)
- [Ecs — Scripts](../scripts/)
- [Ecs — Health Checks](../health-checks/)
