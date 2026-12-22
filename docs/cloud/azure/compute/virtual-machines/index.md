---
tags:
  - azure
  - compute
description: "Azure virtual machines: create a safe VM without a public address, read size names, resize, stop without paying, and what to do when a VM is not reachable."
---
# Virtual Machines

<div class="kb-summary">
A VM is a server in Azure. You choose the size, and you look after the operating system, the updates and the backup yourself.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

you: "Administrator"
b: "Bastion"
vm: "VM" {
  os: "System disk"
  d: "Data disk"
}
nat: "NAT gateway"
net: "Internet"

you -> b: "HTTPS"
b -> vm: "SSH or RDP"
vm -> nat -> net: "updates"
```

## Create a safe VM

```bash
az vm create --resource-group <rg> --name <vm> --image Ubuntu2404 --size Standard_D2s_v5 --zone 1 \
  --vnet-name <vnet> --subnet <subnet> --nsg "" --public-ip-address "" \
  --admin-username <name> --ssh-key-values ~/.ssh/id_ed25519.pub \
  --assign-identity --os-disk-delete-option Detach --data-disk-delete-option Detach
```

- `--public-ip-address ""`: no address on the internet. Connect with [Bastion](https://learn.microsoft.com/azure/bastion/bastion-overview) or VPN.
- `--nsg ""`: the rules of the subnet apply. Check that the subnet has some.
- `--assign-identity`: the server can sign in to Azure without a password.
- `Detach`: if somebody deletes the VM, its disks stay.
- **The way out to the internet:** in new networks, a VM without a public address reaches the internet only through a NAT gateway, firewall or load balancer. Without one, updates fail.

New VMs get **Trusted Launch** (Secure Boot and virtual TPM) if size and image support it. Leave it on.

## Read a size name

`Standard_D4ads_v5` means:

| Part | Meaning |
|---|---|
| `D` | Family. B = cheap with credits, D = general, E = much memory, F = much CPU, L = fast local disk, N = graphics card |
| `4` | Number of virtual CPUs |
| `a` | AMD. `p` = ARM. Neither = Intel |
| `d` | Has a temporary local disk |
| `s` | Can use Premium disks |
| `v5` | Generation |

The **temporary disk** (`/mnt` or `D:`) is empty after a stop. Never store anything important there.

## Change the size

```bash
az vm list-vm-resize-options --resource-group <rg> --name <vm> --output table
az vm resize --resource-group <rg> --name <vm> --size Standard_D4s_v5
```

The VM **restarts**. If the size isn't in the list, stop the VM with `deallocate` first; then more are possible. **Windows** can't change between sizes with and without a temporary disk (`d` in the name). Linux can, but check `/etc/fstab` first.

## Stop and pay nothing

| How | State | You pay for the server |
|---|---|---|
| Shut down inside the system | Stopped | **Yes** |
| `az vm stop` | Stopped | **Yes** |
| `az vm deallocate`, or **Stop** in the portal | Stopped (deallocated) | No |

Disks and fixed IP addresses cost money in all cases. After `deallocate` there's no guarantee that Azure has room for the VM when you start it. If you need that, use a capacity reservation.

```bash
az vm list --show-details --query "[?powerState=='VM stopped'].{name:name, group:resourceGroup}" --output table
```

This shows servers that are off but still cost money.

## Run a command without a connection

```bash
az vm run-command invoke --resource-group <rg> --name <vm> --command-id RunShellScript --scripts "systemctl --failed; df -h"
```

It runs as **root or SYSTEM**. Whoever has the role "Virtual Machine Contributor" can do that. So treat this role like an administrator account of the server.

## Not reachable?

1. Is it running? `az vm get-instance-view`.
2. Is something wrong in Azure? **Help** → **Resource health**.
3. What's on the screen? [Boot Diagnostics](../boot-diagnostics/index.md).
4. Is the network open? [Network Watcher](../../networking/network-watcher/index.md).
5. Sign in with the [Serial Console](../serial-console/index.md).
6. **Help** → **Redeploy** moves the VM to other hardware. The temporary disk is lost.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| `SkuNotAvailable`, `ZonalAllocationFailed` | Azure has no room for this size | Another size, zone or region |
| `QuotaExceeded` | Limit of your subscription | `az vm list-usage --location <region>`, then ask for more |
| Updates fail, no internet | No way out | NAT gateway |
| Slow after some hours, B size | Credits are used up | D size |
| VM was restarted at night | Maintenance or broken hardware | Activity log and Resource health |

## Sources

- [Size names](https://learn.microsoft.com/azure/virtual-machines/vm-naming-conventions)
- [States and billing](https://learn.microsoft.com/azure/virtual-machines/states-billing)
- [Trusted Launch](https://learn.microsoft.com/azure/virtual-machines/trusted-launch)
- [Way out to the internet](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access)

## See also

- [VM commands](../../cli-reference/virtual-machines/index.md)
- [Patching](../patching/index.md)
