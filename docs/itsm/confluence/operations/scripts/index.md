---
tags:
  - confluence
  - operations
description: "Tested scripts for Confluence Data Center: check health, find spaces that are open to everyone, and list old pages before they go to the trash."
---
# Confluence — Scripts

<div class="kb-summary">
Three tested scripts for checks and clean-up.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
a: "check-confluence.sh\nonly reads"
b: "open-spaces.sh\nonly reads"
c: "old-pages.sh\nlist, then trash"
a -> b
b -> c
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a [personal access token](../../security/authentication/index.md#personal-access-tokens) in a file with `chmod 600`. For `open-spaces.sh`: of an administrator
- **Changes:** only `old-pages.sh --trash` changes something, after you type `TRASH`
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

All three were **tested** against a stand-in server: good answers, bad answers, a wrong token, no answer, and a list that breaks in the middle. They need `bash`, `curl` and `python3`. They're for Data Center, not for Cloud.

## check-confluence

Shows OK, PROBLEM or UNKNOWN. UNKNOWN means that the script couldn't check, so **it's not good news**.

```bash
#!/bin/bash
# check-confluence.sh: check Confluence Data Center. It only reads.
# Usage:  CONF_URL=https://confluence.example.com CONF_TOKEN_FILE=~/.conf-token ./check-confluence.sh
# In a cluster, also set EXPECTED_NODES=3 (Confluence 10.2 and later)
# Exit codes: 0 = all OK, 1 = a problem was found, 2 = something could not be checked
set -uo pipefail
: "${CONF_URL:?Set CONF_URL}" "${CONF_TOKEN_FILE:?Set CONF_TOKEN_FILE}"
case "$CONF_URL" in https://*|http://localhost*|http://127.0.0.1*) ;; *) echo "Use https" >&2; exit 2;; esac
TOKEN=$(cat "$CONF_TOKEN_FILE") && [ -n "$TOKEN" ] || { echo "Can't read the token" >&2; exit 2; }
# The token goes through a config file descriptor, so "ps" doesn't show it
api() { curl -sSf --max-time 30 -K <(printf 'header = "Authorization: Bearer %s"\n' "$TOKEN") "$CONF_URL$1"; }
RC=0
ok()   { echo "OK       $*"; }
bad()  { echo "PROBLEM  $*"; RC=$(( RC == 2 ? 2 : 1 )); }
cant() { echo "UNKNOWN  $*"; RC=2; }
count() { python3 -c 'import json, sys; print(len(json.load(sys.stdin)["results"]))' 2>/dev/null; }

# 1. Status page
S=$(curl -s --max-time 30 "$CONF_URL/status")
case "$S" in *'"RUNNING"'*) ok "Confluence says RUNNING";; "") cant "no answer from $CONF_URL/status";; *) bad "status is $S";; esac

# 2. Can people save changes?
if A=$(api /rest/api/accessmode 2>&1); then
  case "$A" in *READ_WRITE*) ok "people can save changes";; *READ_ONLY*) bad "Confluence is in read-only mode";; *) cant "access mode: $A";; esac
else cant "access mode: $A"; fi

# 3. Search
if R=$(api '/rest/api/content/search?cql=type=page&limit=1' 2>&1) && N=$(count <<< "$R"); then
  if [ "$N" -gt 0 ]; then ok "search finds pages"; else bad "search finds no pages. Check the index"; fi
else cant "search: $R"; fi

# 4. Nodes
if [ -n "${EXPECTED_NODES:-}" ]; then
  if R=$(api '/rest/api/cluster/nodes?limit=100' 2>&1) && N=$(count <<< "$R"); then
    if [ "$N" -eq "$EXPECTED_NODES" ]; then ok "$N nodes"; else bad "$N nodes, but $EXPECTED_NODES expected"; fi
  else cant "nodes: $R"; fi
fi
exit $RC
```

`EXPECTED_NODES` needs a newer version. The address for nodes isn't in Atlassian's list for 9.2. There, look at the page **Clustering**.

## open-spaces

Lists the spaces that people can use without signing in. Compare the result with what you expect.

```bash
#!/bin/bash
# open-spaces.sh: list the spaces that people can use without signing in. It only reads.
# Usage:  CONF_URL=https://confluence.example.com CONF_TOKEN_FILE=~/.conf-token ./open-spaces.sh
# Use the token of an administrator. The script only finds spaces that this person can see.
# Exit codes: 0 = no open spaces, 1 = open spaces were found, 2 = the check is not complete
set -euo pipefail
: "${CONF_URL:?Set CONF_URL}" "${CONF_TOKEN_FILE:?Set CONF_TOKEN_FILE}"
case "$CONF_URL" in https://*|http://localhost*|http://127.0.0.1*) ;; *) echo "Use https" >&2; exit 2;; esac
TOKEN=$(cat "$CONF_TOKEN_FILE") || exit 2
api() { curl -sSf --max-time 60 -K <(printf 'header = "Authorization: Bearer %s"\n' "$TOKEN") "$@"; }

KEYS=""; START=0
while :; do
  PAGE=$(api "$CONF_URL/rest/api/space?limit=100&start=$START" | python3 -c '
import json, sys
for s in json.load(sys.stdin)["results"]: print(s["key"])') || { echo "STOP: can't read the list of spaces" >&2; exit 2; }
  [ -n "$PAGE" ] || break
  KEYS="$KEYS$PAGE"$'\n'; START=$((START + $(wc -l <<< "$PAGE")))
done
[ -n "$KEYS" ] || { echo "STOP: no spaces found. Is this the right person?" >&2; exit 2; }

OPEN=0; TOTAL=0
while read -r KEY; do
  [ -n "$KEY" ] || continue
  TOTAL=$((TOTAL + 1))
  RIGHTS=$(api "$CONF_URL/rest/api/space/$KEY/permissions/anonymous" | python3 -c '
import json, sys
ops = [p["operation"] for p in json.load(sys.stdin)]
print(", ".join(sorted(o["operationKey"] + " " + o["targetType"] for o in ops)))') \
    || { echo "STOP: can't read the rights of $KEY" >&2; exit 2; }
  [ -z "$RIGHTS" ] || { echo "OPEN  $KEY: $RIGHTS"; OPEN=$((OPEN + 1)); }
done <<< "$KEYS"
echo "Checked $TOTAL spaces. Open without sign-in: $OPEN"
[ "$OPEN" -eq 0 ] || exit 1
```

An open space works for people outside only if anonymous access is also on for the whole site. Correct both. See [Access Control](../../security/access-control/index.md#anonymous-access).

## old-pages

Finds pages that nobody changed for a long time. **Old doesn't mean wrong**: a good runbook can be three years old. So the owner of the space goes through the list first.

```bash
#!/bin/bash
# old-pages.sh: find pages that nobody has changed for a long time, and move the ones you choose to the trash
# 1. List them:       ./old-pages.sh SPACEKEY 730 > old.csv      (730 = days)
# 2. Open old.csv, and remove the line of every page that you want to KEEP
# 3. Move the rest:   ./old-pages.sh --trash old.csv
# A page that changed after step 1 is skipped. Test it on one page with child pages first.
# Exit codes: 0 = all OK, 1 = a page was skipped or failed, 2 = nothing was changed
set -euo pipefail
: "${CONF_URL:?Set CONF_URL}" "${CONF_TOKEN_FILE:?Set CONF_TOKEN_FILE}"
case "$CONF_URL" in https://*|http://localhost*|http://127.0.0.1*) ;; *) echo "Use https" >&2; exit 2;; esac
[ $# -eq 2 ] || { echo "Usage: $0 <space> <days>  or  $0 --trash <file>" >&2; exit 2; }
TOKEN=$(cat "$CONF_TOKEN_FILE") || exit 2
api() { curl -sSf --max-time 60 -K <(printf 'header = "Authorization: Bearer %s"\n' "$TOKEN") "$@"; }

if [ "$1" != "--trash" ]; then
  [[ "$1" =~ ^[~A-Za-z0-9._-]+$ && "$2" =~ ^[1-9][0-9]*$ ]] || { echo "Wrong space key or number of days" >&2; exit 2; }
  START=0; OUT="id,version,changed,title"$'\n'
  while :; do
    PAGE=$(api -G "$CONF_URL/rest/api/content/search" --data-urlencode "cql=space = \"$1\" AND type = page AND lastmodified < now(\"-$2d\")" \
      --data-urlencode expand=version --data-urlencode limit=100 --data-urlencode "start=$START" | python3 -c '
import csv, json, sys
w = csv.writer(sys.stdout, lineterminator="\n")
for p in json.load(sys.stdin)["results"]:
    title = " ".join(p["title"].split())
    if title[:1] in "=+-@": title = "\x27" + title      # a spreadsheet must not run it
    w.writerow([p["id"], p["version"]["number"], p["version"]["when"][:10], title])') || { echo "STOP: the list is not complete" >&2; exit 2; }
    [ -n "$PAGE" ] || break
    OUT="$OUT$PAGE"$'\n'; START=$((START + $(wc -l <<< "$PAGE")))
  done
  printf '%s' "$OUT"; echo "Pages: $START" >&2; exit 0
fi

LIST=$(python3 -c '
import csv, sys
rows = list(csv.reader(open(sys.argv[1], newline="", encoding="utf-8-sig")))
if not rows or rows[0][:2] != ["id", "version"]: sys.exit("The first line is wrong")
for r in rows[1:]:
    if not r: continue
    if not (r[0].isdigit() and r[1].isdigit()): sys.exit("Wrong line: %s" % r)
    print(r[0], r[1])' "$2") || { echo "Nothing changed" >&2; exit 2; }
[ -n "$LIST" ] || { echo "The list is empty"; exit 0; }
echo "$(wc -l <<< "$LIST" | tr -d ' ') pages on $CONF_URL go to the trash."
read -r -p "Type TRASH to continue: " OK || OK=""
[ "$OK" = "TRASH" ] || { echo "Cancelled"; exit 2; }
DONE=0; PROBLEMS=0
while read -r ID VERSION; do
  NOW=$(api "$CONF_URL/rest/api/content/$ID?expand=version" | python3 -c 'import json, sys; print(json.load(sys.stdin)["version"]["number"])' 2>/dev/null) || NOW=""
  if [ "$NOW" != "$VERSION" ]; then echo "  SKIP $ID: changed, gone, or not readable"; PROBLEMS=$((PROBLEMS + 1))
  elif api -o /dev/null -X DELETE "$CONF_URL/rest/api/content/$ID"; then echo "  OK $ID"; DONE=$((DONE + 1))
  else echo "  FAIL $ID"; PROBLEMS=$((PROBLEMS + 1)); fi
done <<< "$LIST"
echo "In the trash: $DONE | Skipped or failed: $PROBLEMS"
[ "$PROBLEMS" -eq 0 ] || exit 1
```

The list comes from the search index. If the index is behind, a page may be missing, but the script checks each page again before it goes to the trash. Pages in the trash can be [restored](../procedures/index.md#get-a-deleted-page-back), until a retention rule removes them.

## Backup and Restore

Two more scripts are in [Backup and Restore](../backup-restore/index.md#back-up).

## Verify

```bash
bash -n check-confluence.sh
./check-confluence.sh; echo "exit code: $?"
```

Then use a wrong token once. The script must end with exit code 2, not 0.

## See also

- [CLI Reference](../cli-reference/index.md)
- [Health Checks](../health-checks/index.md)
