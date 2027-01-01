---
tags:
  - operations
  - san
description: "What you see on a Brocade switch, the first command to run, and the page with the steps."
---
# Fabric OS — Quick Problem Finder

<div class="kb-summary">
What you see, the first command, and where the steps are.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

| You see | First command | Steps |
|---|---|---|
| A server can't see its storage | `nodefind <wwn>` | [Host and storage](../troubleshooting/common-issues.md#a-host-cant-see-its-storage) |
| A port is down, or has errors | `porterrshow` | [Port](../troubleshooting/common-issues.md#port-is-down-or-has-errors) |
| A switch is missing, or a link is `segmented` | `switchshow` | [Split fabric](../troubleshooting/common-issues.md#the-fabric-has-split) |
| Another switch is principal now | `fabricshow` | [Main switch](../troubleshooting/common-issues.md#the-main-switch-changed) |
| Many servers are slow at once | `mapsdb --show congestion` | [Slow device](../troubleshooting/common-issues.md#a-slow-device-is-holding-up-others) |
| `mapsdb` doesn't say `HEALTHY` | `mapsdb --show` | [Health](../troubleshooting/common-issues.md#the-switch-isnt-healthy) |
| Zoning is different after a restart | `cfgactvshow` | [Zoning](../troubleshooting/common-issues.md#zoning-changes-are-missing-after-a-restart) |

## Before you begin

- **Check the other fabric first.** Every server needs working paths there before you touch anything
- **Save the numbers** before you clear a counter or restart something. Support needs them

## You Can't Find a Port or a Device

The switch may be split into **logical switches** ([Virtual Fabrics](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/lsCfg_921.html)). You see only the one that you're in:

```bash
fosconfig --show        # is Virtual Fabrics on?
lscfg --show            # all logical switches, and their ports
setcontext <fid>        # go to another one
```

Virtual Fabrics doesn't need a licence, and it's on by default. **Don't turn it on or off to test something:** the [whole chassis restarts](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/fosConfig.html).

## A Zoning Change Doesn't Work

| You see | Reason |
|---|---|
| Your zone is in `cfgshow`, but not in `cfgactvshow` | It's saved, but not **active**. `cfgenable` is missing |
| Your change is gone | Someone else saved first. `cfgsave` and `cfgenable` can [abort an open change](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/cfgEnable.html) on another switch |
| Two servers see each other | They're in one zone. Use one server port per zone, or a [peer zone](procedures.md#add-a-zone) |

## Verify

- What you saw at the start is gone, and stays away through a busy time
- All servers have all their paths

## See also

- [Common Issues with steps](../troubleshooting/common-issues.md)
- [Procedures](procedures.md)
- [When to Call Support](../troubleshooting/escalation.md)
