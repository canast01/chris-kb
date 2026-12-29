---
tags:
  - troubleshooting
  - unity
  - dell
  - known-issues
description: "Where to find real Dell Unity known issues, and problems that look like bugs but usually are not, with safe checks for each."
---
# Dell Unity — Known Issues and Error Codes

<div class="kb-summary">
Where to find Dell's known issues for your version, and problems that look like bugs but usually aren't.

*Applies to: Unity XT, UnityVSA, OE 5.x*
</div>

!!! note "What was checked"
    The `uemcli` commands come from Dell's *Unity Unisphere CLI User Guide* (version 5.5.5). Other facts come from Dell's guides and articles, some read as copies or excerpts. Nothing here was run on a real array.

```d2
direction: down
err: "You see an error"
ver: "Find your exact OE version"
rn: "In Dell's release notes for it?" {shape: diamond}
fix: "Follow Dell's fix or workaround"
tab: "Check the tables below"
case: "Open a Dell case"
err -> ver -> rn
rn -> fix: "Yes"
rn -> tab: "No"
tab -> case: "not solved"
```

## Before you begin

- **This isn't a list of Dell's bugs.** For those, read the **release notes** for your OE version, and Dell's support articles
- **Access:** the **Operator** role is enough for the checks
- **Changes:** don't restart an SP, or change replication, to clear an error

In each command, `<switches>` means your approved connection options, **including `-d <array>`**. See [CLI Reference](../operations/cli-reference.md#connect-safely).

## Find Your Version and Alerts

```text
uemcli <switches> /sys/general show -detail
uemcli <switches> /event/alert/hist show
```

## Host Access

| What you see | Usual cause | What to do |
|---|---|---|
| The host can't see a LUN | The initiator isn't registered, or the host has no access | Check the host under **Access > Hosts**, then zoning or iSCSI sign-in |
| NFS says `Permission denied` | The share doesn't give that client access | Check the share's default access and host list |
| SMB sign-in fails for everyone | DNS, the clock or the domain connection | Compare the NAS server's time with the domain controllers |

## Replication

| What you see | Usual cause | What to do |
|---|---|---|
| A session isn't healthy | The systems can't reach each other | Check the [replication ports](../architecture/ports.md#replication) |
| It broke after an update to OE 5.5 | Port **5086** is closed. Dell needs it from OE 5.5.0 | Open it between the replication addresses |
| You can't write to the old source after a failover | **This is normal** | Don't "fix" it. Follow the plan in [Common Issues](common-issues.md#replication) |

!!! danger "Don't fail over, fail back or resume to clear an error"
    You could overwrite the newest data. Find out **which side has it** first, and get Dell's help if you aren't sure.

## Unisphere and CLI

| What you see | Usual cause | What to do |
|---|---|---|
| The page is blank after an update | The browser kept old files | Try a private window, then clear the cache |
| `uemcli` sign-in fails after a password change | The saved password is old | Remove it with `uemcli -d <array> -removeUser`, then save the new one with `-saveUser` |
| A certificate warning | The certificate changed, or was never trusted | Check it with the array's owner **before** you accept it |

## Verify

- The error is gone, and `Health state` is `OK (5)`
- No new alerts have appeared
- The cause is in your records, with Dell's article number if there is one

## See also

- [Common Issues](common-issues.md)
- [Diagnostics](diagnostics.md)
- [Escalation](escalation.md)
- [Install & Upgrade](../operations/install-upgrade.md)
