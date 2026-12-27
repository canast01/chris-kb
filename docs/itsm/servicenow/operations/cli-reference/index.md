---
tags:
  - servicenow
  - operations
description: "ServiceNow REST API with curl and Python: queries, paging, counting, import sets, safe sign-in, OAuth, the snc CLI, and queries that are silently ignored."
---
# ServiceNow — CLI Reference

<div class="kb-summary">
Read and change records with curl, Python and the ServiceNow CLI, and the traps that lead to wrong results without an error.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

y: "curl, Python,\nsnc"
a: "Sign-in"
q: "Query"
r: "Access rules"
d: "Result"

y -> a -> q -> r -> d
q -> d: "wrong field name:\nis ignored!" {style.stroke-dash: 4}
```

## Before you begin

- Use a separate account for each interface, with only the roles it needs. **Never `admin`.**
- Try it first on a test instance.
- *REST API Explorer* in ServiceNow builds and shows the calls for you.

## Sign in

For work by hand, in Bash:

```bash
export SN_INSTANCE="https://<instance>.service-now.com"
read -rp 'User: ' SN_USER; read -rsp 'Password: ' SN_PW; echo     # not saved in the history

# sn PATH [curl options]: the password goes to curl through a pipe, not the command line
sn() {
  local path="$1" pw="${SN_PW//\\/\\\\}"; shift; pw="${pw//\"/\\\"}"
  curl -sS --fail-with-body --max-time 60 -K <(printf 'user = "%s:%s"\n' "$SN_USER" "$pw") \
    -H 'Accept: application/json' -H 'Content-Type: application/json' "$@" "$SN_INSTANCE$path"
}
```

When you're done: `unset SN_PW`.

For scripts that run on their own, use OAuth or a password store. If that's not possible, `~/.netrc` keeps the password out of the command and the script. But it's **readable text**, so only on a protected server, and only for this account:

```bash
touch ~/.netrc && chmod 600 ~/.netrc     # keeps what is already in it
"${EDITOR:-vi}" ~/.netrc                 # add: machine <instance>.service-now.com login <user> password <password>
curl -sS --netrc "$SN_INSTANCE/api/now/table/incident?sysparm_limit=1"
```

## Read

```bash
sn /api/now/table/incident -G \
  --data-urlencode 'sysparm_query=active=true^priority=1^ORDERBYsys_id' \
  --data-urlencode 'sysparm_fields=number,short_description,state,assigned_to' \
  --data-urlencode 'sysparm_exclude_reference_link=true' \
  --data-urlencode 'sysparm_limit=50' | jq '.result'
```

| Parameter | For |
|---|---|
| `sysparm_query` | Filter. Build it in a list, then right-click the filter > *Copy query* |
| `sysparm_fields` | Only these fields. Makes it faster |
| `sysparm_limit`, `sysparm_offset` | Number, and where to start |
| `sysparm_display_value` | `false`: stored value, `true`: as shown, `all`: both |
| `sysparm_exclude_reference_link` | Leaves out the links |

| In the query | Meaning |
|---|---|
| `^` | and |
| `^OR` | or |
| `ISEMPTY`, `ISNOTEMPTY` | empty, not empty |
| `IN1,2` | one of these |
| `LIKE` | contains |
| `ORDERBY`, `ORDERBYDESC` | order |

## Count

```bash
sn /api/now/stats/incident -G \
  --data-urlencode 'sysparm_query=active=true' \
  --data-urlencode 'sysparm_count=true' \
  --data-urlencode 'sysparm_group_by=priority' | jq '.result'
```

## Create and change

```bash
sn /api/now/table/incident -X POST \
  -d '{"short_description": "Test, please ignore", "impact": "3", "urgency": "3"}' | jq '.result | {number, sys_id}'

sn /api/now/table/incident/<sys_id> -X PATCH \
  -d '{"work_notes": "Checked, disk is full"}' | jq '.result | {number, state, sys_updated_on}'
```

`DELETE` removes the record. **Don't delete tickets: close or cancel them.** Otherwise the history is missing. Deleted something by mistake? [Restore it](../backup-restore/index.md#restore-a-deleted-record).

## Traps

!!! danger "A wrong field name returns too much, not an error"
    By default, ServiceNow ignores an invalid part of the query and uses the rest. `actve=true^priority=4` returns **all** records with priority 4, also closed ones. If a script then changes "the result", it hits the wrong records.

So:

1. Before a script changes something, it must **check each record itself**. The [scripts](../scripts/index.md) do that.
2. The property `glide.invalid_query.returns_no_rows` = `true` makes invalid queries return nothing. It applies to the whole instance, so test it first.

More traps:

| Trap | What happens |
|---|---|
| Records you aren't allowed to see | They're missing, without a message. The limit is applied **before** access is checked, so a page can be empty although more follow |
| `sysparm_limit` missing or too small | You get part of it, and think it's everything |
| Name instead of `sys_id` for a user or group | The field can stay empty. Check the answer |
| `sysparm_display_value=true` | Text depends on language and settings. Compare stored values instead |
| Times | Stored in UTC, but shown in the time zone of the user |
| Rule on the server stops the change | Can look like success. Check the values in the answer |

## Read all records with Python

Follow the `next` link from the server. **Don't stop at the first empty page.**

```python
import os
import requests

INSTANCE = os.environ["SN_INSTANCE"]
session = requests.Session()        # reads user and password from ~/.netrc
session.headers["Accept"] = "application/json"


def read_all(table, query, fields, page=500):
    url = f"{INSTANCE}/api/now/table/{table}"
    params = {"sysparm_query": f"{query}^ORDERBYsys_id", "sysparm_fields": fields,
              "sysparm_limit": page, "sysparm_exclude_reference_link": "true"}
    rows, total = [], None
    while url:
        r = session.get(url, params=params, timeout=60)
        r.raise_for_status()
        rows += r.json()["result"]
        total = r.headers.get("X-Total-Count", total)
        url, params = r.links.get("next", {}).get("url"), None
        if url and not url.startswith(INSTANCE + "/"):
            raise RuntimeError(f"the next page is on another server: {url}")
    if total is not None and int(total) != len(rows):
        print(f"WARNING: {total} records match, {len(rows)} were readable")
    return rows


for i in read_all("incident", "active=true^priority=1", "sys_id,number,short_description"):
    print(i["number"], i["short_description"])
```

The warning appears if the account isn't allowed to see everything, or if records were added while reading.

## Import set

For data from other systems. The *transform map* checks it and finds existing records, so there are fewer duplicates than when writing directly into the table.

```bash
sn /api/now/import/<staging_table> -X POST \
  -d '{"u_name": "web01", "u_serial_number": "ABC123"}' | jq '.result[] | {status, table, sys_id, error_message}'
```

`result` is a **list**. Look at `status` for each entry: `inserted`, `updated`, `ignored`, `skipped` or `error`. The HTTP code alone says nothing about it.

For CIs, the [CMDB](../../asset-inventory/cmdb/index.md) page describes the better way.

## OAuth

For interfaces, OAuth is better than a user with a password: tokens expire, and can be revoked individually. Create the client in *Application Registry*. Which kinds of sign-in are possible depends on the release and your settings.

- Keep client secret and token in a password store, not in a script or ticket.
- Don't use *Resource Owner Password* for new interfaces: the program would still know the password.
- Send the token through a pipe, so that it isn't visible in the process list:

```bash
curl -sS -K <(printf 'header = "Authorization: Bearer %s"\n' "$TOKEN") \
  "$SN_INSTANCE/api/now/table/incident?sysparm_limit=1"
```

## ServiceNow CLI

Get `snc` from the [ServiceNow Store](https://store.servicenow.com/), and install the matching application on the instance.

```bash
snc configure profile set                          # asks for address, user and password
snc configure profile set --profile test
snc --help                                         # commands your instance offers
snc record query --table incident --query 'active=true^priority=1' \
  --fields number,short_description --limit 5 --profile test
```

Always give `--profile`, so that you don't hit production by mistake. Not built in: commands for plugins, update sets, scripts or automated tests. An instance can add its own commands.

## If it doesn't work

| Code | Usual cause |
|---|---|
| 400 | JSON or parameter is wrong |
| 401 | User or password wrong, account locked, or basic sign-in not allowed |
| 403 | Signed in, but not allowed |
| 404 | Record or table doesn't exist, or you're not allowed to see it |
| 429 | Too many calls. Wait, then more slowly |
| 5xx | Look on the instance, don't repeat endlessly |

## Sources

- [Table API](https://www.servicenow.com/docs/r/api-reference/rest-apis/c_TableAPI.html)
- [Aggregate API](https://www.servicenow.com/docs/r/api-reference/rest-apis/c_AggregateAPI.html)
- [Import Set API](https://www.servicenow.com/docs/r/api-reference/rest-apis/c_ImportSetAPI.html)
- [ServiceNow CLI commands](https://www.servicenow.com/docs/r/application-development/servicenow-cli/sn-cli-commands.html)

## See also

- [ServiceNow — Scripts](../scripts/index.md)
- [ServiceNow — Integration Patterns](../../architecture/integrations/index.md)
