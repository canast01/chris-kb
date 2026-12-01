---
tags:
  - dell
  - operations
description: "Why the PowerPath scripts were removed, and what to check before HBA or fabric work."
---
# PowerPath — Scripts

<div class="kb-summary">
Why the PowerPath scripts were removed, and what to check before HBA or fabric work.

*Applies to: PowerPath*
</div>
![PowerPath — Scripts](../../../../../assets/storage-dell-powerpath-operations-scripts.svg)

## Before you begin

- **People:** involve the storage team, and the host, app and cluster owners
- **Access:** you need permission to view PowerPath, switch and array status. Don't change anything
- **Guide:** have Dell's PowerPath guide for your exact version and operating system
- **Stop if:** anything is blank, missing, faulty or unclear. Don't start or continue any work

---

## Why the scripts were removed

!!! danger "All 10 PowerPath scripts were removed. Don't use saved or scheduled copies"
    We tested the six scripts that judge paths, using **fake** commands that couldn't connect to or change any system. **Five gave false passes.** The pre-change script said it was **safe to proceed with HBA maintenance** even when every path was dead. The other four weren't tested, so we removed them too. Three of those use `powermt check`, which can remove paths, and one can change settings. **Turn off automation that uses these scripts to approve work, and don't trust past results. Turn off any scheduled script that uses `powermt check` or changes settings now.** If another script is your only alert, set up and test a replacement first. Until then, check by hand.

| Test result | What the five scripts said |
|---|---|
| Every path was dead | All five gave a pass |
| Only one path was working | All five gave a pass |
| Every path used the same HBA | All five gave a pass. **The pre-change script said it was safe to start HBA work** |
| The path output was blank | All five gave a pass |

The scripts looked for text such as `4 paths, 0 dead`, which wasn't in any of the four Dell PowerPath guides we checked. Our tests used a layout from Dell's *PowerPath 8.x CLI and System Messages Reference*, not a real system. The sixth script didn't find any devices in that layout, so it stopped with an error. All six recognized dead paths when we gave them the text they expected, or used the same text check as one that did.

## Before any HBA or fabric work

This is general safety guidance, not a Dell procedure.

1. List **every** affected host, including all cluster nodes and hosts that start from the SAN.
2. On each host, use PowerPath's display commands. Compare **every** device and path with a trusted list. A missing device or blank result **isn't a pass**.
3. For **every** device, find which HBA each working path uses. At least one working path must use an HBA that **won't** be affected. Counting the paths isn't enough.
4. Check that the remaining paths can handle the load. If the design uses two fabrics, check for a working path through the other one.
5. Check the switches, array, cluster and boot disks too. Make sure there's a tested backup on a separate system.
6. Have a second person check the exact host, HBA and port. Get approval, and have a tested way to go back.
7. Work on **one** path or HBA at a time. Check every device again before you start the next one.

**If anything looks wrong, stop.** Don't unplug, reset, rescan, restart or remove anything else. Contact the storage team and Dell support.

## Don't use these commands as checks

!!! danger "Commands that can remove paths were taken out"
    Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt check` **offers to remove dead paths**, so it isn't a read-only check. Where apps can use native paths, it can cause **data loss or make data unavailable**. The guide also says not to use its `force` option in production. `powermt remove` removes paths, and removing a device's last path interrupts access to its data. `powermt remove dead` isn't in the guide's syntax.

    Don't remove or change any paths. Use PowerPath's display commands and the switch and array tools to find the cause. Then contact the storage team and Dell support, and use Dell's guide for your version. The safety advice is general guidance, not a Dell procedure. Other versions weren't checked.

If someone has already removed paths, **don't remove, restore or save anything else**. Record what you can see, then contact the storage team and Dell support straight away.

## If you write your own checks

- Treat **UNKNOWN** as a problem and return an error code. Use it for failed commands, and for blank, missing or unexpected results.
- Check that you got **every expected device and path**. For each device, record which HBA every working path uses.
- Never use commands that change the system. Never skip checking the host's SSH key, or hide errors.
- Test what happens when every path is dead, only one path works, every path uses the same HBA, devices are missing, or the output is blank. Then test it safely on a real system with your version.
- A script can't approve a change. Someone must check the results.

---

## See also

- [Powerpath — Procedures](../procedures/)
- [Powerpath — CLI Reference](../cli-reference/)
- [Powerpath — Health Checks](../health-checks/)
