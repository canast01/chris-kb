---
tags:
  - aria-suite-lifecycle
  - operations
description: "Top-10 Aria Suite Lifecycle (LCM) REST API calls for product installation, upgrades, locker management, and certificate operations."
---
# Aria Suite Lifecycle Cheat Sheet

*Applies to: All products*

<div class="kb-summary">
Top-10 Aria Suite Lifecycle (LCM) REST API calls for product installation, upgrades, locker management, and certificate operations.
</div>
![Aria Suite Lifecycle Cheat Sheet](../../assets/reference-cheat-sheets-aria-suite-lifecycle.svg)

## REST API

```bash
BASE="https://lcm/lcm/api"
CA=/path/to/lcm-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
read -rsp 'Aria Suite Lifecycle password: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s --cacert "$CA" -K <(printf 'user = "admin@local:%s"\n' "$PW") "$@"; }

# Environments
api $BASE/v2/environments | python3 -m json.tool                # all environments
api "$BASE/v2/environments/<env-id>" | python3 -m json.tool     # environment detail

# Products in an environment
api "$BASE/v2/environments/<env-id>/products" | python3 -m json.tool

# Locker (credential store)
api $BASE/v2/locker/passwords | python3 -m json.tool            # stored password entries: may hold sensitive details, never share the output
api $BASE/v2/locker/certificates | python3 -m json.tool         # stored certs
api $BASE/v2/locker/licenses | python3 -m json.tool             # stored licenses

# Certificates
api -X POST $BASE/v2/locker/certificates/import \
  -H "Content-Type: application/json" \
  -d '{"alias":"my-cert","certificateChain":"-----BEGIN CERTIFICATE-----\n..."}' # import cert

# Upgrades
api $BASE/v2/lcm/upgrades | python3 -m json.tool                # upgrade tasks
api $BASE/v2/lcm/request/<req-id> | python3 -m json.tool        # request status

# Requests (track async ops)
api $BASE/v2/requests | python3 -m json.tool                    # all recent requests
unset PW
```

## See also

- [Aria Suite Lifecycle Procedures](../../../virtualization/vmware/products/aria-suite-lifecycle/operations/procedures/)
- [Aria Suite Lifecycle Troubleshooting](../../../virtualization/vmware/products/aria-suite-lifecycle/troubleshooting/common-issues/)
