---
tags:
  - confluence
  - operations
description: "Confluence commands and REST API examples for Data Center and Cloud: service, search with CQL, pages, labels, spaces, people, backup and index."
---
# Confluence — CLI Reference

<div class="kb-summary">
Commands and API examples for Data Center and Cloud.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
a: "Token in\na file"
b: "api command"
c: "Confluence"
a -> b
b -> c: "HTTPS"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a login on the server for the service commands, and a token for the API
- **Changes:** the commands only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

## Service

```bash
sudo /etc/init.d/confluence stop
sudo /etc/init.d/confluence start
curl -s http://localhost:8090/status
```

If you made a systemd unit yourself, use `systemctl`. See [Atlassian's example](https://confluence.atlassian.com/confkb/run-confluence-as-a-systemd-service-on-linux-937177781.html).

## Sign In Without Showing the Token

```bash
export CONF_URL=https://confluence.example.com
export CONF_TOKEN_FILE=~/.conf-token      # a file that only you can read: chmod 600
api() { curl -sSf -K <(printf 'header = "Authorization: Bearer %s"\n' "$(cat "$CONF_TOKEN_FILE")") "$@"; }
```

The token goes through a hidden file, so other people on the server don't see it with `ps`.

## Data Center

### Version and Size

```bash
api "$CONF_URL/rest/api/server-information" | python3 -m json.tool
api "$CONF_URL/rest/api/instance-metrics"
api "$CONF_URL/rest/api/accessmode"
```

### Search

CQL is the search language of Confluence.

```bash
api -G "$CONF_URL/rest/api/content/search" \
  --data-urlencode 'cql=space = "OPS" AND type = page AND title ~ "backup"' \
  --data-urlencode limit=25 | python3 -c '
import json, sys
for p in json.load(sys.stdin)["results"]: print(p["id"], p["title"])'
```

| You want | CQL |
|---|---|
| Changed in the last 7 days | `type = page AND lastmodified > now("-7d")` |
| Not changed for two years | `type = page AND lastmodified < now("-730d")` |
| With a label | `label = "runbook" AND space = "OPS"` |
| All pages under one page | `ancestor = 123456` |
| Written by one person | `creator = "jdoe"` |

You get one part of the list at a time. Go on with `start=25`, `start=50` until the list is empty.

### Read a Page

```bash
api "$CONF_URL/rest/api/content/<page_id>?expand=body.storage,version,space"
api "$CONF_URL/rest/api/content/<page_id>/restriction/byOperation"
```

### Create a Page

!!! warning "This changes Confluence"
    Watchers get a mail.

```bash
cat > page.json <<'JSON'
{"type": "page", "title": "Test page", "space": {"key": "OPS"},
 "body": {"storage": {"value": "<p>Hello</p>", "representation": "storage"}}}
JSON
api -X POST -H 'Content-Type: application/json' -d @page.json "$CONF_URL/rest/api/content"
```

### Change a Page

Read the version first, and send the **next** number. If someone else was faster, you get an error, and nothing is lost.

```bash
cat > change.json <<'JSON'
{"type": "page", "title": "Test page", "version": {"number": 2},
 "body": {"storage": {"value": "<p>New text</p>", "representation": "storage"}}}
JSON
api -X PUT -H 'Content-Type: application/json' -d @change.json "$CONF_URL/rest/api/content/<page_id>"
```

The new text replaces the **whole** page.

### Labels

```bash
api "$CONF_URL/rest/api/content/<page_id>/label"
api -X POST -H 'Content-Type: application/json' -d '[{"prefix": "global", "name": "runbook"}]' "$CONF_URL/rest/api/content/<page_id>/label"
```

### Spaces

```bash
api "$CONF_URL/rest/api/space?limit=100"
api "$CONF_URL/rest/api/space/OPS/permissions" | python3 -m json.tool
api -X PUT "$CONF_URL/rest/api/space/OPS/archive"
```

The last command archives the space. Undo it with `/restore` in place of `/archive`.

### People and Groups

```bash
api "$CONF_URL/rest/api/user?username=jdoe"
api "$CONF_URL/rest/api/user/memberof?username=jdoe"
api "$CONF_URL/rest/api/group/confluence-administrators/member?limit=200"
```

These two change something: the first puts a person into a group, the second turns off an account.

```bash
api -X PUT "$CONF_URL/rest/api/user/jdoe/group/ops-team"
api -X PUT "$CONF_URL/rest/api/admin/user/jdoe/disable"
```

### Back Up a Space

```bash
api -X POST -H 'Content-Type: application/json' -d '{"spaceKeys": ["OPS"], "keepPermanently": false}' "$CONF_URL/rest/api/backup-restore/backup/space"
api "$CONF_URL/rest/api/backup-restore/jobs/<job_id>"
```

Wait for `FINISHED`. Confluence deletes the file after three days, so copy it.

### Index

From version 10.2 or later. It's not in Atlassian's list for 9.2:

```bash
api "$CONF_URL/rest/api/index/reindex"
```

This only shows how far a reindex is. Start one [on the web page](../procedures/index.md#rebuild-the-search-index), so that you see the warnings.

## Cloud

Cloud uses your e-mail address and an API token. Put this line into a file with `chmod 600`: `user = "you@example.com:<token>"`

```bash
export SITE=https://<your_site>.atlassian.net
capi() { curl -sSf -K ~/.conf-cloud "$@"; }
capi "$SITE/wiki/api/v2/spaces?limit=25"
capi "$SITE/wiki/api/v2/spaces/<space_id>/pages?limit=25"
capi "$SITE/wiki/api/v2/pages/<page_id>?body-format=storage"
capi -G "$SITE/wiki/rest/api/content/search" --data-urlencode 'cql=type = page AND label = "runbook"'
```

- Cloud needs the **ID number** of a space, not its key
- The next part of a list is in `_links.next`. Don't use `start`
- The old address `/wiki/rest/api/content/<page_id>` is gone. See [Integrations](../../architecture/integrations/index.md#rest-api)

## Database

Only read. **Never change data in the database.** Confluence keeps data in memory and in the index too.

```bash
psql -h <database> -U confluence -d confluence -c "SELECT count(*) FROM content WHERE contenttype = 'PAGE' AND prevver IS NULL AND content_status = 'current';"
psql -h <database> -U confluence -d confluence -c "SELECT pg_size_pretty(pg_database_size('confluence'));"
```

## If a Command Fails

| Answer | Meaning |
|---|---|
| 401 | The token is wrong or too old |
| 403 | This person may not do it, or basic sign-in is turned off |
| 404 | It doesn't exist, **or you may not see it** |
| 409 | Someone changed the page. Read the version again |
| 429 | Too many requests. Wait, then go on more slowly |

Sources: [Data Center API](https://developer.atlassian.com/server/confluence/rest/), [Cloud API v2](https://developer.atlassian.com/cloud/confluence/rest/v2/intro/).

## See also

- [Scripts](../scripts/index.md)
- [Authentication](../../security/authentication/index.md)
