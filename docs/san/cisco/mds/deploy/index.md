---
tags:
  - san
  - deploy
description: "Set up a new Cisco MDS switch: first start, version, time, sign-in, VSANs, domain ID, links, zoning, backup and a final check."
---
# Cisco MDS — Deploy

<div class="kb-summary">
From an unopened switch to a working part of the fabric.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: down
a: "First start on the console"
b: "Update NX-OS"
c: "Time, logs, sign-in"
d: "VSANs and domain ID"
e: "Zoning settings"
f: "Compare with the fabric"
q: "All the same?" {shape: diamond}
g: "Connect the link"
s: "Fix it first"
a -> b -> c -> d -> e -> f -> q
q -> g: "Yes"
q -> s: "No"
s -> f
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.

## Before you begin

- **Access:** the console cable, and the `admin` account
- **Changes:** **a wrong setting can isolate or disturb the fabric that you connect to.** Finish every step before you plug in a link between switches
- **Names:** replace anything in `<angle_brackets>`, and the example VSANs, ports and names, with your own
- **Decide first:** name, address, VSAN numbers, and a domain ID that nobody else uses. See [Design Standards](../architecture/design-standards.md)

## 1. First Start

Connect to the console, and turn on the switch. The setup starts by itself. The answers that matter:

| Question | Answer |
|---|---|
| Admin password | A long one. Store it in your password safe |
| SNMP community | **No**. Use SNMPv3 later |
| Telnet | **No** |
| SSH, key type and length | **Yes**, `rsa`, **2048** or more. The default of 1024 is too short |
| NTP server | Your time server |
| Default switchport state | **shut**. Ports stay off until you need them |
| Default zone policy | **deny** |
| Full zoneset distribution | **yes** |
| Default zone mode | **enhanced**, if the fabric uses it |

More: [Setup utility](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fundamentals/cisco-mds-9000-nx-os-fundamentals-configuration-guide-9x/m_using_the_cisco_nx-os_setup_utility.html).

## 2. Update NX-OS

Do this **now**, while nothing is connected. Go to [9.4(5a)](../release-notes.md), and for a 64G switch also install the EPLD update. See [Install and Upgrade](../operations/install-upgrade.md).

## 3. Licenses

```text
show license
```

Check that the ports and features that you bought are licensed. Newer releases use Smart Licensing.

## 4. Time, Logs and Sign-In

1. Set [time and logs](../architecture/integrations.md)
2. Set up [sign-in](../security/authentication.md). **Keep a working local account**
3. Work through [Hardening](../security/hardening.md)

## 5. VSAN

```text
configure terminal
vsan database
vsan 10
vsan 10 name FAB_A_PROD
vsan 10 interface fc1/1
end
show vsan membership
```

## 6. Domain ID

```text
configure terminal
fcdomain domain 11 static vsan 10
fcdomain restart vsan 10
end
show fcdomain domain-list vsan 10
```

The switch only uses the number after the restart in the second line. **Do this while nothing is connected.** Later, changing the number stops traffic on this switch, or on the whole VSAN. More: [Domain parameters](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/system-management/cisco-mds-9000-nx-os-system-management-configuration-guide-9x/configuring_domain_parameters.html).

## 7. Zoning Settings

```text
show zone status vsan 10
show device-alias status
```

The new switch must have the same **zone mode**, **default zone** and **alias mode** as the fabric. To use enhanced mode with one session at a time:

```text
configure terminal
zone mode enhanced vsan 10
zone mode enhanced vsan 10 single-session
no zone default-zone permit vsan 10
end
```

The second line only works after the first, and it applies to **this switch only**.

!!! warning "Only on a new switch"
    On a fabric that's in use, these commands need a plan. Changing the default zone to deny cuts off every device that isn't in a zone.

## 8. Compare, Then Connect

Run this on the new switch **and** on the one that you'll connect it to:

```text
show vsan 10
show fcdomain domain-list vsan 10
show zone status vsan 10
show zoneset active vsan 10
show device-alias status
```

- [ ] The domain IDs are all different
- [ ] The mode, default zone and alias mode are the same
- [ ] The new switch has no old zones or aliases
- [ ] You saved the output of the running fabric

Then make the [port channel](../operations/procedures.md#connect-two-switches), on **one fabric only**. Do fabric B after everything in A works.

## 9. Save and Back Up

```text
copy running-config startup-config
```

Then copy the settings [to another system](../operations/backup-restore.md).

## Verify

- `show topology` shows the new switch
- `show fcdomain domain-list vsan 10` lists all switches, with one principal
- `show interface trunk vsan 10` shows that the link carries your VSAN
- `show module` and `show environment` have no errors
- A test host sees its storage through this switch
- After a planned restart, all settings are still there

## See also

- [Design Standards](../architecture/design-standards.md)
- [Procedures](../operations/procedures.md)
- [Hardening](../security/hardening.md)
