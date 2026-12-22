---
tags:
  - aria-networks
  - networking
description: "Top-10 Aria Networks (vRNI) REST API calls for network entity queries, path analysis, flow data, and event management."
---
# Aria Networks Cheat Sheet

*Applies to: All products*

<div class="kb-summary">
Top-10 Aria Networks (vRNI) REST API calls for network entity queries, path analysis, flow data, and event management.
</div>
![Aria Networks Cheat Sheet](../../assets/reference-cheat-sheets-aria-networks.svg)

## REST API

```bash
BASE="https://vrni/api/ni"
CA=/path/to/vrni-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k

# Authenticate (the password goes in through a pipe, not on the command line)
read -rsp 'Password: ' PW; echo   # typed, not saved in shell history
TOKEN=$(printf '{"username":"admin@local","password":"%s","domain":{"domain_type":"LOCAL"}}' "$PW" |
  curl -s --cacert "$CA" -X POST "$BASE/auth/token" -H "Content-Type: application/json" --data @- |
  python3 -c "import sys,json; print(json.load(sys.stdin)['token'])")
unset PW
AUTH="Authorization: NetworkInsight $TOKEN"

# Entity queries
curl -s --cacert "$CA" -H "$AUTH" -H "Content-Type: application/json" "$BASE/entities/problems" | python3 -m json.tool             # active problems
curl -s --cacert "$CA" -H "$AUTH" -H "Content-Type: application/json" -X POST "$BASE/search" \
  -d '{"query":"vm where name = myvm"}' | python3 -m json.tool             # entity search

# Path analysis
curl -s --cacert "$CA" -H "$AUTH" -H "Content-Type: application/json" -X POST "$BASE/micro-seg/paths" \
  -d '{"source":{"entity":{"entity_id":"<src-id>"}},"destination":{"entity":{"entity_id":"<dst-id>"}}}' \
  | python3 -m json.tool

# Flows
curl -s --cacert "$CA" -H "$AUTH" -H "Content-Type: application/json" -X POST "$BASE/groups/flows" \
  -d '{"time_range":{"start_time":1700000000,"end_time":1700003600}}' \
  | python3 -m json.tool

# Data sources
curl -s --cacert "$CA" -H "$AUTH" -H "Content-Type: application/json" "$BASE/data-sources/vcenters" | python3 -m json.tool         # vCenter sources
curl -s --cacert "$CA" -H "$AUTH" -H "Content-Type: application/json" "$BASE/data-sources/nsxv-managers" | python3 -m json.tool    # NSX sources
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

## See also

- [Aria Networks Procedures](../../../virtualization/vmware/products/aria-operations-for-networks/operations/procedures/)
- [Aria Networks Troubleshooting](../../../virtualization/vmware/products/aria-operations-for-networks/troubleshooting/common-issues/)
