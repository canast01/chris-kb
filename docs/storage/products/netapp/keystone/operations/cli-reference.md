---
tags:
  - netapp
  - operations
description: "Read-only commands for Keystone: check the Collector and its version, read subscriptions and usage with the API, and look at ONTAP capacity."
---
# NetApp Keystone — CLI Reference

<div class="kb-summary">
Check the Collector, read your usage with the API, and look at ONTAP capacity.

*Applies to: NetApp Keystone STaaS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
w: "What do you\nwant to know?" {shape: diamond}
c: "Is data sent?\nCollector"
a: "How much do we use?\nKeystone API"
o: "Which volume is big?\nONTAP"
w -> c
w -> a
w -> o
```
## Before you begin

- **Agreement:** your Keystone agreement decides what applies to you
- **Access:** use your own account, with only the access that you need
- **Changes:** get approval, and ask your Keystone Success Manager (KSM) or partner
- **Testing:** the steps follow NetApp's guides, but **weren't run on a real Keystone system**

## Check the Collector

```bash
# On the Collector
curl -sS -w '\nHTTP %{http_code}\n' http://127.0.0.1:7777/uber/health
sudo journalctl -u ks-collector --since "1 hour ago"
sudo journalctl -u ks-health --since "1 hour ago"
sudo journalctl -u ks-autoupdate --since "1 day ago"
```

Official help: [NetApp Keystone, monitor health](https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html).

| Result | Meaning |
|---|---|
| `200` | Every monitored part is healthy |
| `503` | At least one part isn't healthy. Check `component_details` |
| `403` | The computer isn't on the allow list. **This says nothing about the Collector's health** |
| No reply | The check failed. Don't treat this as healthy |

Source: [health and logs](https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html)

## Check the version

```bash
# RPM-based systems
rpm -q keystone-collector

# Debian
dpkg -l | grep keystone-collector
```

Official help: [NetApp Keystone, upgrade](https://docs.netapp.com/us-en/keystone-staas/installation/upgrade.html).

NetApp uses a different package name, `keystone-collector-rhel9`, to install the Collector
on RHEL 9. On RHEL 9, run `rpm -q keystone-collector-rhel9` instead.

## Change settings

`keystone-collector-tui` opens a menu that **can change settings**. Get approval first:

```bash
keystone-collector-tui
```

Official help: [NetApp Keystone, configuration](https://docs.netapp.com/us-en/keystone-staas/installation/configuration.html).

| Task | Menu |
|---|---|
| Set up usage collection | **Configure > KS-Collector** |
| Edit the health check allow list | **Configure > Health Monitoring** |
| Create a support bundle | **Troubleshooting > Generate Support Bundle** |

## Keystone API

Create tokens in **Digital Advisor**. A refresh token works **only once**, and expires
after a week if it isn't used. Access tokens last one hour. Save each new refresh token in
your password vault. Source: [create tokens](https://docs.netapp.com/us-en/keystone-staas/rest-api/generate-tokens.html)

Save this as `keystone_read.sh`. **Don't paste it straight into a terminal**, because the
token prompt would read the next line as your token:

```bash
#!/usr/bin/env bash
# Read-only Keystone API requests. Don't run this with "bash -x".
set -u
API=https://api.activeiq.netapp.com/v1/keystone

read -rsp 'Access token: ' TOKEN; echo
[ -n "$TOKEN" ] || { echo "No access token was entered" >&2; exit 3; }
read -rp 'Customer ID, or press Enter to list them: ' CUSTOMER

# The token comes from a file descriptor, so it isn't on the command line.
# This doesn't follow redirects.
ks_get() {
    local path=$1
    shift
    curl -q -sS --fail --max-time 60 --get "$API/$path" "$@" \
        -H 'accept: application/json' \
        -H @<(printf 'authorizationToken: %s\n' "$TOKEN") \
        -w '\nHTTP %{http_code}\n'
}

if [ -z "$CUSTOMER" ]; then
    ks_get customers || exit 3
else
    for path in customer/subscriptions-info customer/consumption-details; do
        ks_get "$path" -d type=customer --data-urlencode "id=$CUSTOMER" || exit 3
    done
fi
```

Official help: [NetApp Keystone, get customer consumption](https://docs.netapp.com/us-en/keystone-staas/rest-api/get-customer-consumption.html).

Run it with `bash keystone_read.sh`, and enter an **access token** when asked. It isn't
shown or saved in your command history. If you don't know your customer ID, press Enter to
list them, then run the script again with the right ID. It passed tests with a local test
server, but **wasn't tested with NetApp's API**. `HTTP 200` only shows that the request
worked, so **check the data too**. Any other code means it failed, even without an error
message.

- **Header:** use `authorizationToken`, **not** `Authorization: Bearer`
- **Redirects:** don't add `-L`, because it could send your token to another server
- **Missing data:** an error, an empty list or missing usage **doesn't mean zero usage**
- **Format:** in NetApp's examples, current usage is under `result` and its numbers are
  text. Other replies use `results`
- **History:** NetApp's example for past usage uses a **staging** address. Don't send your
  token there. Use the address in the **EndPoint** row

Sources: [customers](https://docs.netapp.com/us-en/keystone-staas/rest-api/get-customer-list.html),
[subscriptions](https://docs.netapp.com/us-en/keystone-staas/rest-api/get-customer-subscriptions.html),
[usage](https://docs.netapp.com/us-en/keystone-staas/rest-api/get-customer-consumption.html)

To check your usage automatically, use [`keystone_usage.py`](scripts.md#keystone-usage).

## ONTAP capacity

```bash
# On the ONTAP cluster
volume show -fields size,used,available,percent-used,size-used-by-snapshots
storage aggregate show
```

Official help: [NetApp, volume show](https://docs.netapp.com/us-en/ontap-cli/volume-show.html).

**These results aren't your bill.** A volume's space guarantee alone doesn't tell you how
it's billed. Check **Usage type** in NetApp Console, and don't change a volume to try to
lower the bill.

## Verify

- The Collector returns `200`, and its log shows successful uploads
- The dashboard shows usage dated after the change
- Subscriptions, service levels and committed capacity match your agreement

## See also

- [Procedures](procedures.md)
- [Scripts](scripts.md)
- [Health Checks](health-checks.md)
