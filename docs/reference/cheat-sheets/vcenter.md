---
tags:
  - reference
  - vmware
  - vcenter
description: "Commands on the vCenter appliance, and PowerCLI and govc commands to look at the inventory."
---
# vCenter Cheat Sheet

<div class="kb-summary">
Commands for the vCenter appliance, and commands to look at the inventory from your own computer.

*Applies to: VMware vCenter 8.0, PowerCLI 13, govc*
</div>

## On the appliance

Sign in over SSH as root and type `shell`.

| Command | What it does |
|---|---|
| `service-control --status --all` | Shows all services |
| `service-control --status vmware-vpxd` | Shows the main vCenter service |
| `df -h` | Shows free disk space |
| `chage -l root` | Shows when the root password ends |
| `/usr/lib/vmware-vmafd/bin/vecs-cli entry list --store MACHINE_SSL_CERT --text` | Shows the web certificate and its end date |
| `service-control --stop --all` then `service-control --start --all` | Restarts all services. **vCenter is away for several minutes.** VMs keep running |

| Log | Use |
|---|---|
| `/var/log/vmware/vpxd/vpxd.log` | Main vCenter service |
| `/var/log/vmware/sso/` | Sign-in |
| `/var/log/vmware/applmgmt/` | Appliance and backup |

## PowerCLI

```powershell
$conn = Connect-VIServer -Server vcenter.example.com -Credential (Get-Credential)

Get-Cluster -Server $conn | Select-Object Name, HAEnabled, DrsEnabled
Get-VMHost -Server $conn | Select-Object Name, ConnectionState, Version, Build
Get-Datastore -Server $conn | Sort-Object FreeSpaceGB | Select-Object Name, FreeSpaceGB, CapacityGB
Get-VM -Server $conn | Get-Snapshot | Select-Object VM, Name, Created, SizeGB
Get-VIEvent -Server $conn -MaxSamples 100 | Select-Object CreatedTime, UserName, FullFormattedMessage

Disconnect-VIServer -Server $conn -Confirm:$false
```

These commands only read. More are in the [PowerCLI cheat sheet](powercli.md).

## govc

`govc` is a small command-line tool from the [govmomi project](https://github.com/vmware/govmomi/tree/main/govc).

```bash
export GOVC_URL=vcenter.example.com
export GOVC_USERNAME=reader@vsphere.local
read -rs GOVC_PASSWORD && export GOVC_PASSWORD   # type the password, nothing is shown
export GOVC_TLS_CA_CERTS=/path/to/ca.pem         # the certificate authority that signed vCenter's certificate

govc about
govc find / -type h          # hosts (m = VMs, s = datastores)
govc vm.info -r app01
govc snapshot.tree -vm app01
govc datastore.info
govc events
```

## See also

- [Command reference](../../virtualization/vmware/products/vcenter/operations/cli-reference.md)
- [Procedures](../../virtualization/vmware/products/vcenter/operations/procedures.md)
- [Health checks](../../virtualization/vmware/products/vcenter/operations/health-checks.md)
