---
tags:
  - dell
  - operations
description: "SRDF/S CLI reference: symrdf establish, symrdf query -synchronous, symrdf suspend, symrdf resume, symrdf failover -establish, and link status commands."
---
# SRDF/S — CLI Reference

<div class="kb-summary">
SRDF/S CLI reference: `symrdf establish`, `symrdf query -synchronous`, `symrdf suspend`, `symrdf resume`, `symrdf failover -establish`, and link status commands.

*Applies to: SRDF/S*
</div>

!!! danger "Don't use SRDF commands from this page"
    **This page still needs a full safety review.** Commands in its text or tables could
    overwrite the newest data. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for
    your version.

![SRDF/S — CLI Reference](../../../../../assets/storage-dell-srdf-s-operations-cli-reference.svg)

> Part of the [SRDF/S Operations](index.md) reference.

All SRDF/S management is performed via SYMCLI (Solutions Enabler). Commands require appropriate RBAC permissions and must be run from a Solutions Enabler host with connectivity to the array. Always specify `-g <group>` to scope operations to the correct SRDF group and `-sid <sid>` to target the correct array.

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** safe to run during business hours unless a step is marked ⚠ (causes interruption)
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## SRDF/S Operation Decision Map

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

---

## Failover & Failback

Failover makes R2 the new production side. Always run in a maintenance window except during a real DR event.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

---

## Swap & Metro Operations

For SRDF/Metro or swap operations on bidirectional configurations.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

---

## Common Health Check Sequence

```bash
# Full SRDF/S pre-change health check
symcfg -sid <sid> list -rdfg
symrdf -sid <sid> -g <group> query
symrdf -sid <sid> list -v
symdg show <group_name>
```


```text title="Expected output"
Symmetrix ID: 000123456789012
                                SRDF/S Group Information
Group Name         Group #  Type  Priority  Domino  Witness  State
PROD_RDF_GRP_01    1        RDF   1         No      Yes      Ready
PROD_RDF_GRP_02    2        RDF   2         No      Yes      Ready

Symmetrix ID: 000123456789012
                           SRDF/S Pair Information
PairName           Dev#  Type  TDEV  SDEV  State  Link  %Cpy  Domino
PROD_RDF_GRP_01    0001  RDF   Yes   Yes   Syncd  OK    100   No
PROD_RDF_GRP_01    0002  RDF   Yes   Yes   Syncd  OK    100   No

Symmetrix ID: 000123456789012
                    SRDF/S Link Information
Link ID  Local IP      Remote IP     State  Latency(ms)  Bandwidth(Mbps)
1        192.168.1.10  192.168.2.10  Ready  2.3          1000
2        192.168.1.11  192.168.2.11  Ready  2.1          1000

Symmetrix ID: 000123456789012
                    Device Group: PROD_RDF_GRP_01
Group Type: RDF/S
Symmetrix ID: 000123456789012
Number of Devices: 2
Device Name    Capacity(GB)  Type    Status
PROD_VOL_001   500           TDEV    Ready
PROD_VOL_002   250           TDEV    Ready
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `SYMCFG-00001: Cannot find Symmetrix with ID <sid>` | Verify the correct Symmetrix ID with `symcfg list` and ensure the array is accessible. |
    | `SYMRDF-00456: RDF group <group> does not exist` | Confirm the RDF group name exists using `symrdf -sid <sid> list` before querying. |
    | `SYMDG-00789: Device group <group_name> not found` | Check the exact device group name spelling with `symdg list` and retry. |
---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Srdf S — Procedures](../procedures/)
- [Srdf S — Scripts](../scripts/)
- [Srdf S — Health Checks](../health-checks/)
