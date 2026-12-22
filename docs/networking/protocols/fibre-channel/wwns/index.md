---
tags:
  - networking
description: "World Wide Names in Fibre Channel: the difference between WWPN and WWNN, how to find them on Linux, Windows, ESXi and switches, and what changes them."
---
# WWNs — World Wide Names

<div class="kb-summary">
A WWN is the fixed 64-bit address of a Fibre Channel device. For zones and storage access, use the address of the port, the WWPN.

*Applies to: any Fibre Channel network*
</div>

---

## Two kinds

```d2
direction: right

n: "Card: WWNN\n20:00:00:10:9b:00:00:01" {
  p1: "Port 1: WWPN\n10:00:00:10:9b:00:00:01"
  p2: "Port 2: WWPN\n10:00:00:10:9b:00:00:02"
}
z: "Zones and\nstorage hosts"

n.p1 -> z: "use this"
n.p2 -> z: "use this"
```

| | WWPN | WWNN |
|---|---|---|
| **Belongs to** | One port | The whole card or storage system |
| **Use it for** | Zones and storage access | Only for information |

Some tools leave out the colons. `10:00:00:10:9b:00:00:01` and `100000109b000001` are the same port.

---

## Find the WWPN

```bash
# Linux
grep . /sys/class/fc_host/host*/port_name /sys/class/fc_host/host*/port_state

# ESXi
esxcli storage san fc list
```

```powershell
# Windows
Get-InitiatorPort | Where-Object ConnectionType -eq "Fibre Channel" |
  Select-Object NodeAddress, PortAddress
```

```text
# Brocade: where is this port?
nodefind 10:00:00:10:9b:00:00:01

! Cisco MDS
show flogi database
show fcns database
```

**Which port is in which fabric?** Look at the switch, not only at the label on the cable. Compare the WWPN in the name server of fabric A and fabric B.

---

## When does a WWPN change?

| Change | What happens |
|---|---|
| New HBA | New WWPN. Change zones and storage access **before** you start the server |
| Blade server with a profile | The address belongs to the profile and moves with it |
| Virtual machine with its own port (NPIV) | It has its own WWPNs, often two for live migration. Zone both |
| New cable or switch port | No change |

---

## Good practice

- Give every WWPN a clear name in the switch, such as `esx01_hba1`. Brocade calls this an alias, and Cisco a device alias.
- Copy and paste addresses. Don't type them.
- When a server is retired, remove its names, zones and storage access.

---

## See also

- [Zoning](../zoning/index.md)
- [Fabric Login](../fabric-login/index.md)
