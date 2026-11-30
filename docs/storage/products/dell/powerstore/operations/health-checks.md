---
tags:
  - dell
  - operations
description: "Read-only PowerStore checks that report failures, with steps to find hidden problems."
---
# PowerStore — Health Checks

<div class="kb-summary">
Read-only PowerStore checks that report failures, with steps to find hidden problems.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "Check the array name and version" {shape: rectangle}
s2: "Run the read-only commands" {shape: rectangle}
s3: "Stop if any check failed" {shape: rectangle}
s4: "Compare results with your approved lists" {shape: rectangle}
s5: "Check host paths and replication" {shape: rectangle}
s6: "Record and assign each problem" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
s5 -> s6
```

## Before you begin

Command details come from Dell's **PowerStore CLI Reference Guide 5.x (Rev. A14)** and **CLI
User Guide 5.x (Rev. A11)**, available from the [Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). The rest is general
safety advice. Check the guides for your version. Nothing here was run on a real array.

!!! danger "No output doesn't mean healthy"
    A command can fail or leave results out. Old checks also searched for `CRITICAL`, but
    the 5.x CLI guide lists `Critical`, so **urgent alerts could be missed**. Compare the
    results with your approved lists. Don't clear alerts to make a check pass.

Save your approved login and the array's **trusted certificate** first, using the CLI User
Guide. `-ssl reject` stops the check if the certificate isn't trusted. Don't put passwords
in scripts. Use a read-only account if your version supports one.

## Run This Routine

1. Check the array's full name, model and software version.
2. Run the command below. **If it says `CHECK FAILED` or `CHECK INCOMPLETE`, find out why
   before you trust any results.**
3. Read **every alert**. Its severity can be `Critical`, `Major`, `Minor`, `Info` or
   `None`. Check whether it's still active, and what it affects.
4. Compare the appliances, nodes and drives with your approved list. **Investigate anything
   missing.**
5. Check every replication and Metro session on **all arrays involved**. Check the
   direction and any witness. For asynchronous block replication, check the age of each
   copy. **Don't judge Metro by its last sync time**, because it only updates during
   asynchronous copy phases. Check its state and data transfer state. NAS replication
   doesn't support the last sync time field, so use the guide for your version. `Paused`, `System_Paused` or `Fractured` needs
   action, even if it was planned.
6. On **every host**, check that it has the paths it should to both nodes, and that they
   all work.
7. Check space and performance in PowerStore Manager. Set warning levels from Dell's advice
   and how fast your space is being used.
8. Check for recent backups and a successful test restore. Also check how long the [Recycle
   Bin](backup-restore.md#recycle-bin) keeps items.
9. Record each problem, its owner and when it's due. Follow your incident plan for anything
   urgent.

## Collect Status

```bash
# Read-only. Save your approved login and the array's trusted certificate first.
array="powerstore.example.com"   # change this to the array's full name
failed=0
for object in cluster appliance hardware alert replication_session software_installed; do
  if ! result=$(pstcli -d "$array" -ssl reject "$object" show -all -output json); then
    echo "CHECK FAILED: $object (the command failed)"; failed=1
  elif [ -z "$result" ]; then
    echo "CHECK FAILED: $object (no output)"; failed=1
  else
    printf '\n== %s ==\n%s\n' "$object" "$result"
  fi
done
if [ "$failed" -eq 0 ]; then
  echo "All commands returned output. Review every result. This doesn't mean it's healthy."
else
  echo "CHECK INCOMPLETE: don't treat this array as healthy."
fi
```

```text title="Expected output"
Example only. Your results will be longer:

== cluster ==
<cluster details from your array>
...
All commands returned output. Review every result. This doesn't mean it's healthy.
```

| Result | What to do |
|---|---|
| `All commands returned output` | **Read every result.** This isn't a health score |
| `CHECK FAILED` | Find out what went wrong. **You don't know that part's health** |
| `CHECK INCOMPLETE` | Don't treat the array as healthy |

`-all` returns **up to 2,000 items** for each command, so a longer list will be cut short.
If any list could be longer, use `-offset` and `-limit` to check the rest. The output can
include private system details, so store it securely.

The script logic was tested with fake responses: normal, failed and empty. It was also
tested without `pstcli`. **It hasn't been run on a real array.**

## Before a Change

Use the [upgrade checks](install-upgrade.md#prepare-for-the-upgrade) for upgrades. For any
change, stop and investigate if there's a new alert, a missing host path, unhealthy
hardware or replication, or a check that failed. Make sure you can restore from a separate
backup.

## If There's an Urgent Alert

1. Check which apps and hosts are affected. Save the exact alert, time and results.
2. Tell the incident lead and contact Dell Support. Follow the support steps for your
   version.
3. **Don't restart nodes, remove drives, promote Metro or fail over storage to see if it
   helps.**
4. Check the apps, hosts, replication and backups before you close the incident.

## Verify

- Every command worked, and **no list was cut short**
- Every expected item was checked on the **right array**
- Every problem has an owner and a due date
- Host paths, replication, Metro and backups were checked separately

---

## See also

- [Powerstore — Procedures](../procedures/)
- [Powerstore — CLI Reference](../cli-reference/)
- [Powerstore — Common Issues](../../troubleshooting/common-issues/)
