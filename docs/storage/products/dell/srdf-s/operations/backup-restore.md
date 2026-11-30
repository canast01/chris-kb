---
tags:
  - dell
  - operations
---
# SRDF/S — Backup & Restore

!!! danger "Don't use SRDF commands from this page"
    **This page still needs a full safety review.** Commands in its text or tables could
    overwrite the newest data. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for
    your version.

*Applies to: Dell EMC Storage*
![SRDF/S — Backup & Restore](../../../../../assets/storage-dell-srdf-s-operations-backup-restore.svg)

```bash
# Query SRDF state for a storage group
symrdf -sg PROD_SG query

# Detailed output including track counts and sync %
symrdf -sg PROD_SG query -detail

# Query by RDF group number
symrdf list -rdfg <rdf_group_number> -detail
```


```text title="Expected output"
Symmetrix ID: 000296900001
Storage Group Name: PROD_SG
RDF Group Number: 3
Local Director: 4e
Remote Director: 5e
RDF Mode: Synchronous
SRDF State: Synchronized
Pair State: Synchronized
% Synced: 100

Symmetrix ID: 000296900001
Storage Group Name: PROD_SG
RDF Group Number: 3
Local Director: 4e
Remote Director: 5e
RDF Mode: Synchronous
SRDF State: Synchronized
Pair State: Synchronized
% Synced: 100
Track Count: 2048576
Modified Tracks: 0
Tracks to Write: 0

RDF Group: 3
Local Symmetrix: 000296900001
Remote Symmetrix: 000296900002
RDF Mode: Synchronous
Link State: Optimal
Bandwidth: 8 Gbps
Latency: 2.3 ms
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symrdf: Command not found` | Ensure the EMC Solutions Enabler package is installed and the `symcli` environment is properly initialized with `source /opt/emc/SYMCLI/bin/setenv.sh`. |
    | `SRDF State: Not Synchronized` | Wait for synchronization to complete using `symrdf -sg PROD_SG wait -sync` or check for link failures with `symrdf list -rdfg <rdf_group_number> -detail`. |
    | `Error: Invalid storage group name PROD_SG` | Verify the storage group exists and is SRDF-enabled by running `symsg list` to confirm the correct name. |

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** safe to run during business hours unless a step is marked ⚠ (causes interruption)
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Srdf S — Procedures](../procedures/)
- [Srdf S — Health Checks](../health-checks/)
- [Srdf S — Common Issues](../../troubleshooting/common-issues/)
