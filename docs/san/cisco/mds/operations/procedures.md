---
tags:
  - san
  - operations
description: "Add an alias or zone, remove a host, create a VSAN, connect two switches, replace a module and remove a switch on Cisco MDS."
---
# Cisco MDS — Procedures

<div class="kb-summary">
Step-by-step tasks for hosts, zones, VSANs, links and hardware.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: down
a: "Save the settings and\nthe active zoning"
b: "Change fabric A"
q: "Does every host have\nboth paths?" {shape: diamond}
c: "Change fabric B"
s: "Stop, and put A back"
a -> b -> q
q -> c: "Yes"
q -> s: "No"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.

## Before you begin

- **Access:** `network-admin`, or your own role for zones
- **Changes:** **these steps can cut hosts off from their storage.** Use an approved change window
- **Names:** replace anything in `<angle_brackets>`, and the example VSANs, ports and names, with your own
- **One fabric at a time:** change A, check every host, and only then change B
- **Save first.** Run this, and keep the output:

```text
copy running-config startup-config
show zoneset active vsan 10
show zone status vsan 10
show flogi database vsan 10
```

## Add a Device Alias

1. Find the WWPN of the host port, and **compare it with the host itself**:

    ```text
    show flogi database vsan 10
    ```

2. Add the alias, look at the change, and commit it:

    ```text
    configure terminal
    device-alias database
    device-alias name esxi01_hba0 pwwn 21:00:00:e0:8b:05:05:04
    exit
    show device-alias database pending-diff
    device-alias commit
    end
    ```

**If it says that the name or WWPN exists,** don't delete anything. Find out which device uses it.

!!! danger "Commit can overwrite other switches"
    If the switches don't have the same alias list, `device-alias commit` replaces the others' lists with this one. First check that `show cfs merge status name device-alias` shows **one** group, without errors.

## Add a Zone

1. Look at the active zoneset, and **note its exact name**:

    ```text
    show zoneset active vsan 10
    show zone status vsan 10
    ```

    If `show zone status` shows a lock, someone else is changing zones. Stop, and ask them.

2. Create the zone, with one host port and its storage ports. Add it to the zoneset:

    ```text
    configure terminal
    zone name esxi01_hba0__array01 vsan 10
      member device-alias esxi01_hba0
      member device-alias array01_ct0
      member device-alias array01_ct1
    zoneset name <active-zoneset> vsan 10
      member esxi01_hba0__array01
    end
    ```

    With smart zoning, add `init` after the host and `target` after each storage port.

3. Compare the zoneset that you're going to activate with the active one:

    ```text
    show zoneset name <active-zoneset> vsan 10
    show zoneset active vsan 10
    ```

    **Only your new zone should be different.** If zones are missing, stop.

4. Activate it:

    ```text
    configure terminal
    zoneset activate name <active-zoneset> vsan 10
    ```

5. **Enhanced mode only:** read the waiting changes, then commit:

    ```text
    show zone pending-diff vsan 10
    zone commit vsan 10
    end
    ```

    `zone commit` applies **every** waiting change, including other people's. With `zone confirm-commit enable vsan 10`, the switch shows the differences and asks you each time.

6. Check that it works, then save:

    ```text
    show zoneset active vsan 10
    copy running-config startup-config
    ```

    A `*` beside a member means that it's logged in.

!!! danger "The wrong zoneset name cuts off every other host"
    Only one zoneset is active. If you activate another one, it **replaces** all the zones that work now. Copy the name from step 1.

**Roll back:** take your zone out of the zoneset with `no member <zone>`, then repeat steps 3 to 6.

## Remove a Host

1. Ask the owner, and check that the host is **off** or no longer uses this storage
2. Take its zone out of the zoneset, activate, and commit as above
3. Wait a few days. It's easy to put back
4. Delete the zone and the alias
5. Shut down the port, and change its description

## Create a VSAN

```text
configure terminal
vsan database
vsan 10
vsan 10 name FAB_A_PROD
end
show vsan
```

Create it on **every** switch that needs it, and allow it on the links between them.

## Move a Port to Another VSAN

!!! danger "The device is cut off at once"
    It leaves its VSAN and all its zones. Only do this with a port that nobody uses, or in a planned outage.

```text
show interface fc1/5
show flogi database interface fc1/5
configure terminal
vsan database
vsan 10 interface fc1/5
end
show vsan membership interface fc1/5
```

**Don't delete a VSAN** while ports are in it. They go to VSAN 4094 and stop working. If you create the VSAN again, the ports **don't** come back by themselves.

## Connect Two Switches

First, compare both switches: [Compare, Then Connect](../deploy/index.md#8-compare-then-connect). Then, on **each** switch:

```text
configure terminal
interface port-channel 1
  switchport description <other-switch>
  switchport trunk allowed vsan 10
interface fc1/47-48
  channel-group 1 force
  no shutdown
end
show port-channel summary
show interface trunk vsan 10
```

- `force` gives the ports the settings of the port channel. **Only use ports that nobody uses**
- From 8.4(1), the mode is **active**, so a wrong cable is noticed
- Use at least two cables. On a director, put them in different modules

**To add another VSAN later:** use `switchport trunk allowed vsan add 20`. **Without `add`, you replace the list**, and the other VSANs stop. More: [Trunking](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/interfaces/cisco-mds-9000-nx-os-interfaces-configuration-guide-9x/configuring_trunking.html).

## Allow Several WWPNs on a Port

Blade switches and virtual machines need NPIV:

```text
configure terminal
feature npiv
end
```

It applies to the whole switch. Don't confuse it with `feature npv`, which **erases the switch**.

## Connect Devices in Two VSANs

**Inter-VSAN routing (IVR)** lets a device in one VSAN use a device in another. It needs a license. It's harder to run and to fix, so use one VSAN if you can.

1. `feature ivr` and `ivr nat` on every switch that joins the VSANs
2. `ivr distribute`, so that the switches share the settings
3. Create the topology and activate it
4. Create an IVR zone and an IVR zoneset, and activate it
5. `ivr commit`

Follow [Cisco's example](https://www.cisco.com/c/en/us/support/docs/storage-networking/ivr/200087-IVR-Scenarios-and-vsan-topologies.html) and [guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/ivr/cisco-mds-9000-nx-os-ivr-configuration-guide-9x/basic_ivr.html) exactly. A mistake can affect both VSANs.

## Replace a Module in a Director

1. Move or shut down its ports. **Check that each host has another path**
2. Save the settings, and note which ports were on
3. Turn the module off:

    ```text
    configure terminal
    poweroff module <slot>
    end
    show module
    ```

4. Replace it, following the [hardware guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/hw/9700/cisco-mds-9700-switching-module-installation-guide/installing-removing-and-verifying-field-replaceable-units.html)
5. Turn it on with `no poweroff module <slot>`, and wait until `show module` says `ok`
6. Turn on the ports that were on before

If the new module is a **different model**, remove the old settings with `purge module <slot> running-config`. This deletes the settings of all its ports.

For a **supervisor**, make sure that it's the standby one, and use `out-of-service module <slot>`. Wait for `powered-dn` before you pull it out. Otherwise traffic can stop.

## Switch to the Other Supervisor

```text
show system redundancy status
show module
```

Only continue if the other one says `ha-standby`. Then:

```text
system switchover
```

Your session ends. Connect again, and wait until the old one is `ha-standby`. More: [High availability](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/high-availability/cisco-mds-9000-nx-os-high-availability-configuration-guide-9x/configuring_high_availability.html).

## Remove a Switch

1. Move all hosts and storage to other switches
2. `show flogi database` must be **empty**
3. Check with `show topology` that no other switch needs this one to reach the rest
4. Shut down the links to it, on **both** ends
5. Wait a few days
6. Take a last backup, and erase the switch before it leaves the building
7. Update your records and the list of domain IDs

## Verify

After every change:

- Every host has all its paths, in fabric A **and** fabric B
- `show zoneset active vsan 10` shows what you planned, and nothing is missing
- `show logging last 50` has no new errors
- You saved it with `copy running-config startup-config`
- The change is in your change record

## See also

- [Scripts](scripts.md)
- [Backup and Restore](backup-restore.md)
- [Common Issues](../troubleshooting/common-issues.md)
