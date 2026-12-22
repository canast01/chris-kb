---
tags:
  - azure
  - compute
description: "Azure VM images: find a marketplace image, build your own in a Compute Gallery, generalized or specialized, versions and replication, and safe clean-up."
---
# VM Images

<div class="kb-summary">
An image is a template for new servers. With your own, every new server starts with your settings, updates and programs.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

m: "Image from\nMicrosoft"
b: "Build VM:\nupdates, settings"
g: "Compute Gallery\nversion 1.4.0"
v: "New servers"

m -> b -> g -> v
g -> m: "again every month"
```

## Images from the marketplace

```bash
az vm image list --offer 0001-com-ubuntu-server --publisher Canonical --all --output table
az vm image list-skus --location <region> --publisher MicrosoftWindowsServer --offer WindowsServer --output table
az vm image show --location <region> --urn Canonical:ubuntu-24_04-lts:server:latest
```

An address has four parts: `publisher:offer:sku:version`. `latest` is convenient for tests. In production, write down the exact version, so that all servers are the same.

Look at the **publisher**. Everybody can offer images, also with a familiar name. For images from third parties you must accept terms, and they can cost extra.

## Your own image

Use an **Azure Compute Gallery**. The older "managed images" don't support Trusted Launch, ARM and other new functions.

**Generalized or specialized?**

| | Generalized | Specialized |
|---|---|---|
| Computer name, users | Removed. Each new VM gets its own | Stay as they are |
| For | Templates for many servers | A copy of one server |
| The build VM afterwards | Can't be used any more | Still works |

### 1. Create the gallery and the definition

```bash
az sig create --resource-group <rg> --gallery-name <gallery>
az sig image-definition create --resource-group <rg> --gallery-name <gallery> \
  --gallery-image-definition ubuntu-web --publisher <company> --offer ubuntu --sku web-2404 \
  --os-type Linux --os-state Generalized --hyper-v-generation V2 --features SecurityType=TrustedLaunch
```

### 2. Prepare the build VM

Take a new VM only for this purpose. **Never generalize a server that you still need.** Install updates and programs. Remove keys, passwords, logs and the shell history.

```bash
# Linux, inside the VM. Removes the last created user too
sudo waagent -deprovision+user -force
```

```powershell
# Windows, inside the VM. It shuts down afterwards
& "$env:SystemRoot\System32\Sysprep\sysprep.exe" /generalize /oobe /mode:vm /shutdown
```

### 3. Create the version

```bash
az vm deallocate --resource-group <rg> --name <build-vm>
az vm generalize --resource-group <rg> --name <build-vm>
az sig image-version create --resource-group <rg> --gallery-name <gallery> \
  --gallery-image-definition ubuntu-web --gallery-image-version 1.4.0 \
  --virtual-machine <build-vm-id> --target-regions "westeurope=2=standard_zrs" "northeurope=1" \
  --exclude-from-latest true
```

With `--exclude-from-latest true`, nobody gets the new version by accident. Test it first, and then allow it:

```bash
az sig image-version update --resource-group <rg> --gallery-name <gallery> \
  --gallery-image-definition ubuntu-web --gallery-image-version 1.4.0 \
  --set publishingProfile.excludeFromLatest=false
```

### 4. Use it

```bash
az vm create --resource-group <rg> --name <vm> --image <image-definition-id> \
  --security-type TrustedLaunch --vnet-name <vnet> --subnet <subnet> --nsg "" --public-ip-address "" \
  --admin-username <name> --ssh-key-values ~/.ssh/id_ed25519.pub
```

The ID of the definition means the newest version. The ID of a version means exactly that one. For a specialized image, add `--specialized`.

## Every month

- Build a new version with the newest updates. Better with a tool than by hand: [Azure VM Image Builder](https://learn.microsoft.com/azure/virtual-machines/image-builder-overview) or Packer.
- Is the operating system still supported?
- Mark old versions with an end date. It's **only information**; the image still works afterwards.
- Before you delete a version: does a scale set or a Terraform file still use it? Existing VMs don't need it, but a scale set can't create new ones without it.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| New VM doesn't finish starting | `generalized` was chosen, but the VM wasn't prepared | Repeat step 2 |
| Two servers with the same name | Specialized image | Rename, or use a generalized one |
| Image isn't available in the region | Not replicated | Add the region |
| "Security type" doesn't match | Definition without Trusted Launch | New definition |
| Sysprep fails | A Store app was installed for one user only | `C:\Windows\System32\Sysprep\Panther\setupact.log` |

## Sources

- [Compute Gallery](https://learn.microsoft.com/azure/virtual-machines/shared-image-galleries)
- [Create definition and version](https://learn.microsoft.com/azure/virtual-machines/image-version)
- [Generalize a VM](https://learn.microsoft.com/azure/virtual-machines/generalize)

## See also

- [VM Scale Sets](../vm-scale-sets/index.md)
- [Virtual Machines](../virtual-machines/index.md)
