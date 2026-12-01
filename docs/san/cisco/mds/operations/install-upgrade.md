---
tags:
  - operations
  - san
---
# Cisco MDS 9000 — Install and Upgrade

*Applies to: Cisco MDS / NX-OS*
![Cisco MDS 9000 — Install and Upgrade](../../../../assets/san-cisco-mds-operations-install-upgrade.svg)

!!! danger "Before an upgrade"
    - Follow Cisco's [upgrade instructions](https://www.cisco.com/c/en/us/support/docs/storage-networking/mds-9000-nx-os-san-os-software/118952-technote-mds9k-00.html) **exactly**, and use the local console.
      Check every step of your path in the [upgrade guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/upgrade/cisco-mds-9000-software-upgrade-downgrade-guide-9x.html).
    - **Going from a release before 9.4(1a) to one after it:** stop at 9.4(1a) first.
    - **SAN Analytics (CSCwo03706):** if it's turned on, an upgrade can corrupt the
      forwarding tables (TCAM). This affects the 9132T, 9148T, 9396T, and 9700 switches
      with a 32 Gbps module. Save its settings and turn it off first, as Cisco describes.
    - 9700 switches need extra steps, including a supervisor switchover.
    - Upgrade one fabric at a time, and check that hosts have working paths through the other.

**Check first.** These commands don't start the upgrade:

```text
show version image bootflash:<system-image>
show incompatibility system bootflash:<system-image>
show install all impact kickstart bootflash:<kickstart-image> system bootflash:<system-image>
```

Read the impact for every module. **Stop if anything is disruptive** and that isn't planned. Also compare each file's checksum with Cisco's. Then back up the configuration to another server and finish all of Cisco's steps.

**`install all` without `show` starts the upgrade.** Run it only in the maintenance window:

```text
install all kickstart bootflash:<kickstart-image> system bootflash:<system-image>
```

```bash
# Step 1 — Move all host and storage ports to other switches
# Step 2 — Disable the ISL port-channels to isolate the switch from the fabric
interface port-channel1
  shutdown

# Step 3 — Confirm no devices are still logged in
show flogi database

# Step 4 — Physically remove the switch
# Step 5 — Update CMDB and domain ID register
```


```text title="Expected output"
mds9710-switch1# interface port-channel1
mds9710-switch1(config-if)# shutdown
mds9710-switch1(config-if)# exit
mds9710-switch1# show flogi database
FLOGI Database for Switch ID 0x123456:

 FCID       Port Name                    Node Name                    Class
-------- ---------- ----------------------- ----------------------- -------
(no entries found)

mds9710-switch1#
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `% Invalid command` | Verify you are in the correct configuration mode; use `config t` before entering interface mode. |
    | `% Port-channel1 does not exist` | Create the port-channel first with `interface port-channel 1` in global config, or confirm the correct port-channel number matches your ISL configuration. |
## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Mds — Procedures](../procedures/)
- [Mds — Health Checks](../health-checks/)
- [Mds — Deploy](../../deploy/)
