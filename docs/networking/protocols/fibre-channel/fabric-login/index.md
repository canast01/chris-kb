---
tags:
  - networking
description: "Fibre Channel login step by step: FLOGI, name server, PLOGI and PRLI, how to check each step on Brocade and Cisco, and what it means when one fails."
---
# Fibre Channel — Fabric Login

<div class="kb-summary">
Before a server sees storage, its port logs in to the switch, then to the storage port. If you know which step fails, you know where to look.

*Applies to: Brocade Fabric OS · Cisco MDS NX-OS*
</div>

---

## The steps

```d2
shape: sequence_diagram

h: "Server port"
s: "Switch"
n: "Name server"
t: "Storage port"

h -> s: "FLOGI: let me in"
s -> h: "Accepted, your address (FCID) is ..."
h -> n: "PLOGI, then: this is me"
h -> n: "Which storage ports may I see?"
n -> h: "Only those in my zones"
h -> t: "PLOGI: port login"
h -> t: "PRLI: let's talk SCSI or NVMe"
t -> h: "Accepted"
h -> t: "Which LUNs do you have for me?"
```

**Zones matter only after the first login.** A port without a zone still shows up on the switch. If it doesn't, the reason is the cable, the optic, the speed or the port settings.

---

## Which step fails?

| Step | Check | If it fails |
|---|---|---|
| **1. Link** | Brocade `switchshow`, Cisco `show interface brief` | Cable, optic, speed, or the port is switched off |
| **2. FLOGI** | Brocade `nodefind <wwpn>`, Cisco `show flogi database` | Wrong VSAN or port type, or port security |
| **3. Name server** | Brocade `nsshow` or `nscamshow` for other switches, Cisco `show fcns database` | The switches aren't joined |
| **4. Zone** | Brocade `cfgactvshow`, Cisco `show zoneset active` | [Zoning](../zoning/index.md) |
| **5. Login to storage** | The storage system shows the port as connected | The storage doesn't know the WWPN |
| **6. LUNs** | Rescan the server | No volume is assigned to this server |

---

## Commands

```text
# Brocade
switchshow                 all ports. "F-Port" with a WWPN means logged in
portshow <port>            state and WWPNs of one port
fcping <wwpn-1> <wwpn-2>   can these two talk, and is there a zone?

! Cisco MDS
show flogi database interface fc1/1
show fcns database detail vsan 10
show interface fc1/1
fcping pwwn <wwpn> vsan 10
```

```bash
# Linux: which remote ports does the server see?
grep . /sys/class/fc_remote_ports/rport-*/port_name /sys/class/fc_remote_ports/rport-*/port_state
```

---

## Repeated logins

If the log shows the same port logging in and out again and again, don't reset it at once. First look at the [error counters](../troubleshooting/index.md#read-the-counters) on both ends. Usually, it's a dirty connector, a bad optic, or a server that keeps restarting.

---

## See also

- [Troubleshooting](../troubleshooting/index.md)
- [WWNs](../wwns/index.md)
