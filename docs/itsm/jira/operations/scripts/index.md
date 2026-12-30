---
tags:
  - jira
  - operations
  - scripts
  - automation
description: "Tested scripts for Jira Data Center: check health and index, find old projects and move many tickets with a preview."
---
# Jira — Scripts

<div class="kb-summary">
Small, tested scripts for Jira Data Center.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
t: "Token in a\nprivate file"
s: "Script"
j: "Jira API"
r: "Result and\nexit code"
t -> s
s -> j
j -> r
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a [personal access token](../../security/authentication/index.md#personal-access-tokens). `check-jira.sh` needs a system admin, the others only the rights for the projects
- **Changes:** only `bulk-transition.sh --execute` changes something
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

All three are **tested**. They need `bash`, `curl` and `python3`, and work with Data Center, not Cloud.

**Prepare once:**

```bash
( umask 077; read -rsp 'Token: ' T; printf '%s' "$T" > ~/.jira-token ); echo
export JIRA_URL=https://jira.example.com JIRA_TOKEN_FILE=~/.jira-token
```

The token has all rights of its owner. Give it an end date, and use an own account for scripts.

## Check Jira

Checks status, nodes, versions and index. It only reads.

```bash
#!/bin/bash
# check-jira.sh: check Jira Data Center. It only reads.
# Usage:  JIRA_URL=https://jira.example.com JIRA_TOKEN_FILE=~/.jira-token ./check-jira.sh
# Exit codes: 0 = all OK, 1 = a problem was found, 2 = something could not be checked
set -uo pipefail
: "${JIRA_URL:?Set JIRA_URL}" "${JIRA_TOKEN_FILE:?Set JIRA_TOKEN_FILE}"
case "$JIRA_URL" in https://*|http://localhost*|http://127.0.0.1*) ;; *) echo "Use https" >&2; exit 2;; esac
TOKEN=$(cat "$JIRA_TOKEN_FILE") && [ -n "$TOKEN" ] || { echo "Can't read the token" >&2; exit 2; }
# The token goes through a config file descriptor, so "ps" doesn't show it
api() { curl -sSf --max-time 30 -K <(printf 'header = "Authorization: Bearer %s"\n' "$TOKEN") "$JIRA_URL$1"; }
RC=0
bad()  { echo "PROBLEM  $*"; RC=$(( RC == 2 ? 2 : 1 )); }
cant() { echo "UNKNOWN  $*"; RC=2; }

# 1. Status page
S=$(curl -s --max-time 30 "$JIRA_URL/status")
case "$S" in *'"RUNNING"'*) echo "OK       Jira says RUNNING";; "") cant "no answer from $JIRA_URL/status";; *) bad "status is $S";; esac

# 2. Nodes (a Jira that is not a cluster answers 405)
if N=$(api /rest/api/2/cluster/nodes 2>&1); then
  OUT=$(python3 -c '
import json, sys
nodes = json.load(sys.stdin)
versions = {n.get("nodeVersion") for n in nodes}
for n in nodes:
    good = n.get("state") == "ACTIVE" and n.get("alive") is True
    print("OK      " if good else "PROBLEM ", "node", n.get("nodeId"), n.get("state"), "" if n.get("alive") else "no heartbeat")
if len(versions) > 1: print("PROBLEM ", "nodes run different versions:", *sorted(map(str, versions)))
if not nodes: print("PROBLEM ", "the node list is empty")' <<< "$N") || OUT=""
  [ -n "$OUT" ] && echo "$OUT" || cant "the node list can't be read"
  case "$OUT" in *PROBLEM*) RC=$(( RC == 2 ? 2 : 1 ));; esac
else
  case "$N" in *405*) echo "OK       not a cluster";; *) cant "nodes: $N";; esac
fi

# 3. Search index on the node that answers
if I=$(api /rest/api/2/index/summary 2>&1); then
  OUT=$(python3 -c '
import json, sys
d = json.load(sys.stdin); i = d["issueIndex"]
want = i["countInDatabase"] - i.get("countInArchive", 0); have = i["countInIndex"]
good = i["indexReadable"] and abs(want - have) <= max(10, want // 1000)
print("OK      " if good else "PROBLEM ", "index on", d["nodeId"], "has", have, "of", want, "issues")' <<< "$I" 2>/dev/null) || OUT=""
  [ -n "$OUT" ] && echo "$OUT" || cant "the index report can't be read"
  case "$OUT" in *PROBLEM*) RC=$(( RC == 2 ? 2 : 1 ));; esac
else
  cant "index: $I"
fi
exit $RC
```

Your monitoring can use the exit code. **2 is not OK**: it means that the script couldn't check something.

## Old Projects

Lists projects without a change for 180 days, or another number that you choose. It only reads.

```bash
#!/bin/bash
# old-projects.sh: list projects without a change for a long time. It only reads.
# Usage:  JIRA_URL=https://jira.example.com JIRA_TOKEN_FILE=~/.jira-token ./old-projects.sh [days]
# Exit codes: 0 = list is complete, 2 = something failed, so don't trust the list
set -euo pipefail
: "${JIRA_URL:?Set JIRA_URL}" "${JIRA_TOKEN_FILE:?Set JIRA_TOKEN_FILE}"
case "$JIRA_URL" in https://*|http://localhost*|http://127.0.0.1*) ;; *) echo "Use https" >&2; exit 2;; esac
DAYS=${1:-180}
case "$DAYS" in ''|*[!0-9]*) echo "Days must be a number" >&2; exit 2;; esac
TOKEN=$(cat "$JIRA_TOKEN_FILE")
api() { curl -sSf --max-time 60 -K <(printf 'header = "Authorization: Bearer %s"\n' "$TOKEN") "$@"; }
KEYS=$(api "$JIRA_URL/rest/api/2/project" | python3 -c '
import json, sys
print("\n".join(p["key"] for p in json.load(sys.stdin)))') || { echo "Can't read the projects" >&2; exit 2; }
[ -n "$KEYS" ] || { echo "This token sees no projects" >&2; exit 2; }
for K in $KEYS; do
  # Quotes around the key: a key such as AND or IN is also a JQL word
  N=$(api -G "$JIRA_URL/rest/api/2/search" --data-urlencode "jql=project = \"$K\" AND updated >= -${DAYS}d" \
      --data-urlencode maxResults=0 | python3 -c 'import json, sys; print(json.load(sys.stdin)["total"])') \
    || { echo "Can't check $K" >&2; exit 2; }
  [ "$N" -gt 0 ] || echo "$K"
done
echo "Checked $(wc -l <<< "$KEYS" | tr -d ' ') projects. The ones above had no change in $DAYS days." >&2
```

The token must see **all** projects. Otherwise some are missing in the list. Ask the owner before you [archive](../procedures/index.md#close-a-project) one.

## Move Many Tickets

Moves tickets to another status. Without `--execute`, it only shows what it would do.

```bash
#!/bin/bash
# bulk-transition.sh: move all matching issues to another status (Jira Data Center)
# Preview (default):  ./bulk-transition.sh "project = PROJ AND status = 'To Do'" "In Progress"
# Make the changes:   add --execute at the end
# Exit codes: 0 = all OK, 1 = an issue was skipped or failed, 2 = nothing was changed
set -euo pipefail
: "${JIRA_URL:?Set JIRA_URL}" "${JIRA_TOKEN_FILE:?Set JIRA_TOKEN_FILE}"
case "$JIRA_URL" in https://*|http://localhost*|http://127.0.0.1*) ;; *) echo "Use https" >&2; exit 2;; esac
[ $# -ge 2 ] && [ -n "$1" ] && [ -n "$2" ] || { echo "Usage: $0 <jql> <target-status> [--execute]" >&2; exit 2; }
JQL=$1; export TARGET_STATUS=$2; MODE=${3:-preview}; MAX=500
case "$MODE" in preview|--execute) ;; *) echo "Unknown option: $MODE" >&2; exit 2;; esac
TOKEN=$(cat "$JIRA_TOKEN_FILE") || exit 2
api() { curl -sSf --max-time 60 -K <(printf 'header = "Authorization: Bearer %s"\n' "$TOKEN") "$@"; }

KEYS=$(api -G "$JIRA_URL/rest/api/2/search" --data-urlencode "jql=$JQL" \
  --data-urlencode fields=key --data-urlencode "maxResults=$MAX" | python3 -c '
import json, sys
d = json.load(sys.stdin)
keys = [i["key"] for i in d["issues"]]
if d["total"] > len(keys):
    sys.exit("Too many issues for one run: %d. Make the JQL narrower." % d["total"])
print("\n".join(keys))') || { echo "Can't get the issue list" >&2; exit 2; }
[ -n "$KEYS" ] || { echo "No matching issues"; exit 0; }
echo "Issues: $(wc -l <<< "$KEYS" | tr -d ' ') | New status: $TARGET_STATUS | Mode: $MODE"
if [ "$MODE" = "--execute" ]; then
  read -r -p "Type CHANGE to update these issues: " OK || OK=""
  [ "$OK" = "CHANGE" ] || { echo "Cancelled"; exit 2; }
fi
DONE=0; PROBLEMS=0
for KEY in $KEYS; do
  if ! ID=$(api "$JIRA_URL/rest/api/2/issue/$KEY/transitions" | python3 -c '
import json, os, sys
want = os.environ["TARGET_STATUS"].lower()
ids = [t["id"] for t in json.load(sys.stdin)["transitions"] if t["to"]["name"].lower() == want]
print(ids[0] if len(ids) == 1 else "")'); then
    echo "  FAIL $KEY: can't read its transitions"; PROBLEMS=$((PROBLEMS + 1))
  elif [ -z "$ID" ]; then
    echo "  SKIP $KEY: no single matching transition"; PROBLEMS=$((PROBLEMS + 1))
  elif [ "$MODE" = "preview" ]; then
    echo "  PREVIEW $KEY: would use transition $ID"; DONE=$((DONE + 1))
  elif api -o /dev/null -H "Content-Type: application/json" \
      -d "{\"transition\": {\"id\": \"$ID\"}}" "$JIRA_URL/rest/api/2/issue/$KEY/transitions"; then
    echo "  OK $KEY"; DONE=$((DONE + 1))
  else
    echo "  FAIL $KEY"; PROBLEMS=$((PROBLEMS + 1))
  fi
done
echo "Mode: $MODE | OK: $DONE | Skipped or failed: $PROBLEMS"
[ "$PROBLEMS" -eq 0 ] || exit 1
```

!!! warning "Read the preview first"
    There's no undo. Each change can send mails and start automation rules. Tickets that need extra fields for the step will fail, and the script tells you.

## Verify

```bash
./check-jira.sh; echo "exit code: $?"
```

Test each script on a test system. Then break something on purpose, for example a wrong token, and check that you get an error and not an OK.

## See also

- [CLI Reference](../cli-reference/index.md)
- [Health Checks](../health-checks/index.md)
- [Backup and Restore](../backup-restore/index.md)
