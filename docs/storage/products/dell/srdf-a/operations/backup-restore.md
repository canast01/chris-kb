---
tags:
  - dell
  - operations
---
# SRDF/A — Backup & Restore

!!! danger "Don't use SRDF commands from this page"
    **This page still needs a full safety review.** Commands in its text or tables could
    overwrite the newest data. Follow the [SRDF safety steps](procedures.md#before-any-srdf-change) and Dell's guide for
    your version.

*Applies to: Dell EMC Storage*
![SRDF/A — Backup & Restore](../../../../../assets/storage-dell-srdf-a-operations-backup-restore.svg)

```bash
# Set the Symmetrix/VMAX SID (array serial number)
export SYMCLI_SID=000123456789

# Or use -sid flag on each command
symrdf -sid 000123456789 query -g <rdf_group>
```


```text title="Expected output"
Symmetrix ID: 000123456789
Symmetrix Model: VMAX 450F
Local Director: 4e
Remote Director: 5e
RDF Group: 001
RDF Mode: Synchronous
Link Status: Ready
Pair State: Synchronized
SRDF/A Status: Active
Last Sync Time: 2024-01-15 14:32:18
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `SYMCLI_SID not set or invalid` | Export the correct Symmetrix SID with `export SYMCLI_SID=000123456789` before running symrdf commands. |
    | `RDF group <rdf_group> not found` | Verify the RDF group number exists on the array by running `symrdf -sid 000123456789 list` to display all configured groups. |
    | `Cannot connect to Symmetrix 000123456789` | Ensure the Solutions Enabler daemon is running with `sudo /opt/emc/SYMCLI/bin/stordaemon start` and the array is reachable. |

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

```d2
direction: down

s1: "Stop and check both arrays" {shape: rectangle}
s2: "Find the copy with the right data" {shape: rectangle}
s3: "Block writes to the other copy" {shape: rectangle}
s4: "Check the copy direction" {shape: rectangle}
s5: "Get approval and expert help" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```
```bash
# Detailed query — shows RPO, link state, device state
symrdf query -g PROD_RDF_GROUP -detail

# Check RDF group information
symrdf list -rdfg <rdfg_number> -detail

# Verify RDF director status on the array
symcfg list -rdfg all

# Check RPO for async groups
symrdf -g PROD_RDF_GROUP verify -consistent

# Alert if RPO exceeds threshold
symrdf -g PROD_RDF_GROUP query | grep -E "RPO|Mode"
```


```text title="Expected output"
Symmetrix ID: 000123456789012
RDF Group Number: 1
RDF Mode: Asynchronous
Link State: Ready
Device State: Synchronized
RPO (minutes): 2.5
Pair State: Synchronized
SRDF/A Consistency Group: PROD_RDF_GROUP
Remote Symmetrix ID: 000987654321098

Symmetrix ID: 000123456789012
RDF Group: 1
RDF Mode: Asynchronous
Local Director: 4e
Remote Director: 4e
Link State: Ready
Capacity (GB): 2048.5

RDF Group: 1, Link State: Ready, Device State: Synchronized
RDF Group: 2, Link State: Ready, Device State: Synchronized

Consistency Check Completed Successfully
Devices Verified: 45
Inconsistent Devices: 0
Last Verification: 2024-01-15 14:32:18

RPO: 2.5 minutes
Mode: Asynchronous
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symrdf: Command not found` | Ensure the EMC Solutions Enabler package is installed and the PATH includes the Symmetrix CLI bin directory. |
    | `PROD_RDF_GROUP: Invalid RDF group name` | Verify the RDF group name exists by running `symrdf list` and use the correct group identifier. |
    | `Error: Array not responding` | Check network connectivity to the Symmetrix array and confirm the SYMCLI_CONNECT environment variable is set correctly. |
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

- [Srdf A — Procedures](../procedures/)
- [Srdf A — Health Checks](../health-checks/)
- [Srdf A — Common Issues](../../troubleshooting/common-issues/)
