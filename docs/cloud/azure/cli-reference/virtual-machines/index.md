---
tags:
  - azure
  - cli
  - compute
description: "Azure CLI commands for virtual machines: status, start, deallocate, resize, run-command, boot log and creating a VM without a public address."
---
# Azure CLI — Virtual Machines

<div class="kb-summary">
Look at VMs, start and stop them, change the size, and run a command without a network connection. Stop and deallocate are different: only one of them stops the costs.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

r: "Running\n(you pay)"
s: "Stopped\n(you still pay)"
d: "Deallocated\n(only disks cost)"

r -> s: "az vm stop, or\nshutdown inside the VM"
r -> d: "az vm deallocate"
s -> d: "az vm deallocate"
d -> r: "az vm start"
```

## Look

```bash
# All VMs with their state and addresses
az vm list --show-details --query "[].{name:name, group:resourceGroup, state:powerState, size:hardwareProfile.vmSize, ip:privateIps}" --output table

# One VM: state, agent, extensions
az vm get-instance-view --resource-group <rg> --name <vm> \
  --query "{state:instanceView.statuses[-1].displayStatus, agent:instanceView.vmAgent.statuses[0].displayStatus}"
```

VMs that are stopped but still cost money:

```bash
az vm list --show-details --query "[?powerState=='VM stopped'].{name:name, group:resourceGroup}" --output table
```

## Start and stop

| Task | Command | Attention |
|---|---|---|
| Start | `az vm start -g <rg> -n <vm>` | Can fail if Azure has no space for this size |
| Restart | `az vm restart -g <rg> -n <vm>` | Users lose the connection |
| Stop and stop paying | `az vm deallocate -g <rg> -n <vm>` | The temporary disk is emptied, a dynamic public address is lost |
| Power off | `az vm stop -g <rg> -n <vm>` | You **still pay** |
| Move to another server | `az vm redeploy -g <rg> -n <vm>` | Helps if the VM can't be reached. The temporary disk is emptied |

## Change the size

```bash
# Which sizes are possible for this VM right now?
az vm list-vm-resize-options --resource-group <rg> --name <vm> --output table

az vm resize --resource-group <rg> --name <vm> --size Standard_D4s_v5
```

A resize **restarts** the VM. If the new size isn't in the list, deallocate the VM first. Then there are often more choices. Check that the new size also has a temporary disk if the old one had one, and enough data disks.

## Run a command without a connection

This works through the agent, also when SSH or RDP is closed:

```bash
az vm run-command invoke --resource-group <rg> --name <vm> \
  --command-id RunShellScript --scripts "df -h; systemctl --failed"

az vm run-command invoke --resource-group <rg> --name <vm> \
  --command-id RunPowerShellScript --scripts "Get-Service | Where-Object Status -ne Running | Select-Object -First 20"
```

It runs as root or SYSTEM. So the right to use it is as strong as the administrator password. You see only the end of long output.

## When a VM doesn't start

```bash
az vm boot-diagnostics get-boot-log --resource-group <rg> --name <vm>
az vm repair --help       # extension: attaches a copy of the disk to a repair VM
```

See [Boot diagnostics](../../compute/boot-diagnostics/index.md) and [Serial console](../../compute/serial-console/index.md).

## Create a VM

```bash
az vm image list --publisher Canonical --offer ubuntu-24_04-lts --sku server --all --output table

az vm create --resource-group <rg> --name vm-shop-01 \
  --image Ubuntu2404 --size Standard_D2s_v5 --zone 1 \
  --vnet-name <vnet> --subnet <subnet> \
  --public-ip-address "" --nsg "" \
  --assign-identity --admin-username azureuser \
  --ssh-key-values ~/.ssh/id_ed25519.pub
```

- `--public-ip-address ""` means no public address. Use Azure Bastion or a VPN to reach it.
- `--nsg ""` means no own firewall for the VM. The one of the subnet has to protect it.
- Without a public address, the VM needs a [way to the internet](../networking/index.md#new-networks-have-no-internet-access) for updates.

**Don't** open port 22 or 3389 to the whole internet with `az vm open-port`. Attackers find it within minutes.

## Sources

- [States and billing](https://learn.microsoft.com/azure/virtual-machines/states-billing)
- [Resize a VM](https://learn.microsoft.com/azure/virtual-machines/sizes/resize-vm)
- [Run Command](https://learn.microsoft.com/azure/virtual-machines/run-command-overview)

## See also

- [Disks & Snapshots](../disks/index.md)
- [Azure Compute](../../compute/index.md)
