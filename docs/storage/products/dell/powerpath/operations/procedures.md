---
tags:
  - dell
  - operations
description: "Procedures reference covering Change Readiness, Maintenance Window, Post-Change Validation."
---
# PowerPath — Procedures

<div class="kb-summary">
Procedures reference covering Change Readiness, Maintenance Window, Post-Change Validation.

*Applies to: PowerPath*
</div>

!!! danger "Don't run `powermt restore` based on this page"
    This page still needs a full review. Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt restore` **tests paths and can change them**. If a working path fails its test, the command **marks it dead**. Other paths on the same HBA and port may be marked dead too. It also tries to bring back dead storage devices. Some may be dead because of write errors that could damage data, and more writes could make that worse. On Unity, VNX and CLARiiON, it also moves LUNs to their default storage processor. It **doesn't reload saved settings**: the guide lists `powermt load` for that.

    **Don't run `restore`, `load`, `config` or `save` from this page, or run `restore` automatically at startup.** Find the cause first, and check every path and device without changing anything. Then contact the storage team and Dell support, and use Dell's guide for your version. Other versions weren't checked.

```d2
direction: right

change_readiness: "Change Readiness" {shape: rectangle}
maintenance_window: "Maintenance Window" {shape: rectangle}
postchange_validation: "Post-Change Validation" {shape: rectangle}
verify_all_paths_are_active: "Verify All Paths Are Active" {shape: rectangle}
restore_dead_paths: "Restore Dead Paths" {shape: rectangle}
change_load_balancing_policy: "Change Load Balancing Policy" {shape: rectangle}

change_readiness -> maintenance_window
maintenance_window -> postchange_validation
postchange_validation -> verify_all_paths_are_active
verify_all_paths_are_active -> restore_dead_paths
restore_dead_paths -> change_load_balancing_policy
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Change Readiness

Verify these items before performing any SAN fabric maintenance, array-side masking change, or PowerPath upgrade on a host.

- [ ] `powermt display dev=all` confirms all paths are alive and path count matches the site baseline — do not start a SAN change with dead paths already present
- [ ] Save current PowerPath configuration before any change: `powermt save` — this persists the policy and path state so it can be reviewed or restored if the change causes issues
- [ ] `powermt check_registration` confirms the license is valid — an expired license will degrade paths to `unlic` state after a reboot
- [ ] Confirm the expected post-change path count per device — for a single SAN port maintenance event, each device should retain at least half its paths
- [ ] If this is a PowerPath version upgrade: confirm OS and kernel version compatibility against the Dell PowerPath support matrix before installing
- [ ] Quiesce or verify host I/O is healthy before the change — confirm the application is not in a high-latency state that would be worsened by temporarily reduced path count
- [ ] Notify the application team that SAN maintenance will temporarily reduce available paths; confirm their application can tolerate this
- [ ] Document the current `powermt display dev=all` output as the pre-change baseline for post-change comparison

| Item | Status | Notes |
|---|---|---|
| All paths alive, count matches baseline | | |
| powermt save completed | | |
| License valid (check_registration) | | |
| Post-change minimum path count acceptable | | |
| OS/kernel compatibility verified (if upgrade) | | |

## Maintenance Window

Steps for SAN port or fabric maintenance that will temporarily reduce the active path count on PowerPath hosts.

1. Identify all hosts with paths through the port or fabric component being maintained — run `powermt display dev=all` on each host and record the pre-change path count per device
2. Run `powermt save` on each affected host to persist the current policy and path configuration
3. Confirm each device will retain at least half its active paths during the maintenance — do not proceed if a device would drop to a single path or zero paths
4. Notify application owners that path count will be temporarily reduced; confirm applications can tolerate the reduced redundancy
5. Remove or disable the target SAN port or fabric component per the approved runbook
6. On affected hosts, run `powermt display dev=all` to confirm remaining paths are alive and I/O is continuing via the surviving paths
7. Complete the maintenance on the SAN port or fabric component; restore the port to service
8. Run `powermt restore` on each affected host to bring the returned paths back online, then run `powermt display dev=all` to confirm the original path count has been restored

## Post-Change Validation

Run these checks after any SAN, fabric, or PowerPath change to confirm multipath health is fully restored.

- [ ] `powermt display dev=all` — all paths are alive and path count per device matches the pre-change baseline; no dead paths remain
- [ ] `powermt display ports class=all` — all HBA ports show `alive`; no ports stuck in `dead` state
- [ ] `powermt display options` — Each array class has its default policy (CLAROpt for Unity/VNX/CLARiiON, ADaptive for PowerMax/PowerStore, SymmOpt for Symmetrix); no policy drift occurred during the change
- [ ] `powermt check_registration` — license remains valid post-change
- [ ] No path flap entries in host OS logs in the 30 minutes following the maintenance window
- [ ] Application owners confirm I/O has resumed normally and no elevated latency is observed
- [ ] `powermt save` run after the change to persist the restored configuration state

---

## Verify All Paths Are Active

```bash
# Display all PowerPath-managed devices and path states
powermt display dev=all
```

Check that every path for every device shows `alive`. The path count per device should match the site baseline (typically 4 or 8 paths for dual-fabric FC environments). Any path showing `dead` or `unlic` requires investigation before proceeding with changes.

## Restore Dead Paths

```bash
# Attempt to restore all dead paths
powermt restore dev=all

# Re-check path state after restore
powermt display dev=all
```

If paths remain `dead` after `powermt restore`, investigate the underlying cause: check SAN switch port state, array-side masking, and HBA port state on the host. Dead paths that do not recover after restore indicate a connectivity or zoning issue that must be resolved before the host is considered fully healthy.

## Change Load Balancing Policy

```bash
# Apply ServiceTime policy to all devices (recommended for most arrays)
powermt set policy=ServiceTime dev=all

# Other supported policies:
# powermt set policy=CLARiiON dev=all      (legacy optimised round-robin)
# powermt set policy=LeastBlocks dev=all   (routes to path with fewest pending blocks)
# powermt set policy=RoundRobin dev=all    (distributes I/O evenly across all paths)

# Save the new policy so it persists across reboots
powermt save
```

After changing the policy, monitor `powermt display dev=all` for a few minutes to confirm I/O is distributing across paths as expected. A brief rebalance lag is normal.

## Save Current PowerPath Configuration

```bash
# Save current path configuration and policy to disk
powermt save
```

Run `powermt save` after any path change, policy change, or new LUN discovery to ensure the configuration persists across reboots. The saved configuration is written to `/etc/powermt.custom` (Linux) and is automatically loaded at boot by `powermt restore`.

## Remove a Dead Device Entry


!!! danger "Commands that can remove paths were taken out"
    Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt check` **offers to remove dead paths**, so it isn't a read-only check. Where apps can use native paths, it can cause **data loss or make data unavailable**. The guide also says not to use its `force` option in production. `powermt remove` removes paths, and removing a device's last path interrupts access to its data. `powermt remove dead` isn't in the guide's syntax.

    Don't remove or change any paths. Use PowerPath's display commands and the switch and array tools to find the cause. Then contact the storage team and Dell support, and use Dell's guide for your version. The safety advice is general guidance, not a Dell procedure. Other versions weren't checked.

**Don't remove any paths. Find out what still uses the device, then get help from the storage team and Dell support.** Removing a path that's still needed can interrupt access to data.

## Update PowerPath After Adding New LUNs

```bash
# Discover newly zoned or mapped LUNs
powermt config

# Verify new devices appear in the device list with all expected paths
powermt display dev=all
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `powermt: Command not found` | **Stop. Don't start, stop, restart or reload PowerPath or `multipathd`, or load drivers, to clear this error.** Hosts could lose access to their storage. Keep the logs, check the paths without changing anything, and contact Dell support. |

Run `powermt config` after new LUNs have been zoned and masked to the host at the array. New devices will appear in `powermt display dev=all` output with the configured load-balancing policy applied automatically. Run `powermt save` after discovery to persist the updated configuration.

---

## See also

- [Powerpath — Health Checks](../health-checks/)
- [Powerpath — CLI Reference](../cli-reference/)
- [Powerpath — Common Issues](../../troubleshooting/common-issues/)
