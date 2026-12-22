---
tags:
  - jira
  - operations
description: "Jira operational procedures — story and epic creation, sprint management, backlog grooming, workflow configuration, user and permission management, board..."
---
# Jira — Procedures

<div class="kb-summary">
Jira operational procedures — story and epic creation, sprint management, backlog grooming, workflow configuration, user and permission management, board setup, and reporting.

*Applies to: Jira 9.x / Cloud*
</div>

```d2
direction: right

stories: "Stories" {shape: rectangle}
story_structure: "Story Structure" {shape: rectangle}
epics: "Epics" {shape: rectangle}
story_splitting: "Story Splitting" {shape: rectangle}
tasks: "Tasks" {shape: rectangle}
creating_tasks: "Creating Tasks" {shape: rectangle}

stories -> story_structure
story_structure -> epics
epics -> story_splitting
story_splitting -> tasks
tasks -> creating_tasks
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Stories

Story structure, acceptance criteria, story points, epics, and estimation.

## Story Structure

A well-formed user story answers: who needs this, what they need, and why.

Estimation tips:
- Use planning poker for team alignment
- Anchor estimates to reference stories the team knows
- If a story reaches 8 points, consider splitting it
- Avoid converting points to hours in team communication

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Set story points via API
curl -u user -X PUT \
  "https://your-instance.atlassian.net/rest/api/2/issue/PLAT-123" \
  -H "Content-Type: application/json" \
  -d '{"fields": {"customfield_10016": 5}}'

# Get story points for all issues in a sprint
curl -u user -G \
  "https://your-instance.atlassian.net/rest/api/2/search" \
  --data-urlencode 'jql=project = PLAT AND sprint in openSprints()' \
  --data-urlencode 'fields=summary,customfield_10016' \
  | jq '.issues[] | {key: .key, points: .fields.customfield_10016}'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `"errorMessages":["Field 'customfield_10016' cannot be set. It is not on the appropriate screen, or unknown."]` | Verify the custom field ID matches your Jira instance by checking Administration > Fields or using `curl -u user https://your-instance.atlassian.net/rest/api/2/field | jq '.[] | select(.name=="Story Points")'`. |
    | `jq: parse error: Invalid numeric literal at line 1 column 10` | Ensure the API response is valid JSON by removing any authentication errors; check credentials with `curl -u user https://your-instance.atlassian.net/rest/api/2/myself`. |

## Epics

Epics group related stories under a theme or deliverable.

```bash
read -rsp 'user password or API token: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s -K <(printf 'user = "user:%s"\n' "$PW") "$@"; }
# Create an epic
api -X POST \
  "https://your-instance.atlassian.net/rest/api/2/issue" \
  -H "Content-Type: application/json" \
  -d '{
    "fields": {
      "project": {"key": "PLAT"},
      "summary": "Storage Automation",
      "issuetype": {"name": "Epic"},
      "customfield_10011": "Storage Automation"
    }
  }'

# Link a story to an epic
api -X PUT \
  "https://your-instance.atlassian.net/rest/api/2/issue/PLAT-123" \
  -H "Content-Type: application/json" \
  -d '{"fields": {"customfield_10014": "PLAT-10"}}'

# List all stories in an epic
api -G \
  "https://your-instance.atlassian.net/rest/api/2/search" \
  --data-urlencode 'jql=project = PLAT AND "Epic Link" = PLAT-10'
unset PW
```

## Story Splitting

Split large stories using these patterns:

```bash
# Patterns for splitting
By workflow step:     One story per step in a user workflow
By data type:         Separate stories for each entity/type
By interface:         API first, then UI
By acceptance criterion: Each criterion becomes its own story
By happy/unhappy path: Core flow first, error handling separate
By permission level:  Admin view, user view as separate stories
```

| Signal | Action |
|--------|--------|
| Story > 8 points | Split before sprint planning |
| Multiple "and" clauses in title | Each clause is a separate story |
| Multiple system touches | Split by system boundary |
| Unclear acceptance criteria | Spike first, then story |

---

## Tasks

Task creation, sub-tasks, issue linking, workflow transitions, and bulk operations.

## Creating Tasks

Tasks represent technical work that does not map directly to a user story (infra changes, chores, spikes).

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Create a task via REST API
curl -u user -X POST \
  "https://your-instance.atlassian.net/rest/api/2/issue" \
  -H "Content-Type: application/json" \
  -d '{
    "fields": {
      "project": {"key": "PLAT"},
      "summary": "Upgrade Terraform AWS provider to v5",
      "issuetype": {"name": "Task"},
      "description": "Provider v5 required for new S3 features. See migration guide.",
      "priority": {"name": "Medium"},
      "assignee": {"name": "jsmith"},
      "labels": ["infrastructure", "terraform"]
    }
  }'

# Get a task by key
curl -u user \
  "https://your-instance.atlassian.net/rest/api/2/issue/PLAT-123"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `"errorMessages":["Issue Type 'Task' is not valid for project PLAT"]` | Check the project's available issue types via the project settings or use `curl -u user "https://your-instance.atlassian.net/rest/api/2/project/PLAT/issuetypes"` to list valid types. |

## Sub-tasks

Sub-tasks break a parent issue into trackable pieces of work.

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Create a sub-task
curl -u user -X POST \
  "https://your-instance.atlassian.net/rest/api/2/issue" \
  -H "Content-Type: application/json" \
  -d '{
    "fields": {
      "project": {"key": "PLAT"},
      "summary": "Test provider upgrade in dev environment",
      "issuetype": {"name": "Sub-task"},
      "parent": {"key": "PLAT-123"}
    }
  }'

# List sub-tasks for a parent issue
curl -u user \
  "https://your-instance.atlassian.net/rest/api/2/issue/PLAT-123" \
  | jq '.fields.subtasks[] | {key: .key, summary: .fields.summary, status: .fields.status.name}'
```

| Issue Type | Has Parent | Use Case |
|-----------|-----------|----------|
| Epic | No | Large theme |
| Story | Epic (optional) | User-facing feature |
| Task | Epic (optional) | Technical work |
| Bug | Epic (optional) | Defect |
| Sub-task | Story / Task / Bug | Work breakdown |

## Issue Linking

Link issues to express relationships: blocks, is blocked by, duplicates, relates to.

```bash
read -rsp 'user password or API token: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s -K <(printf 'user = "user:%s"\n' "$PW") "$@"; }
# Create an issue link
api -X POST \
  "https://your-instance.atlassian.net/rest/api/2/issueLink" \
  -H "Content-Type: application/json" \
  -d '{
    "type": {"name": "Blocks"},
    "inwardIssue": {"key": "PLAT-123"},
    "outwardIssue": {"key": "PLAT-456"}
  }'

# List available link types
api \
  "https://your-instance.atlassian.net/rest/api/2/issueLinkType"

# Delete a link
api -X DELETE \
  "https://your-instance.atlassian.net/rest/api/2/issueLink/LINK_ID"
unset PW
```

| Link Type | Direction | Meaning |
|-----------|----------|---------|
| Blocks | A blocks B | A must complete before B starts |
| Clones | A clones B | A is a duplicate of B |
| Relates to | A relates to B | General relationship |
| Duplicates | A duplicates B | Same work tracked twice |

## Workflow Transitions

```bash
read -rsp 'user password or API token: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s -K <(printf 'user = "user:%s"\n' "$PW") "$@"; }
# Get available transitions for an issue
api \
  "https://your-instance.atlassian.net/rest/api/2/issue/PLAT-123/transitions" \
  | jq '.transitions[] | {id: .id, name: .name}'

# Perform a transition (move to "In Progress")
api -X POST \
  "https://your-instance.atlassian.net/rest/api/2/issue/PLAT-123/transitions" \
  -H "Content-Type: application/json" \
  -d '{"transition": {"id": "21"}}'

# Transition with a comment
api -X POST \
  "https://your-instance.atlassian.net/rest/api/2/issue/PLAT-123/transitions" \
  -H "Content-Type: application/json" \
  -d '{
    "transition": {"id": "31"},
    "update": {
      "comment": [{"add": {"body": "Deployed to prod — monitoring for 30 min"}}]
    }
  }'
unset PW
```

## Bulk Operations

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Bulk assign issues to a new assignee (via search + update loop)
ISSUES=$(curl -s -u user -G \
  "https://your-instance.atlassian.net/rest/api/2/search" \
  --data-urlencode 'jql=project = PLAT AND assignee = "olduser" AND status != Done' \
  | jq -r '.issues[].key')

for ISSUE in $ISSUES; do
  curl -s -u user -X PUT \
    "https://your-instance.atlassian.net/rest/api/2/issue/${ISSUE}" \
    -H "Content-Type: application/json" \
    -d '{"fields": {"assignee": {"name": "newuser"}}}' 
done

# Bulk transition via Jira UI:
# Board or issue list → select issues → Actions → Transition
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (401) Unauthorized` | Verify the API token is valid in the `-u user` parameter, or use `-H "Authorization: Bearer $TOKEN"` instead. |

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Add a label to multiple issues
for ISSUE in PLAT-100 PLAT-101 PLAT-102; do
  curl -s -u user -X POST \
    "https://your-instance.atlassian.net/rest/api/2/issue/${ISSUE}" \
    -H "Content-Type: application/json" \
    -d '{"update": {"labels": [{"add": "needs-review"}]}}'
done
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `{"errorMessages":["Authentication failed; invalid username, password, token, or CAPTCHA"]}` | Verify the API token is valid in the `-u user` parameter. |

---

## Reporting

Sprint reports, velocity, burndown charts, cumulative flow diagrams, and data exports.

## Sprint Reports

Sprint reports show which issues were completed, incomplete, or removed during a sprint.

```bash
read -rsp 'user password or API token: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s -K <(printf 'user = "user:%s"\n' "$PW") "$@"; }
# Get sprint report data via API
api \
  "https://your-instance.atlassian.net/rest/greenhopper/1.0/rapid/charts/sprintreport?rapidViewId=10&sprintId=42"

# List all sprints for a board
api \
  "https://your-instance.atlassian.net/rest/agile/1.0/board/10/sprint?state=closed&maxResults=10"

# Get issues completed in a sprint
api \
  "https://your-instance.atlassian.net/rest/agile/1.0/sprint/42/issue?jql=status+in+(Done,Resolved)"
unset PW
```

Key sprint metrics to review:
- Commitment (story points planned at sprint start)
- Completed points vs committed points
- Issues added mid-sprint (scope creep)
- Carried-over issues (not completed)

## Velocity Chart

Velocity measures average story points completed per sprint. Use it for capacity planning.

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Fetch velocity data (GreenHopper endpoint)
curl -u user \
  "https://your-instance.atlassian.net/rest/greenhopper/1.0/rapid/charts/velocity?rapidViewId=10"

# Export last 10 sprints of velocity data with jq
curl -s -u user \
  "https://your-instance.atlassian.net/rest/greenhopper/1.0/rapid/charts/velocity?rapidViewId=10" \
  | jq '.velocityStatEntries | to_entries[] | {sprint: .key, completed: .value.completed.value, estimated: .value.estimated.value}'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `jq: error (at <stdin>:1): Cannot index null with string "velocityStatEntries"` | Confirm the rapidViewId=10 exists and the GreenHopper endpoint is enabled; check the board ID with `curl -s -u user "https://your-instance.atlassian.net/rest/greenhopper/1.0/rapidviews/list" | jq '.views'`. |

| Metric | Formula | Use |
|--------|---------|-----|
| Velocity | Avg completed points / sprint | Sprint capacity planning |
| Predictability | Completed / committed | Team reliability signal |
| Scope creep rate | Mid-sprint added / committed | Process health indicator |

## Burndown Chart

Burndown shows remaining work over a sprint's timeline. A healthy burndown trends toward zero at sprint end.

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Fetch burndown data
curl -u user \
  "https://your-instance.atlassian.net/rest/greenhopper/1.0/rapid/charts/scopechangeburndownchart?rapidViewId=10&sprintId=42"

# Get current sprint remaining work via JQL
curl -u user -G \
  "https://your-instance.atlassian.net/rest/api/2/search" \
  --data-urlencode 'jql=sprint in openSprints() AND project = PLAT AND status != Done' \
  --data-urlencode 'fields=summary,story_points,status' \
  | jq '[.issues[].fields.customfield_10016 // 0] | add'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (401) Unauthorized` | Verify your Jira API token is valid in the `-u user` parameter. |

## Cumulative Flow Diagram (CFD)

CFD shows how many issues are in each status over time. Widening bands indicate bottlenecks.

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Fetch CFD data
curl -u user \
  "https://your-instance.atlassian.net/rest/greenhopper/1.0/rapid/charts/cumulativeflowdiagram?rapidViewId=10&swimlaneId=0&fromDate=2025-01-01&toDate=2025-03-31"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `{"errorMessages":["Invalid rapidViewId: 10"],"errors":{}}` | Confirm the board ID exists by listing available boards with `curl -u user "https://your-instance.atlassian.net/rest/greenhopper/1.0/boards"`. |

Interpreting the CFD:
- **Widening "In Progress" band** — WIP is accumulating, throughput is slower than input
- **Flat "Done" band** — work is not being completed
- **Steep "To Do" drop** — sudden scope removal
- **Parallel bands** — healthy, consistent flow

## JQL for Reporting

```bash
# Issues closed in the last 2 weeks
project = PLAT AND status changed to Done after "-2w"

# Issues created but not resolved in 30 days
project = PLAT AND created <= "-30d" AND resolution = Unresolved

# Bugs by priority
project = PLAT AND issuetype = Bug AND status != Done ORDER BY priority ASC

# Issues by assignee with story points
project = PLAT AND sprint in openSprints() AND assignee is not EMPTY
```

## Exporting Data

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Export issues to CSV via REST API
curl -u user -G \
  "https://your-instance.atlassian.net/rest/api/2/search" \
  --data-urlencode 'jql=project = PLAT AND sprint in closedSprints()' \
  --data-urlencode 'fields=summary,assignee,status,story_points,resolutiondate' \
  --data-urlencode 'maxResults=500' \
  | jq -r '.issues[] | [.key, .fields.summary, .fields.status.name, (.fields.customfield_10016 // ""), (.fields.resolutiondate // "")] | @csv' \
  > sprint_data.csv

# Export via Jira UI
# Issues → Export → CSV (all fields) or Excel
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `jq: error (at <stdin>:1): Cannot index number with string "fields"` | The custom field ID `customfield_10016` may not exist in your instance; run `curl -u user "https://your-instance.atlassian.net/rest/api/2/field" | jq '.[] | select(.name=="Story Points")'` to find the correct field ID. |

| Report | Location in Jira | Frequency |
|--------|-----------------|-----------|
| Sprint Report | Board → Reports → Sprint Report | End of each sprint |
| Velocity | Board → Reports → Velocity Chart | Sprint planning |
| Burndown | Board → Reports → Burndown | Daily standup |
| CFD | Board → Reports → Cumulative Flow | Weekly |
| Created vs Resolved | Project → Reports → Created vs Resolved | Monthly |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Jira — Health Checks](../health-checks/)
- [Jira — CLI Reference](../cli-reference/)
- [Jira — Common Issues](../../troubleshooting/common-issues/)
