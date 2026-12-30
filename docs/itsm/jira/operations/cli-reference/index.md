---
tags:
  - jira
  - operations
  - cli
  - api
description: "Jira commands and REST API examples for Data Center and Cloud: service, tickets, JQL search, sprints, index, cluster and acli."
---
# Jira — CLI Reference

<div class="kb-summary">
Commands and API calls for Jira Data Center and Cloud.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
a: "Server\nsystemctl, logs"
b: "Data Center API\n/rest/api/2"
c: "Cloud API\n/rest/api/3"
j: "Jira"
a -> j
b -> j
c -> j
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a login on the node, or a token for the API
- **Changes:** commands with **POST**, **PUT** or **restart** change something
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

## On the Server

| Task | Command |
|---|---|
| State | `systemctl status jira` |
| Start, stop | `sudo systemctl start jira`, `sudo systemctl stop jira` |
| Without systemd | `sudo /etc/init.d/jira start` |
| Is it up? | `curl -s http://localhost:8080/status` |
| Jira's log | `<local_home>/log/atlassian-jira.log` |
| Start problems | `<install>/logs/catalina.out` |
| Who called what | `<install>/logs/access_log.<date>` |

Stopping a node ends the work of the people on it. Take it out of the load balancer first.

## Sign In to the API (Data Center)

```bash
export JIRA_URL=https://jira.example.com
export JIRA_TOKEN_FILE=~/.jira-token      # a file that only you can read: chmod 600
api() { curl -sSf -K <(printf 'header = "Authorization: Bearer %s"\n' "$(cat "$JIRA_TOKEN_FILE")") "$@"; }
```

Never write a token into the command itself. Everyone on the computer can see it with `ps`, and it stays in your history.

## Tickets

```bash
# Read
api "$JIRA_URL/rest/api/2/issue/PROJ-123?fields=summary,status,assignee" | jq .

# Create
api -H 'Content-Type: application/json' "$JIRA_URL/rest/api/2/issue" -d '{
  "fields": {"project": {"key": "PROJ"}, "issuetype": {"name": "Task"}, "summary": "Restore test"}}'

# Assign
api -X PUT -H 'Content-Type: application/json' "$JIRA_URL/rest/api/2/issue/PROJ-123/assignee" -d '{"name": "<user>"}'

# Comment
api -H 'Content-Type: application/json' "$JIRA_URL/rest/api/2/issue/PROJ-123/comment" -d '{"body": "Done"}'

# Add a label, and keep the others
api -X PUT -H 'Content-Type: application/json' "$JIRA_URL/rest/api/2/issue/PROJ-123" -d '{"update": {"labels": [{"add": "checked"}]}}'

# Which steps are possible? Then take one
api "$JIRA_URL/rest/api/2/issue/PROJ-123/transitions" | jq '.transitions[] | {id, name, to: .to.name}'
api -H 'Content-Type: application/json' "$JIRA_URL/rest/api/2/issue/PROJ-123/transitions" -d '{"transition": {"id": "<id>"}}'
```

Fields such as story points have a number that's different on each site. Find it with:

```bash
api "$JIRA_URL/rest/api/2/field" | jq -r '.[] | select(.custom) | [.id, .name] | @tsv'
```

## Search With JQL

```bash
api -G "$JIRA_URL/rest/api/2/search" --data-urlencode 'jql=project = PROJ AND resolution = Unresolved' \
  --data-urlencode 'fields=summary,status' --data-urlencode 'startAt=0' --data-urlencode 'maxResults=100' \
  | jq -r '"Total: \(.total)", (.issues[] | [.key, .fields.summary] | @tsv)'
```

**You get one page only.** If *Total* is bigger, ask again with `startAt=100`, and so on.

| Find | JQL |
|---|---|
| My open work | `assignee = currentUser() AND resolution = Unresolved` |
| Not changed for 30 days | `resolution = Unresolved AND updated <= -30d` |
| Nobody works on it | `assignee IS EMPTY AND resolution = Unresolved` |
| Current sprint | `sprint IN openSprints()` |
| Done this week | `resolved >= startOfWeek()` |
| Was once blocked | `status WAS "Blocked"` |
| Late | `duedate < now() AND resolution = Unresolved` |

`issueFunction` isn't part of Jira. It needs the app ScriptRunner.

## Boards and Sprints

```bash
api "$JIRA_URL/rest/agile/1.0/board?projectKeyOrId=PROJ" | jq '.values[] | {id, name, type}'
api "$JIRA_URL/rest/agile/1.0/board/<board_id>/sprint?state=active" | jq '.values[] | {id, name, endDate}'
api "$JIRA_URL/rest/agile/1.0/sprint/<sprint_id>/issue?fields=summary,status" | jq -r '.issues[].key'
```

## Admin (Data Center)

```bash
api "$JIRA_URL/rest/api/2/serverInfo" | jq '{version, baseUrl}'
api "$JIRA_URL/rest/api/2/cluster/nodes" | jq '.[] | {nodeId, state, alive, nodeVersion}'
api "$JIRA_URL/rest/api/2/index/summary" | jq .issueIndex
api "$JIRA_URL/rest/api/2/reindex/progress" | jq .
api "$JIRA_URL/rest/api/2/group/member?groupname=jira-administrators" | jq -r '.values[].name'
```

!!! warning "Build the index again"
    ```bash
    api -X POST "$JIRA_URL/rest/api/2/reindex?type=BACKGROUND"
    ```
    `type=FOREGROUND` locks a Jira with one node. The type belongs in the **address**. The old page sent it as JSON, where Jira ignores it. On a cluster, use [the steps with the load balancer](../procedures/index.md#build-the-index-again).

!!! danger "Project roles: PUT replaces, POST adds"
    `PUT /rest/api/2/project/PROJ/role/<id>` removes everyone who isn't in your list.

## Cloud

Cloud needs your e-mail address and an [API token](https://support.atlassian.com/atlassian-account/docs/manage-api-tokens-for-your-atlassian-account/):

```bash
# ~/.jira-cloud (chmod 600) has one line:   user = "you@example.com:<api_token>"
cloud() { curl -sSf -K ~/.jira-cloud "$@"; }
SITE=https://<site>.atlassian.net

cloud "$SITE/rest/api/3/myself" | jq '{displayName, accountId}'
cloud -G "$SITE/rest/api/3/search/jql" --data-urlencode 'jql=project = PROJ AND updated >= -7d' \
  --data-urlencode 'fields=summary' --data-urlencode 'maxResults=100' | jq '{next: .nextPageToken, keys: [.issues[].key]}'
```

- For the next page, add `nextPageToken=<next>`. There's no total number
- The search needs a limit, such as a project or a date
- People have an `accountId`, not a name. The parent is `"parent": {"key": "PROJ-1"}`
- Long texts, such as comments, are JSON (*Atlassian Document Format*) in version 3

## Atlassian CLI (Cloud Only)

```bash
acli jira auth login --web
acli jira workitem search --jql "project = PROJ" --limit 20
acli jira workitem view PROJ-123
```

Atlassian now recommends its newer *Teamwork Graph CLI*, and plans to end `acli`. Don't build something big on it. See [Atlassian's page](https://developer.atlassian.com/cloud/acli/guides/introduction/).

## See also

- [Scripts](../scripts/index.md)
- [Procedures](../procedures/index.md)
- [Integrations](../../architecture/integrations/index.md)
