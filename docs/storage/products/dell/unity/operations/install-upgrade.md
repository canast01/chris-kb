---
tags:
  - dell
  - operations
description: "Unity OE versions from Dell's OE Matrix, documented uemcli upgrade steps, OE 5.5 prerequisites (TLS 1.2, XML licence) and end-of-life tracking."
---
# Unity — Install & Upgrade

<div class="kb-summary">
Unity OE versions from Dell's Unity OE Matrix, the documented Unisphere CLI upgrade commands, the prerequisites Dell lists for OE 5.5, and how to track end of life.

*Applies to: Unity XT*
</div>

## Before you begin

Versions and prerequisites come from Dell's **Unity OE Matrix** (KB 000020641, last modified 28 Oct 2026). Commands come
from Dell's **Unity Unisphere CLI User Guide** (version 5.5.5, Rev. A19, September 2026). Nothing here was run on a
real array.

- **Access:** an administrator account. Upgrades are approved changes
- **Connection:** replace `<switches>` with your approved connection options, **including `-d <array>`**. See
  [CLI Reference](cli-reference.md#connect-safely)
- **Dell's caution:** before any Unity upgrade, generate the procedure for your exact upgrade in **SolVe Online**. It
  lists the KB articles that apply to your upgrade
- **Logging:** save each command and its output in the change record

## Unity OE Versions

From Dell's [Unity OE Matrix (KB 000020641)](https://www.dell.com/support/kbdoc/en-us/000020641), last modified
28 Oct 2026:

| Unity OE | Release date | Recommended code (target) | Notes (Dell) |
|---|---|---|---|
| 5.5.5.0.5.073 | 1 Oct 2026 | **Dec 2026 → present** | 5.5 SP5 (latest) |
| 5.5.4.0.5.037 | 28 May 2026 | 24 Aug 2026 → Dec 2026 | 5.5 SP4; see Note 4 |
| 5.5.3.0.5.057 | 12 Feb 2026 | | 5.5 SP3; see Note 4 |
| 5.5.2.0.5.014 | 29 Oct 2025 | 26 Jan 2026 → 24 Aug 2026 | 5.5 SP2 |
| 5.5.0.0.5.259 | 26 Mar 2025 | | Minor release; see Note 3 |
| 5.4.1.0.5.006 | 12 Dec 2024 | 9 Jun 2025 → 26 Jan 2026 | 5.4 SP1 |

- **Note 3:** before upgrading to OE 5.5, disable TLS 1.0 and 1.1 and enable TLS 1.2
- **Note 4:** before upgrading to OE 5.5.3 or later, convert the Unity licence from `.LIC` to `.XML` format
- Dell's matrix also notes that Unity XT (x80/F) models need at least OE 5.0

The matrix still named 5.5.4 in October. Dell's [list of recommended versions](https://www.dell.com/support/kbdoc/en-us/000205512) changed to 5.5.5 on
15 December 2026. Check that list before you plan; it changes.

## Upgrade Steps

Plan the upgrade with SolVe Online and Dell's release notes for the target version. These are the documented CLI
commands for each stage:

1. **Check the system.** Dell's guide says a system health check must pass before a software upgrade, and the upgrade
   fails if any component is degraded:

    ```bash
    uemcli <switches> /sys/general healthcheck
    uemcli <switches> /sys/general show -detail
    uemcli <switches> /env/sp show                 # spa and spb: Mode = Normal, OK (5)
    uemcli <switches> /prot/rep/session show       # record every session's state
    uemcli <switches> /sys/security show           # TLS mode before an OE 5.5 upgrade (Note 3)
    ```

2. **Check the prerequisites** for your target: TLS 1.2 (Note 3), the XML licence (Note 4), and replication partners'
   OE versions (raising the TLS mode breaks replication with OE versions earlier than 4.3).
3. **Get the package** from Dell Support for your model and check it as the download page says.
4. **Upload it** as an upgrade candidate:

    ```bash
    uemcli <switches> -upload -f <package_file> upgrade
    uemcli <switches> /sys/soft/ver show            # installed and candidate versions
    ```

5. **Start the upgrade** in the approved window:

    ```bash
    uemcli <switches> /sys/upgrade create -type software
    uemcli <switches> /sys/upgrade show             # progress and status
    ```

    Dell's guide also lists `-candId` (choose a candidate) and `-pauseBeforeReboot`. Unisphere has the same upgrade
    wizard.

6. **Don't interrupt it.** If something unexpected happens, don't restart anything; contact Dell Support.
7. **Check afterwards:** `/sys/soft/ver show` shows the new version, both SPs are `Mode = Normal` and OK (5), pools and
   replication sessions are healthy, and hosts can reach their storage through both SPs.

## Hardware Refresh and End of Life

Ask your Dell account team or Dell Support for the end-of-life dates of your models and OE version, and for the
supported ways to move data to newer storage. Plan a refresh well before support ends.

## EOL Tracking

- Dell's Unity OE Matrix (KB 000020641) for current and recommended versions
- Dell Support product notifications and technical advisories for your Unity models
- Your support contract's end date for each system

Keep a register with each system's model, serial number, OE version, support end date and planned refresh date, and
review it regularly.

## Verify

- `/sys/soft/ver show` shows the expected version
- The Post-Change Validation checks in [Procedures](procedures.md#post-change-validation) pass
- The change record holds the output of each step

---

## See also

- [Unity — Procedures](../procedures/)
- [Unity — Health Checks](../health-checks/)
- [Unity — Deploy](../../deploy/)
