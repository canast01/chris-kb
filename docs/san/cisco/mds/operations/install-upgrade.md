---
tags:
  - san
  - operations
description: "Upgrade Cisco MDS switches to NX-OS 9.4(5a): supported paths, SAN Analytics, supervisor switchover, BIOS and EPLD updates, and checks."
---
# Cisco MDS — Install and Upgrade

<div class="kb-summary">
How to upgrade NX-OS without cutting off your hosts.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: down
a: "Find your path"
b: "Save settings\nand support file"
c: "SAN Analytics off"
d: "show install all impact"
q: "Nondisruptive?" {shape: diamond}
i: "install all"
s: "Stop, and plan an outage"
v: "Check every host"
n: "Next switch"
a -> b -> c -> d -> q
q -> i: "Yes"
q -> s: "No"
i -> v -> n
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.


!!! danger "Follow Cisco's own steps"
    Use Cisco's [step-by-step document](https://www.cisco.com/c/en/us/support/docs/storage-networking/mds-9000-nx-os-san-os-software/118952-technote-mds9k-00.html) and [upgrade guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/upgrade/cisco-mds-9000-software-upgrade-downgrade-guide-9x/upgrading-mds-nxos-release-9x.html) during the work. This page helps you to plan.
## Before you begin

- **Access:** `network-admin`, and the **console** cable or a console server
- **Changes:** **some updates stop traffic** on the switch. Check that every host works through the other fabric first
- **Names:** replace anything in `<angle_brackets>`, and the example VSANs, ports and names, with your own
- **One fabric at a time:** finish fabric A, wait, and only then do fabric B
- **Freeze changes:** nobody changes zones or ports during the upgrade

## 1. Find Your Path

The target is **9.4(5a)**. It has the [security fixes](../release-notes.md) from October 2026.

| You have | Path without stopping traffic |
|---|---|
| 9.4(5), 9.4(4), 9.4(3), 9.4(3a), 9.4(3b), 9.4(2a), 9.4(1a) | Straight to 9.4(5a) |
| 9.4(2) | 9.4(2a), then 9.4(5a) |
| 9.4(1), 9.3(x), 9.2(x), 8.5(1), 8.4(2c) to 8.4(2f) | 9.4(1a), then 9.4(5a) |
| Older 8.x | 8.4(2c) to 8.4(2f), then 9.4(1a), then 9.4(5a) |
| 6.2(29), 6.2(31), 6.2(33) | 8.4(2c) or 8.4(2d), then 9.4(1a), then 9.4(5a) |

Check it again in [Cisco's list](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/upgrade/cisco-mds-9000-software-upgrade-downgrade-guide-9x/supported-nondisruptive-upgrade-paths.html). FICON has its own paths. Also check that your array vendor supports the version.

## 2. Know What Stops Traffic

| Switch | What stops traffic |
|---|---|
| **32G fabric switch** | A new BIOS only starts after a disruptive restart. You choose when |
| **64G fabric switch** | One EPLD update, if it shipped before 9.4(5). It restarts the switch |
| **Director** | Normally nothing, if both supervisors are healthy |

For a 64G switch, look at the **IO FPGA** version. These versions or newer are fine: **0.18** on the 9124V and 9148V, and **0.16** on the 9396V.

## 3. Prepare the Switch

1. Save the settings, and [copy them to another system](backup-restore.md)
2. Save a support file. From 8.4(2b), use `tac-pac`. On older versions, use `show tech-support details`
3. Run the [state script](scripts.md#before-and-after-a-change), so that you can compare later
4. Copy both images to the switch, and check them:

    ```text
    dir bootflash:
    copy scp://<user>@<server>/<path>/<system-image> bootflash:
    copy scp://<user>@<server>/<path>/<kickstart-image> bootflash:
    show version image bootflash:<system-image>
    show version image bootflash:<kickstart-image>
    ```

    You want `MD5 Verification Passed`. Also compare the checksum with the one on Cisco's download page.

5. **Is SAN Analytics on?** Look in `show feature`. On the 9132T, 9148T, 9396T, and on directors with 32G modules, save its settings and turn it **off**. Otherwise, the upgrade can damage forwarding tables (CSCwo03706)
6. **Directors:** run `system switchover`, and wait for `ha-standby`

## 4. Check the Impact

This only checks. It changes nothing:

```text
show incompatibility system bootflash:<system-image>
show install all impact kickstart bootflash:<kickstart-image> system bootflash:<system-image>
```

Read the line of **every** module. **If one says `disruptive` and you didn't plan that, stop.**

## 5. Upgrade

**This starts the upgrade.** Do it on the console, in the change window:

```text
install all kickstart bootflash:<kickstart-image> system bootflash:<system-image>
```

Read the table again before you answer `y`. SSH sessions end when the switch restarts its software. After you reconnect:

```text
show install all status
show version
```

**Don't restart the switch or pull out a module** while this runs. If it stops with an error, save the output and [call Cisco](../troubleshooting/escalation.md).

## 6. BIOS and EPLD

- **32G switch, new BIOS:** restart it in a planned outage, as the [upgrade guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/upgrade/cisco-mds-9000-software-upgrade-downgrade-guide-9x/upgrading-mds-nxos-release-9x.html) describes. Until then, the switch works with the old BIOS
- **64G switch:** install the EPLD update after 9.4(5a), in a planned outage. **The switch restarts by itself.** Read the [EPLD notes](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/release-notes/epld/cisco-mds-9000-series-epld-release-notes-945a.html)

## 7. Afterwards

1. Turn SAN Analytics on again, if you turned it off
2. Compare with the saved state
3. Save with `copy running-config startup-config`
4. Watch the fabric for some days before you do the other one

## Going Back

Going to an older version has its own paths and limits, and some features must be turned off first. Read Cisco's guide **before** you upgrade, and don't improvise.

## Verify

- `show version` shows 9.4(5a), for both kickstart and system
- `show module` shows every module as `ok`, `active` or `ha-standby`
- The [state script](scripts.md#before-and-after-a-change) finds nothing missing
- Every host has all its paths
- `show logging last 100` has no new errors

## See also

- [Release Notes](../release-notes.md)
- [Backup and Restore](backup-restore.md)
- [Escalation](../troubleshooting/escalation.md)
