---
tags:
  - netapp
description: "Read-only Keystone API, Collector and ONTAP commands."
---
# NetApp Keystone — CLI Reference

<div class="kb-summary">
Read-only Keystone API, Collector and ONTAP commands.

*Applies to: Keystone STaaS*
</div>

```d2
direction: down

access_token: "Access token" {shape: rectangle}
customer_id: "Customer ID" {shape: rectangle}
subscriptions: "Subscriptions" {shape: rectangle}
current_usage: "Current usage" {shape: rectangle}

access_token -> customer_id
customer_id -> subscriptions
subscriptions -> current_usage
```

## Before you begin

- **Agreement:** your Keystone agreement and who runs the service decide what applies to you
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check with your KSM (Keystone Success Manager) or partner
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real Keystone system**

---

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

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/keystone-staas/rest-api/get-customer-consumption.html
```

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

The old `auth0` sign-in, BlueXP API calls and `/subscriptions/...` addresses aren't in the
NetApp guides used here, so they were removed. To check usage automatically, use
[`keystone_usage.py`](../scripts/).

## Keystone Collector

See the [Collector commands](../operations/cli-reference/).

## ONTAP capacity

```bash
# On the ONTAP cluster
volume show -fields size,used,available,percent-used,size-used-by-snapshots
storage aggregate show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/volume-show.html
```

**These results aren't your bill.** A volume's space guarantee alone doesn't tell you how
it's billed. Check **Usage type** in NetApp Console, and don't change a volume to try to
lower the bill.

---

## See also

- [NetApp Keystone — Overview](../../)
