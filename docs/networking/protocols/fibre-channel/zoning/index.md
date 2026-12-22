---
tags:
  - networking
description: "Fibre Channel zoning: one server port per zone, peer and smart zoning, step-by-step commands for Brocade and Cisco MDS, and how to go back after a mistake."
---
# FC Zoning

<div class="kb-summary">
A zone says which ports may talk to each other. A wrong activation can cut off every server in the fabric, so save the old state first and change one fabric at a time.

*Applies to: Brocade Fabric OS 9 and later · Cisco MDS NX-OS 9 and later*
</div>

---

## Choose a method

| Method | A zone contains | Use it |
|---|---|---|
| **Peer zoning** (Brocade) or **smart zoning** (Cisco) | One storage port or group, and many servers. The switch keeps the servers apart | For new fabrics, because you need far fewer zones |
| **Single initiator** | One server port and its storage ports | Works everywhere |
| Many servers in a normal zone | | Avoid it. Servers disturb each other |

Always use WWPNs. A zone with switch port numbers stops working when someone moves a cable. Don't mix both in one zone.

---

## The safe order

```d2
direction: down

a: "Save the active zones\nand the configuration"
b: "Change fabric A"
c: "All old paths still there,\nand the new one too?" {shape: diamond}
d: "Change fabric B"
e: "Go back to the\nsaved zones"

a -> b -> c
c -> d: "Yes"
c -> e: "No"
```

---

## Brocade

```text
# 1. Look first, and keep the output. Is someone else changing zones?
cfgactvshow
cfgtransshow
configupload

# 2. Names for the ports
alicreate "esx01_hba1", "10:00:00:10:9b:00:00:01"
alicreate "array1_ct1", "50:00:00:00:00:00:00:01"

# 3a. Normal zone
zonecreate "esx01_hba1__array1", "esx01_hba1; array1_ct1"

# 3b. Or a peer zone: storage is the principal, servers are members
zonecreate --peerzone "array1_peer" -principal "array1_ct1" -members "esx01_hba1"

# 4. Add it to the configuration that's ACTIVE now, then activate
cfgadd "fabric_a_cfg", "esx01_hba1__array1"
cfgenable "fabric_a_cfg"

# 5. Check
cfgactvshow
```

- `cfgenable` also saves. `cfgsave` alone **doesn't activate** anything, and leaves saved and active zones different.
- Check the name of the configuration twice. `cfgenable` with an old one replaces all active zones.
- To drop changes that you haven't saved, use `cfgtransabort`.

---

## Cisco MDS

```text
! 1. Look first, and keep the output. Is the mode "basic" or "enhanced"?
show zoneset active vsan 10
show zone status vsan 10
copy running-config bootflash:before-zoning.cfg

configure terminal

! 2. Names for the ports
device-alias database
  device-alias name esx01_hba1 pwwn 10:00:00:10:9b:00:00:01
  device-alias name array1_ct1 pwwn 50:00:00:00:00:00:00:01
device-alias commit

! 3. Zone. With smart zoning, add "init" or "target" after each member
zone name esx01_hba1__array1 vsan 10
  member device-alias esx01_hba1
  member device-alias array1_ct1

! 4. Add it to the ACTIVE zone set and activate it
zoneset name fabric_a_zs vsan 10
  member esx01_hba1__array1
zoneset activate name fabric_a_zs vsan 10

! 5. Only in enhanced mode: look at the changes, then commit
show zone pending-diff vsan 10
zone commit vsan 10
end

! 6. Check, then save on all switches of the fabric
show zoneset active vsan 10
copy running-config startup-config fabric
```

- In the output, a `*` in front of a member means that it's logged in.
- Without the last command, the full zone list can be lost at a restart.
- Turn on `zoneset distribute full vsan 10`, so all switches keep the same list.

---

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Zone exists, but no storage | It isn't active, or the WWPN is wrong | Look at the **active** zones, and compare addresses |
| Zone is right, still no storage | The storage doesn't know the server | Add the WWPN on the storage system |
| Another change is in progress | Someone else has an open session | **Ask them** before you cancel it |
| Two switches don't join | Their zone lists differ, or have the same names with other content | Keep the link off. Compare both lists, and let one switch take over the list of the other |

---

## Sources

- Broadcom: [zoneCreate](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/zoneCreate.html), [cfgSave](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/cfgSave.html) and [peer zoning](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-administration/9-2-x/Administering-Advanced-Zoning-AG/v26773885.html)
- Cisco: [configuring and managing zones](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fabric/cisco-mds-9000-nx-os-fabric-configuration-guide-9x/configuring_and_managing_zones.html) and [smart zoning](https://www.cisco.com/c/en/us/support/docs/storage-networking/zoning/116390-technote-smartzoning-00.html)

## See also

- [WWNs](../wwns/index.md)
- [Paths](../paths/index.md)
