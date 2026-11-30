---
tags:
  - dell
  - operations
description: "How PowerStore CLI commands work, safe commands for checking status, and where to find steps for changes."
---
# Dell PowerStore CLI Reference

<div class="kb-summary">
How PowerStore CLI commands work, safe commands for checking status, and where to find steps for changes.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "Name the array with -d" {shape: rectangle}
s2: "Check the certificate" {shape: rectangle}
s3: "Choose a read-only command" {shape: rectangle}
s4: "Check that no results are missing" {shape: rectangle}
s5: "Use the linked steps for changes" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

Command details come from Dell's **PowerStore CLI Reference Guide 5.x (Rev. A14)** and **CLI
User Guide 5.x (Rev. A11)**, available from the [Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). The rest is general
safety advice. Check the guides for your version. Nothing here was run on a real array.

!!! danger "Always name the array with `-d`"
    Without it, the command goes to the saved default array, or to your own computer if
    there isn't one. Don't use old commands with `--address`, `-server`, or paths such as
    `"show /volume"`. **They don't match the format in Dell's guides.**

Dell recommends using the CLI version that comes with your **major PowerStoreOS release**.

## Command Format

```text
pstcli <switches> <object> [<qualifier>] <action> [<options>]
```

| Part | What it means |
|---|---|
| **Switches** | How to connect, including `-d <array>` |
| **Object** | What to check or change, such as `volume` or `alert` |
| **Qualifier** | The exact item. Use `-id` if you can |
| **Action** | What to do, such as `show` or `set`. **To change settings, it's `set`, not `modify`** |

## Connect Safely

| Switch | What it does |
|---|---|
| `-d` | Names the array. **Always include it** |
| `-ssl reject` | Rejects unknown certificates. **Use this in scripts** |
| `-ssl interactive` | Asks before accepting an unknown certificate for this session. This is the default |
| `-ssl accept` or `-ssl store` | **Accepts unknown certificates automatically, so don't use it** |
| `-save_cred` | Saves login details for that array and port in your local lockbox. Protect that account |
| `-default` | Saves a default array. **You still need to use `-d` every time** |

Dell's examples put passwords in the command. **Don't copy that.** Other people or logs may
be able to see them. Use a sign-in method your security team has approved, and don't paste
tokens into commands. Check an unknown certificate with the array's owner **in another
way** before you accept it.

## Check Status

These commands only show information. Replace `<switches>` with your approved connection
options, **including `-d <array>`**:

```text
pstcli <switches> cluster show -all
pstcli <switches> appliance show -all
pstcli <switches> hardware show -all
pstcli <switches> alert show -all
pstcli <switches> volume show -all
pstcli <switches> volume -id <volume-id> show
pstcli <switches> host_volume_mapping show -all
pstcli <switches> policy show -all
pstcli <switches> replication_session show -all
pstcli <switches> recycle_bin show -all
pstcli <switches> recycle_bin_config show
pstcli <switches> software_installed show -all
```

**An empty result doesn't mean healthy.** Use the
[health checks](health-checks.md#run-this-routine).

### Make Sure Nothing Is Missing

| Option | What it does |
|---|---|
| None | Shows up to **100 items** |
| `-all` | Shows up to **2,000 items** |
| `-offset <value> -limit <value>` | Shows a longer list in parts |
| `-select <fields>` | Chooses which fields to show. Check their names in the guide |
| `-output json` | Gives JSON output for approved scripts |

Compare the results with your approved list. Items can change while you read a long list in
parts, so check again if the totals don't match.

## Make Changes

This page has **no commands that change storage**. Use these steps:

| Task | Steps |
|---|---|
| Create or attach a volume | [Create and attach a volume](procedures.md#create-and-attach-a-volume) |
| Take a snapshot | [Create a snapshot](procedures.md#create-a-snapshot) |
| Restore or refresh | [Restore or refresh a volume](procedures.md#restore-or-refresh-a-volume) |
| Delete something | [Delete a volume or snapshot](procedures.md#delete-a-volume-or-snapshot) |
| Test failover | [Test asynchronous failover](procedures.md#test-asynchronous-failover) |
| Respond to a Metro failure | [Metro failures](procedures.md#metro-failures) |
| Upgrade | [Install and upgrade](install-upgrade.md) |

## REST API

Use Dell's REST API guide for your **exact version**, trusted certificates and the least
access needed. Check every response for errors and missing results. **Don't reuse API paths
or login examples from old pages**, and don't turn off certificate checks.

## Verify

- The command used the **right array** and the guide for your version
- It worked, and **no results were left out**
- Certificate checks stayed on, and no password or token was exposed
- Any change followed the linked steps and was approved

---

## See also

- [Powerstore — Procedures](../procedures/)
- [Powerstore — Scripts](../scripts/)
- [Powerstore — Health Checks](../health-checks/)
