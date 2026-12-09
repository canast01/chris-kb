---
tags:
  - dell
  - operations
description: "Scripted Dell VPLEX health checks with documented VPlexcli features: source -f for a command file and capture begin/end to save the output, from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — Scripts

<div class="kb-summary">
Repeatable Dell VPLEX checks using what Dell's GeoSynchrony 6.2 SP2 CLI guide documents: a file of read-only commands run with source -f, and capture begin and capture end to save each run's output to files on the management server. The guide doesn't document running VPlexcli non-interactively from a remote shell.

*Applies to: VPLEX*
</div>

![Dell VPLEX — Scripts](../../../../../assets/storage-dell-vplex-operations-scripts.svg)

## Before you begin

Commands come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). Nothing
here was run on a real system.

!!! warning "No documented remote one-shot mode"
    The guide documents logging in over SSH and typing `vplexcli`; it doesn't document passing commands to VPlexcli
    from a remote shell. Don't build automation that depends on undocumented behaviour, and never turn off SSH
    host-key checking or put passwords in scripts. For monitoring, prefer call-home, SNMP and Unisphere.

## Daily Check File

Create a text file of **read-only** commands on the management server, for example `daily-check.txt`:

```text
health-check
cluster status
validate-system-configuration
rebuild status
connectivity validate-be
ds summary
consistency-group summary
ll /cluster-witness
```

Remove the last three lines on a VPLEX Local. Keep this file to commands that only show information; a mistyped
command that changes something would run without anyone watching.

## Run It and Save the Output

```text
VPlexcli:/> capture begin -s daily-check
VPlexcli:/> source -f daily-check.txt
VPlexcli:/> capture end
```

According to the guide:

- `source` runs every CLI command in the file; an `exit` line stops it and closes the shell
- `capture begin` saves the session to four files: `<session>-session.txt`, `-stdin.txt`, `-stdout.txt` and
  `-stderr.txt` (under `/var/log/VPlex/cli/capture/` by default)
- `capture replay` replays a captured session's commands; don't replay sessions that contained changes

## Pre-Change Validation

Use the same approach with this file before a change, and keep the output with the change record:

```text
health-check --full
cluster status
validate-system-configuration
rebuild status
export storage-view checkconfig
version -a
```

Compare it with the output after the change.

## Reading the Results

| Look for | Meaning |
|---|---|
| A health state other than **ok** in `cluster status` | Read the health indications; see [Diagnostics](../troubleshooting/diagnostics.md) |
| Active rebuilds in `rebuild status` | Expected after a link outage or device change; otherwise investigate |
| Suspended groups in `consistency-group summary` | See [Common Issues](../troubleshooting/common-issues.md) |
| Errors in `validate-system-configuration` | Fix them before any change |

## Verify

- The capture files exist and contain every command's output
- The output matches what you see in Unisphere for VPLEX

---

## See also

- [Vplex — Procedures](../procedures/)
- [Vplex — CLI Reference](../cli-reference/)
- [Vplex — Health Checks](../health-checks/)
