---
tags:
  - deployment
  - san
description: "Set up a new Brocade switch: address, passwords, time, domain ID, zoning and links, in the right order, before it joins the fabric."
---
# Brocade Fabric OS — First Setup

<div class="kb-summary">
A new Brocade switch, from the box to the fabric, in the right order.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Rack, power,\nmanagement cable"
b: "Address, passwords,\ntime, DNS"
c: "Firmware"
d: "Security, alerts,\nSANnav"
e: "Domain ID and\ndefault zone"
f: "Connect to the fabric"
g: "Servers and storage,\nthen zoning"
a -> b -> c -> d -> e -> f -> g
```

!!! note "What was checked"
    Commands were checked against Broadcom's Fabric OS 9.2.x command reference. Nothing here was run on a real switch. Options can differ in other versions, so check yours with `help <command>`. On a director, `<port>` means slot and port, such as `3/12`.

## Before you begin

- [ ] **Two fabrics** are planned, and they're never connected to each other
- [ ] A free **domain ID** for each switch, and names from [the standards](../architecture/design-standards.md#names)
- [ ] IP address, DNS and two time servers
- [ ] The right optics, and enough licences for the ports
- [ ] Two separate power circuits
- [ ] The hardware guide of your model: it has the first address, the speed of the serial port and the first login

## 1. Basic Settings

Connect with the serial cable, and log in. The switch asks for [new passwords](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/passwd_922.html) at the first login. Then:

```bash
ipaddrset                                  # asks for address, mask and gateway
switchname "site1-fabA-sw01"               # you see it after the next login
tstimezone --interactive                   # first the time zone
tsclockserver "10.0.0.5;10.0.0.6"          # then two time servers
dnsconfig --add -domain example.local -serverip1 10.0.0.53
```

Save the passwords in your password safe. From now on, use SSH.

## 2. Firmware and Security

1. Install the version that your fabric uses. See [Firmware Upgrade](../operations/install-upgrade.md).
2. Work through the [Hardening checklist](../security/hardening.md#checklist): sign-in, telnet, SNMP version 3, logs.
3. [Add it to SANnav](../../sannav/operations/procedures.md#add-a-fabric), if it's the first switch of a new fabric.

## 3. Domain ID

Do this **before** you connect it to other switches. All ports go off for a moment:

```bash
switchdisable
configure          # Fabric parameters: yes. Set Domain, and Insistent Domain ID Mode: yes
switchenable
switchshow         # switchDomain shows your number, switchState is Online
```

Leave `R_A_TOV`, `E_D_TOV` and `BB credit` at their defaults, unless your fabric uses others. They [must be the same](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/configure.html) on all switches.

## 4. Default Zone

A new fabric should allow **nothing** until you say so. On the first switch, while nothing is connected:

```bash
defzone --show
defzone --noaccess
cfgsave
```

In an existing fabric, use the same setting as the other switches.

## 5. Connect It

- **First switch of a fabric:** nothing to do
- **Another switch:** follow [Add a Switch to a Fabric](../operations/procedures.md#add-a-switch-to-a-fabric), from the check for old zoning

## 6. Servers and Storage

1. Connect the storage, then the servers. Each has ports in **both** fabrics.
2. `nsshow` lists every port that has logged in.
3. The first zones. The first time, you also create the configuration:

    ```bash
    alicreate "srv01_p1", "10:00:00:90:fa:11:22:33"
    alicreate "array1_ctA_p1", "52:4a:93:7c:00:00:00:01"
    zonecreate "z_srv01_p1_array1", "srv01_p1; array1_ctA_p1"
    cfgcreate "cfg_fabA", "z_srv01_p1_array1"
    cfgenable "cfg_fabA"
    ```

    Later zones: [Add a Zone](../operations/procedures.md#add-a-zone).

4. Rescan on the server. It must see its volumes.

## 7. Finish

- [ ] Note the counters, and clear them once: `portstatsclear <port>`. From now on, every new error means something
- [ ] Make a [backup](../operations/backup-restore.md#make-a-backup)
- [ ] Pull one cable of a test server. It keeps working on the other fabric

## Verify

- `mapsdb --show` says `HEALTHY`
- `fabricshow` lists every switch, and `islshow` every link
- `tsclockserver` shows your time server, and `date` the right time
- `porterrshow` stays the same for an hour with traffic
- Each server has all its paths

## See also

- [Procedures](../operations/procedures.md)
- [Hardening](../security/hardening.md)
- [How It Works](../architecture/how-it-works.md)
