---
tags:
  - vcf
  - operations
description: "Top-10 VCF commands for SDDC Manager operations, workload domains, LCM upgrades, and password management via REST API and CLI."
---
# VCF Cheat Sheet

*Applies to: All products*

<div class="kb-summary">
Top-10 VCF commands for SDDC Manager operations, workload domains, LCM upgrades, and password management via REST API and CLI.
</div>
![VCF Cheat Sheet](../../assets/reference-cheat-sheets-vcf.svg)

## SDDC Manager REST API

```bash
BASE="https://sddc-mgr"
CA=/path/to/sddc-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Get bearer token (the password goes in through a pipe, not on the command line)
read -rsp 'Password: ' PW; echo   # typed, not saved in shell history
TOKEN=$(printf '{"username":"admin@local","password":"%s"}' "$PW" |
  curl -s --cacert "$CA" -X POST "$BASE/v1/tokens" -H "Content-Type: application/json" --data @- |
  python3 -c "import sys,json; print(json.load(sys.stdin)['accessToken'])")
unset PW
AUTH="Authorization: Bearer $TOKEN"

# Workload domains
curl -s --cacert "$CA" -H "$AUTH" $BASE/v1/domains | python3 -m json.tool          # list domains
curl -s --cacert "$CA" -H "$AUTH" $BASE/v1/domains/<id> | python3 -m json.tool     # domain detail

# Hosts
curl -s --cacert "$CA" -H "$AUTH" $BASE/v1/hosts | python3 -m json.tool            # commissioned hosts
curl -s --cacert "$CA" -H "$AUTH" $BASE/v1/hosts?status=UNASSIGNED | python3 -m json.tool  # free hosts

# LCM bundles and upgrades
curl -s --cacert "$CA" -H "$AUTH" $BASE/v1/bundles | python3 -m json.tool          # available bundles
curl -s --cacert "$CA" -H "$AUTH" $BASE/v1/upgrades | python3 -m json.tool         # upgrade history

# Cluster operations
curl -s --cacert "$CA" -H "$AUTH" $BASE/v1/clusters | python3 -m json.tool         # all clusters
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

## Password management (SDDC Manager appliance SSH)

```bash
lookup_passwords      # asks for an account with the role ADMIN, then shows the passwords
```

**This prints passwords on the screen.** Don't save or share the output. To change or rotate a password, use the password page in SDDC Manager, and not the single product. Source: [VCF administration guide](https://docs.vmware.com/en/VMware-Cloud-Foundation/4.4/vcf-admin/GUID-24B42A36-1F37-4407-957D-F1A1C869411D.html).

## See also

- [VCF Operations](../../../virtualization/vmware/products/vmware-cloud-foundation/operations/procedures/)
- [VCF Troubleshooting](../../../virtualization/vmware/products/vmware-cloud-foundation/troubleshooting/common-issues/)
