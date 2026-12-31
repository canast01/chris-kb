---
tags:
  - dell
  - operations
description: "Daily Dell AIOps (formerly CloudIQ) checks, checks before and after a change, and a script that finds missing systems."
---
# Dell AIOps — Health Checks

<div class="kb-summary">
What to check every day, before a change and after it, and how to find systems that have gone missing.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

!!! danger "Missing or old data isn't a pass"
    Compare the systems with **your own list**. Systems with expired contracts are removed from the normal views. A gray score means a connection problem. If anything is missing, out of date, gray or unclear, **check the storage system itself**.

```d2
direction: down
list: "Compare Dell AIOps with your own list"
all: "Is every system listed, connected\nand recently updated?" {shape: diamond}
fault: "Any faults, warnings\nor storage running out?" {shape: diamond}
direct: "Check the storage system itself"
fix: "Tell the storage team"
record: "Record what you checked and when.\nThis doesn't approve a change"
list -> all
all -> direct: "No or not sure"
all -> fault: "Yes"
direct -> fault: "After checking it"
direct -> fix: "Still not sure"
fault -> fix: "Yes"
fault -> record: "No"
```

## Before you begin

- **Access:** the Admin or Standard role in Dell AIOps, and a way to sign in to the storage systems themselves
- **List:** your own up-to-date list of every system you expect to see
- **Changes nothing:** these checks only read

## Run This Routine

Do this every day:

1. **Connection:** on the Home page, open the **Connectivity to Dell AIOps** tile. Look for **Lost Connection** and **Install Base Issues**
2. **Missing systems:** in **Monitor > Infrastructure**, compare the systems with your own list
3. **Fresh data:** in the Inventory view, check each system's **Last Contact Time**. See [how often data updates](../architecture/how-it-works.md#how-often-data-updates)
4. **Alerts and health issues:** read **every** open one, not just the critical ones
5. **Storage running out:** check the **Capacity Approaching Full** tile. A missing forecast doesn't mean there's plenty of space
6. **Performance:** in **Monitor > Infrastructure**, choose **Performance** and look for marked anomalies
7. **Contracts and Collectors:** check both tiles on the Home page

## Before a change

- [ ] **Every** open alert and health issue has been read, and the storage system itself has been checked. Dell AIOps can't approve a change
- [ ] The Last Contact Time is recent
- [ ] You've written down the health score, open issues and storage use
- [ ] The right people get the alerts
- [ ] If a script checks the system during the work, its API key hasn't expired

## After a change

- [ ] The storage system itself has been checked. **The same score as before isn't a pass**
- [ ] The Last Contact Time is **after** the change
- [ ] **Every** alert and health issue has been read
- [ ] Storage use looks as expected
- [ ] Anything you paused is on again, and a test alert arrived

## When an alert arrives

1. Find the system, and **check it directly first**
2. Look up when the problem started, and what changed at that time
3. If the system is healthy but Dell AIOps isn't getting data, follow [Diagnostics](../troubleshooting/diagnostics.md)
4. If the system has a fault, follow **that system's** support page. See [Vendor Support](../vendor-support/index.md)

| What you see | Likely cause | What to do |
|---|---|---|
| The score dropped suddenly | A new health issue | Open **Monitor > Health Issues** and read the recommended fix |
| A failed or failing drive | Hardware | Confirm it on the system, then open a Dell case |
| Replication problem | The link between the sites, or the partner system | Check both systems and the network between them |
| Storage is nearly full | Growth, or a sudden surge | Check what is growing. See [Capacity](../insights/index.md#capacity) |
| Nobody got the alert | That person's settings, or the webhook | See [Troubleshooting](../troubleshooting/index.md) |

## Find missing systems

Save your own list of systems as `expected.txt`, and the names you can see in Dell AIOps today as `found.txt`. Put one name on each line, spelled the same way in both files, including capital letters. Run this in Bash from the folder with both files. It doesn't connect to anything, and **it only looks for missing names. It doesn't check health.**

```bash
#!/bin/bash
# Compare your own list of systems with the names shown in Dell AIOps.
# Both files need one name per line. This doesn't connect to anything.
# It only looks for missing names. It doesn't check health.
expected="expected.txt"   # your own up-to-date list
found="found.txt"         # the names you can see in Dell AIOps today

unknown() { echo "UNKNOWN: $1. This isn't a pass."; exit 3; }
clean() { tr -d '\r' < "$1" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//' | grep -v '^$' | sort -u; }

for file in "$expected" "$found"; do
  [[ -f "$file" && -r "$file" ]] || unknown "can't read $file"
done
want=$(clean "$expected")
have=$(clean "$found")
[[ -n "$want" ]] || unknown "$expected has no names"
[[ -n "$have" ]] || unknown "$found has no names"

missing=0
while IFS= read -r name; do
  if ! grep -Fxq -- "$name" <<< "$have"; then
    echo "MISSING: $name"
    missing=1
  fi
done <<< "$want"

if [[ "$missing" -eq 1 ]]; then
  echo "Check every missing system directly."
  exit 2
fi
echo "Every name on your list was found. This doesn't mean the systems are healthy."
```

```text title="Expected output"
MISSING: b
Check every missing system directly.
```

This output came from an offline test with made-up names. If you see `UNKNOWN` or any other error, **it isn't a pass**. Make both lists again and rerun it. If you still can't get a clear result, check every system by hand.

## Verify

- Every system on your list was found, with a recent Last Contact Time
- Every problem you found has an owner and a ticket
- You recorded what you checked, and when

!!! note "Where these facts come from"
    Dell's white paper H15691.13 (September 2026) for the pages, tiles and scores. The checklists are general safety guidance.

## See also

- [Procedures](procedures.md)
- [Operations](index.md)
- [Scripts](../scripts/index.md)
