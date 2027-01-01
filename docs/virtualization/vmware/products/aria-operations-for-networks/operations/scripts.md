---
description: "Aria Operations for Networks 6.14 scripts: token authentication, documented /api/ni paths, safe credential handling, from Broadcom's API reference."
tags:
  - aria-networks
  - operations
  - vmware
---
# Aria Operations for Networks — Scripts

<div class="kb-summary">
Scripting Aria Operations for Networks 6.14 with its REST API: get a token from POST /api/ni/auth/token, send it as "Authorization: NetworkInsight <token>", and use documented paths such as /api/ni/info/version, /api/ni/infra/nodes, /api/ni/search and /api/ni/data-sources/vcenters.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system. Earlier versions of this page used API paths that aren't in the API reference
(system version, collectors, data source sync, problems); they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "POST /api/ni/auth/token"
n_b: "Authorization:\nNetworkInsight token"
n_c: "Documented calls"
n_d: "DELETE token"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Authentication

The token request body has `username`, `password` and `domain` (`{"domain_type": "LOCAL"}` for local users, or
LDAP/vIDM). The token is valid for 5 hours; delete it with `DELETE /api/ni/auth/token` when done. Read the password from a prompt or vault; never put it in the script or command line.

```text
read -rsp 'Password: ' PW; echo
TOKEN=$(printf %s "$PW" | jq -Rs '{username:"admin@local",password:.,domain:{domain_type:"LOCAL"}}' |
  curl -s --cacert "$CA" -H 'Content-Type: application/json' -d @- \
  https://aon.example.local/api/ni/auth/token | jq -r .token)
unset PW
printf 'header = "Authorization: NetworkInsight %s"\n' "$TOKEN" |
  curl -s --cacert "$CA" -K - https://aon.example.local/api/ni/info/version
```

## Documented Paths

| Path | Use |
|---|---|
| `/api/ni/info/version` | API version |
| `/api/ni/infra/nodes` | Platform and collector nodes |
| `/api/ni/search` | Search queries |
| `/api/ni/data-sources/vcenters` | vCenter data sources |
| `/api/ni/groups/applications` | Applications |
| `/api/ni/micro-seg/recommended-rules` | Recommended firewall rules |

The API has request limits; treat errors and empty results as UNKNOWN, not healthy. Full reference:
`https://<platform>/doc-api/index.html`.

---

## See also

- [vRNI CLI Reference](../cli-reference/)
- [AON Operational Procedures](../procedures/)
