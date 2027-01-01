---
tags:
  - reference
  - storage
  - pure
description: "Purity commands for space, volumes, hosts, protection groups, pods and hardware on FlashArray."
---
# Pure FlashArray CLI Cheat Sheet

<div class="kb-summary">
Commands for Purity on FlashArray. The company is now called Everpure; the commands still start with `pure`.

*Applies to: Everpure (Pure Storage) FlashArray, Purity//FA 6.x*
</div>

## Look

| Command | What it shows |
|---|---|
| `purearray list` | Name and version |
| `purearray list --space` | Space |
| `purearray list --controller` | Controllers and their state |
| `purearray list --connect` | Connected arrays |
| `purealert list` | Alerts |
| `purehw list` | Hardware |
| `puredrive list` | Drives |
| `pureport list` | Ports and their addresses |
| `purevol list --space` | Volumes and their space |
| `purevol list --snap` | Snapshots |
| `purepod list` | Pods |
| `pureaudit list` | Who changed what |

## Change something

| Command | What it does |
|---|---|
| `purevol create --size 1T vol01` | Makes a volume |
| `purehost create --iqnlist <iqn> host01` | Makes a host for iSCSI |
| `purehost create --wwnlist <wwn> host01` | Makes a host for Fibre Channel |
| `purehost create --nqnlist <nqn> host01` | Makes a host for NVMe |
| `purehost connect --vol vol01 host01` | Gives the volume to the host |
| `purevol add --pgroup pg01 vol01` | Adds the volume to a protection group |
| `purepgroup snap --replicate-now pg01` | Takes a snapshot and sends it to the other array |

Type `purevol create --help` (or any other command with `--help`) to see the options on your version.

!!! danger "Pods and disaster recovery"
    `purepod promote` makes a copy writable, and `purepod demote` stops writes. Use them only with the [failover steps](../../storage/products/pure/flasharray/operations/procedures.md).

## See also

- [Procedures](../../storage/products/pure/flasharray/operations/procedures.md)
- [Command reference](../../storage/products/pure/flasharray/operations/cli-reference.md)
- [Health checks](../../storage/products/pure/flasharray/operations/health-checks.md)
