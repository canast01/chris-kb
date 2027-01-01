---
tags:
  - operations
  - san
description: "A daily look at Brocade switches, the checks after a change, and one way to ask many switches at once."
---
# FabricOS — Health Checks

<div class="kb-summary">
A daily look at Brocade switches, the checks after a change, and one way to ask many switches at once.

*Applies to: Brocade FOS 9.x*
</div>

## Before you begin

- **Access:** the `user` role is enough to look. Changes need `admin`, or `zoneadmin` for zoning only
- **Timing:** some steps can interrupt service or change data. Read each one to the end, check what it affects, and use an approved window for changes
- **Not at the same time:** no upgrade or data move is running on the same systems
- **Notes:** save what you see before and after

---

## Run This Routine

1. `switchshow` — verify all ports show **Online**; check switch state field shows **Healthy**
2. `fabricshow` — list all switches in fabric; flag any missing domain IDs or disconnected members
3. `porterrshow` — scan every port for non-zero CRC, LR_IN, or LR_OUT; non-zero requires immediate investigation
4. `cfgshow` — confirm active cfg name matches expected zoning configuration for this fabric
5. `islshow` — all ISLs should show **Up** at expected speed and link distance; investigate any Down ISLs
6. `sfpshow` — review Tx/Rx power dBm for every port against SFP vendor thresholds; replace out-of-range SFPs
7. `portshow <port>` on all F-ports (NPIV environments) — verify expected initiator WWNs are logged in
8. `configshow -all | wc -l` — confirm non-zero output; then `configupload` to save current config to backup server

---

## Post-Change Validation

- [ ] `switchshow` — all ports back in expected state, no unexpected offline ports
- [ ] `fabricshow` — fabric membership intact, principal switch unchanged
- [ ] `islshow` — all ISLs up and at expected speed
- [ ] `porterrshow` — no new error counter increments since change completed
- [ ] `cfgshow` — active zone config name and contents match expected post-change state
- [ ] Host multipath paths are active and balanced (check host-side multipath tool)
- [ ] Management platform (SANnav) shows no new alarms for affected fabric
- [ ] Close change ticket with validation evidence attached

---

## Quick SSH Health Sweep

Run from the jump host (Linux) to collect switch status without logging in interactively:

```bash
# Collect key health data from each switch via SSH
for SWITCH in switch01.san.local switch02.san.local; do
  echo "=== $SWITCH ==="
  ssh admin@"$SWITCH" "switchshow; fabricshow; porterrshow"
done
```

---

## Verify

- `switchshow` and `fabricshow` show the same ports and switches as before, plus your change
- The numbers in `porterrshow` no longer go up
- `mapsdb --show` shows no new problem

---

## See also

- [Fabric Os — Procedures](../procedures/)
- [Fabric Os — CLI Reference](../cli-reference/)
- [Fabric Os — Common Issues](../../troubleshooting/common-issues/)
