---
tags:
  - ceph
  - operations
description: "Three small scripts for Ceph that delete nothing: check the health, save the state for later, and make a daily snapshot."
---
# Ceph — Scripts

<div class="kb-summary">
Three small scripts. None of them deletes anything.

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "What do\nyou need?" {shape: diamond}
a: "Is it healthy?"
b: "Save the state"
c: "Daily snapshot"
q -> a
q -> b
q -> c
```
## Before you begin

- **Access:** a node with the admin key, or `cephadm shell`
- **Healthy first:** run `ceph health detail`. Don't start a change while data is missing or moving
- **Notes:** save what you see before and after

## ceph-health-check.sh

For your monitoring. Alert on the codes **2 and 3**.

```bash
#!/bin/bash
# ceph-health-check.sh - make sure Ceph reports HEALTH_OK, with no muted alerts
# Read-only. Exit codes: 0 = OK, 2 = problem or muted alert, 3 = UNKNOWN. Alert on 2 AND 3.
# This relies on Ceph's own health checks. It doesn't test your backups.

if ! OUT=$(timeout 60 ceph --connect-timeout 20 health detail); then
    echo "UNKNOWN: couldn't get the cluster's health" >&2
    exit 3
fi
printf '%s\n' "$OUT"
FIRST=${OUT%%$'\n'*}

case "$FIRST" in
    HEALTH_OK) exit 0 ;;
    "HEALTH_OK "*|HEALTH_WARN*|HEALTH_ERR*) exit 2 ;;
    *) echo "UNKNOWN: unexpected result" >&2; exit 3 ;;
esac
```

A muted alert also gives code 2. It can hide a real problem.

## ceph-health-snapshot.sh

Saves the state before a change, or for support.

```bash
#!/bin/bash
# ceph-health-snapshot.sh FOLDER - save the state of the cluster in a text file
# Read-only. Exit codes: 0 = OK, 3 = something is missing in the file
umask 077
[[ -d "$1" ]] || { echo "usage: $0 EXISTING_FOLDER" >&2; exit 3; }
OUT=$(mktemp "$1/ceph-state-$(date +%F-%H%M).XXXXXX") || exit 3
BAD=0
for C in "versions" "-s" "health detail" "osd tree" "osd df" "df" "pg stat" "osd perf"; do
    echo "=== ceph $C"
    # $C has no quotes on purpose: "osd tree" must become two words
    timeout 60 ceph --connect-timeout 20 $C || { echo "FAILED"; BAD=3; }
done > "$OUT" 2>&1
echo "Saved: $OUT"
exit $BAD
```

## rbd-snapshot-rotate.sh

Makes a snapshot and lists the old ones. **You delete them yourself**, after you checked that no copy, mirror or backup needs them.

```bash
#!/bin/bash
# rbd-snapshot-rotate.sh POOL IMAGE [DAYS] - create a daily snapshot and list old ones
# Nothing is deleted. Exit codes: 0 = OK, 2 = old snapshots to review, 3 = UNKNOWN.

fail() { echo "UNKNOWN: $1" >&2; exit 3; }

POOL="$1"; IMAGE="$2"; KEEP="${3:-7}"
[[ -n "$POOL" && -n "$IMAGE" && "$KEEP" =~ ^[1-9][0-9]{0,3}$ ]] || fail "usage: $0 POOL IMAGE [DAYS]"
CUTOFF=$(date -d "$KEEP days ago" +%F) || fail "couldn't work out the date"
NAME="daily-$(date +%F)"

rbd snap create "$POOL/$IMAGE@$NAME" || fail "couldn't create $NAME"
LIST=$(rbd snap ls "$POOL/$IMAGE") || fail "couldn't list snapshots"
NAMES=$(awk 'NR > 1 {print $2}' <<< "$LIST")
grep -qxF -- "$NAME" <<< "$NAMES" || fail "$NAME isn't in the list"
echo "Created $POOL/$IMAGE@$NAME"

OLD=0
while IFS= read -r SNAP; do
    [[ "$SNAP" =~ ^daily-([0-9]{4}-[0-9]{2}-[0-9]{2})$ ]] || continue
    if [[ "${BASH_REMATCH[1]}" < "$CUTOFF" ]]; then
        echo "REVIEW: $POOL/$IMAGE@$SNAP"
        OLD=1
    fi
done <<< "$NAMES"

[[ "$OLD" -eq 0 ]] || exit 2
```

A snapshot is in the same cluster, so it's [no backup](../backup-restore/index.md).

## How Full Is It?

You don't need a script:

```bash
ceph df
ceph osd df tree
```

**Don't use these old scripts from this page:** `osd-replace.sh` forced its way past the checks. `capacity-report.sh` showed the wrong columns. `osd-utilization-report.sh` said that all was fine, even without a connection.

## Verify

- Stop the connection on a test system. The health check must give code 3, **not** 0
- Your monitoring then really sends an alert

## See also

- [Ceph — Health Checks](../health-checks/index.md)
- [Ceph — CLI Reference](../cli-reference/index.md)
