---
tags:
  - san
  - operations
description: "Small problems in daily work with Cisco MDS: locks, commits, aliases, lost settings, trunks, port channels, logins and backups."
---
# Cisco MDS — Common Issues in Daily Work

<div class="kb-summary">
Small problems that come up while you work on a switch.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: down
q: "What's wrong?" {shape: diamond}
a: "A host lost its storage:\nTroubleshooting page"
b: "A command is refused:\nthis page"
c: "You can't log in:\nthis page"
q -> a
q -> b
q -> c
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.


**A host lost its storage, or a port is down?** Go to [Troubleshooting](../troubleshooting/common-issues.md).
## Before you begin

- **Access:** a login that can only read is enough to find the cause
- **Changes:** get approval before you clear a lock or change a setting
- **Names:** replace anything in `<angle_brackets>`, and the example VSANs, ports and names, with your own

## The Zoning Is Locked

```text
show zone status vsan 10
show zone pending-diff vsan 10
```

Someone started a change and didn't finish it. The status shows who, and on which switch. **Ask them first.** They can finish with `zone commit vsan 10`, or give up with `no zone commit vsan 10`.

If they can't, `clear zone lock vsan 10` on **that** switch removes the lock. **It also deletes their waiting changes.** Save the `pending-diff` first.

## My Zone Isn't Active

- **Not activated:** run `zoneset activate` with the right name
- **Not committed:** in enhanced mode, `zone commit` must follow
- **Not in the zoneset:** a zone alone does nothing

See [Add a Zone](procedures.md#add-a-zone).

## An Alias Can't Be Committed

```text
show device-alias status
show device-alias merge status
show cfs merge status name device-alias
```

| Message | Meaning |
|---|---|
| Locked by another user | Someone else is changing aliases. Ask them |
| Mode mismatch | One switch uses basic mode and another uses enhanced |
| `Device-alias enhanced zone member present` | A zone still uses the alias. Change the zone first |
| The name or WWPN exists | It's in use. Find out by what. **Don't delete it** |

## My Changes Are Gone After a Restart

They weren't saved. Look for unsaved changes at any time with `show running-config diff`, and save with `copy running-config startup-config`.

## One VSAN Doesn't Cross the Link

```text
show interface port-channel 1 trunk vsan
show vsan 10
```

- The VSAN must exist on **both** switches, and must not be suspended
- It must be allowed on both ends
- **Did someone run `switchport trunk allowed vsan` without `add`?** That replaces the whole list

## A Cable Doesn't Join the Port Channel

```text
show port-channel summary
show port-channel compatibility-parameters
show interface fc1/48
```

Speed, mode and allowed VSANs must be the same as the other ports. All cables must go to the **same** switch at the other end.

## I Can't Log In

| What you see | Check |
|---|---|
| Company account fails, local works | Is the sign-in server up? Is its key right? |
| Local account fails, company works | Normal while the server answers. Local accounts are the backup |
| Everyone is refused for a while | `login block-for` may be active after wrong passwords. Wait, or use the console |
| No connection at all | Address, firewall, or SSH turned off. Use the console |

## Logged In, but Commands Are Refused

Your role doesn't allow them. `show user-account` shows the role, and `show role` shows what it may do. **Remote accounts without a role** can get `network-operator`, which only reads.

## The Backup Is Empty

The account can't read the settings. `network-operator` isn't allowed to run `show running-config`. Use another role for backups. See [Access Control](../security/access-control.md).

## The Log Has the Wrong Time

```text
show clock
show ntp peer-status
```

Check the time server, and the firewall for UDP 123.

## Verify

- The command that failed now works
- `show zone status` and `show device-alias status` show no lock
- The change is saved

## See also

- [Troubleshooting](../troubleshooting/common-issues.md)
- [Procedures](procedures.md)
- [Command Reference](cli-reference.md)
