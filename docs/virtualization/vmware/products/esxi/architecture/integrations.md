---
tags:
  - architecture
  - esxi
  - vmware
description: "How ESXi works with storage arrays, network switches, backup tools, log servers and monitoring."
---
# ESXi — Integrations

<div class="kb-summary">
How ESXi works together with storage, switches, backup, log servers and monitoring.

*Applies to: ESX 9.x (VCF/VVF 9) and ESXi 8.0 U3 (support ends 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

e: "ESXi host"
s: "Storage array"
n: "Network switches"
b: "Backup tool"
l: "Log server"
e -> s: "FC, iSCSI,\nNFS, NVMe"
e -> n
b -> e: "reads disks"
e -> l: "logs"
```

## Storage

| Type | Good to know |
|---|---|
| Fibre Channel | Zones on the switch, then rescan the host |
| iSCSI | Two VMkernel adapters. Bind them only if everything is in **one** subnet: [iSCSI](../operations/storage.md#set-up-software-iscsi) |
| NFS | The export must allow the address of the VMkernel adapter |
| NVMe over FC or TCP | Host and array must support it. Commands start with `esxcli nvme` |

With **VAAI**, the array does work such as copying and zeroing by itself. See if it's active:

```bash
esxcli storage core device vaai status get -d <device>
```

`ATS`, `Clone`, `Zero` and `Delete` should say `supported`.

## Network

| VMkernel adapter for | Own VLAN? |
|---|---|
| Management | Yes |
| vMotion | Yes |
| vSAN | Yes |
| iSCSI or NFS | Yes |

- Use a distributed switch if you have more than a few hosts. You set it up once in vCenter
- **LACP** needs settings on the distributed switch **and** on the physical switch. In most cases you don't need it: *Route based on physical NIC load* is simpler
- To see which switch port a card is plugged into, turn on **LLDP** on the distributed switch. Look at *host → Configure → Physical adapters*

## Backup

Backup tools such as Veeam take a snapshot, read the disks, and delete the snapshot. After the first time, **Changed Block Tracking** tells them which blocks are new.

How the backup server reads the disks:

| Way | How | Good for |
|---|---|---|
| HotAdd | A proxy machine attaches the disks | Most sites. The proxy must run on a host that **sees the datastore**. It doesn't have to be the same host |
| Network (NBD) | Through the host's management network, port 902 | Simple, always works, slower |
| Direct from storage | The proxy reads from the array | Large amounts of data |

Is Changed Block Tracking on?

```powershell
Get-VM -Name '<vm>' | Select-Object Name, @{N='CBT'; E={$_.ExtensionData.Config.ChangeTrackingEnabled}}
```

## Logs

Send them to a central server. Otherwise they may be gone after a crash:

```bash
esxcli system syslog config set --loghost='ssl://<log_server>:1514'
esxcli system syslog reload
esxcli network firewall ruleset set --ruleset-id=syslog --enabled=true
esxcli system syslog mark --message="log test"
```

Then look for the test message on the log server. `ssl://` encrypts, and needs a certificate that the host trusts. `tcp://<log_server>:514` sends plain text.

## Monitoring

- **VCF Operations** (once Aria Operations) reads all hosts through vCenter. You don't add them one by one
- **Hardware:** watch it through the management board of the server, such as iDRAC or iLO. The old CIM service was removed in 9.0
- **SNMP:** use version 3. In versions 1 and 2, the password travels as plain text. Never leave it at `public`

```bash
esxcli system snmp get
```

## See also

- [ESXi — How It Works](how-it-works.md)
- [ESXi — Ports](ports.md)
- [Send logs to a central server](../operations/host-settings.md#send-logs-to-a-server)
