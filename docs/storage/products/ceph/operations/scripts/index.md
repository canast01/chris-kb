---
tags:
  - ceph
  - operations
description: "Operational scripts for Ceph: daily health check, OSD replacement workflow, capacity report, cluster health snapshot, OSD utilization report, and RBD..."
---
# Ceph — Scripts

<div class="kb-summary">
Operational scripts for Ceph: daily health check, OSD replacement workflow, capacity report, cluster health snapshot, OSD utilization report, and RBD snapshot rotation.

*Applies to: Ceph Reef / Squid*
</div>

```d2
direction: right

q: "What do you need?" {shape: diamond}
a: "ceph-health-check.sh\n0 OK, 2 problem, 3 unknown" {shape: rectangle}
b: "capacity-report.sh" {shape: rectangle}
c: "ceph osd df" {shape: rectangle}
e: "ceph-health-snapshot.sh\nsaves a text file" {shape: rectangle}
f: "rbd-snapshot-rotate.sh\ndeletes nothing" {shape: rectangle}
g: "See Procedures" {shape: rectangle}

q -> a: "daily health"
q -> b: "pool usage"
q -> c: "space on each OSD"
q -> e: "full cluster state"
q -> f: "RBD snapshot"
q -> g: "replace an OSD"
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## ceph-health-check.sh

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

```text title="Example output (test data)"
HEALTH_OK (muted: OSD_DOWN)
(MUTED) [WRN] OSD_DOWN: 1 osds down
```

The example exits with code 2, because a muted alert can hide a real problem.

## osd-replace.sh

Don't use our old script. It forced the removal and skipped Ceph's safety check. It could also move on if its recovery check failed. Follow [Replace a Failed OSD](../procedures/#replace-a-failed-osd) instead.

## capacity-report.sh

```bash
#!/bin/bash
set -euo pipefail

echo "=== Ceph Capacity Report $(date +%F) ==="
echo ""
echo "[Cluster Summary]"
ceph df

echo ""
echo "[Pool Detail]"
ceph df detail | awk 'NR>2 {printf "  %-30s %8s / %-8s (%s)\n", $1, $2, $4, $6}'

echo ""
echo "[OSD Utilization]"
ceph osd df | awk 'NR>1 && NF>0 {printf "  OSD %-3s  %5s/%5s  (%s%%)\n", $1, $7, $8, $9}' | head -20
```

## ceph-health-snapshot.sh

```bash
#!/bin/bash
set -euo pipefail

OUTFILE="/tmp/ceph-snapshot-$(date +%F-%H%M).txt"

{
    echo "=== Ceph Health Snapshot $(date +%F-%H%M) ==="
    echo ""

    echo "--- ceph -s ---"
    ceph -s

    echo ""
    echo "--- ceph health detail ---"
    ceph health detail

    echo ""
    echo "--- ceph osd tree ---"
    ceph osd tree

    echo ""
    echo "--- ceph df ---"
    ceph df

    echo ""
    echo "--- ceph pg stat ---"
    ceph pg stat

    echo ""
    echo "--- ceph osd perf ---"
    ceph osd perf

} > "$OUTFILE" 2>&1

echo "Snapshot written to: $OUTFILE"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: error connecting to the cluster` | Verify Ceph config and keyring: confirm `/etc/ceph/ceph.conf` lists reachable `mon_host` addresses and the client keyring is readable by the user running the script. |

## osd-utilization-report.sh

The old script could say every OSD was fine even if it couldn't reach the cluster. Use `ceph osd df` to see how full each OSD is. `ceph-health-check.sh` reports Ceph's own warnings when OSDs get too full. See [OSD_NEARFULL and OSD_FULL](https://docs.ceph.com/en/latest/rados/operations/health-checks/).

## rbd-snapshot-rotate.sh

This script creates a snapshot, checks that it exists, and lists old ones. **It doesn't delete anything.** The old one deleted any snapshot with an old date in its name, including ones made by other tools.

Snapshots are on the same cluster, so **they aren't backups**. Pause I/O first if your application needs it.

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

```text title="Example output (test data)"
Created rbd/vm1@daily-2026-11-29
REVIEW: rbd/vm1@daily-2026-11-01
```

Before you delete a snapshot, check that nothing needs it, including clones, mirroring and incremental backups. Make sure you have a newer backup that **has been tested**.

## See also

- [Ceph — CLI Reference](../cli-reference/)
- [Ceph — Procedures](../procedures/)

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record
