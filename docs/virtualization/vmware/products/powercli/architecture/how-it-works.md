---
tags:
  - architecture
  - powercli
  - vmware
description: "How VCF PowerCLI modules, connections, objects and tasks work."
---
# PowerCLI — How It Works

<div class="kb-summary">
How VCF PowerCLI modules, connections, objects and tasks work.

*Applies to: VCF PowerCLI 9.1*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
scr: "Your script"
con: "Connect-VIServer\nsave it in a variable"
cmd: "Command with -Server"
vc: "vCenter or ESXi"
obj: "Object\ncan go out of date"
tsk: "Task (-RunAsync)"
chk: "Wait-Task, then\ncheck the result"
scr -> con -> cmd -> vc
vc -> obj: "reads"
vc -> tsk: "changes"
tsk -> chk
```

## Module Structure

`VCF.PowerCLI` installs a group of modules. You can also install some separately:

| Module | Use |
|---|---|
| `VMware.VimAutomation.Core` | vSphere, including `Get-VM` and `Get-Datastore` |
| `VMware.VimAutomation.Vds` | Distributed switches and port groups |
| `VMware.VimAutomation.Storage` | vSAN and storage policies |
| `VMware.VimAutomation.Cloud` | VMware Cloud Director |
| `VMware.VimAutomation.Nsxt` | NSX |
| `VMware.VimAutomation.Srm` | VMware Live Site Recovery (formerly SRM) |
| `VMware.VimAutomation.Hcx` | VMware HCX |
| `VMware.VimAutomation.vROps` | VCF Operations |

The guide also lists `VMware.VimAutomation.HorizonView`. Check that a module is in your
installation before you use it. See [modules](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/vmware-vsphere-powercli-specific-concepts/vmware-powercli-modules.html).

```powershell
Get-Module -ListAvailable -Name VMware*, VCF* | Select-Object Name, Version
Get-Command -Name Get-Datastore | Select-Object Name, Source
```

## Connection Model

`Connect-VIServer` normally adds the connection to `$DefaultVIServers`. Commands without
`-Server` can then run on those connections, **even if there are several**. `-NotDefault`
stops that connection from being added. Use `-Server` in scripts either way. See
[default connections](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/vmware-vsphere-powercli-specific-concepts/managing-default-server-connections-with-powercli.html).

## Session Handling

Save the connection in a variable, and close only that one. Connections can end, so a
script needs to handle errors at **every step**. After an error, check what changed before
you try again. See [scheduled jobs](../security/authentication.md#scheduled-jobs-and-pipelines).

## API Objects

| Object | Good for |
|---|---|
| PowerCLI object, such as one from `Get-VM` | Everyday tasks |
| `Get-View` object | Details from the vSphere API |

Saved objects can be **out of date**, so get the object again before and after a change.
Methods on API objects can make changes, even when you're only troubleshooting.

## Tasks

`-RunAsync` starts a task and returns right away. Use `Wait-Task`, then check the result. See
[tasks](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/vmware-vsphere-powercli-specific-concepts/running-powercli-cmdlets-asynchronously.html).

## Credential Handling

Use a prompt or your vault. See
[saved passwords](../security/authentication.md#saved-passwords).

---

## See also

- [PowerCLI — Deploy](../../deploy/)
- [PowerCLI — Integrations](../integrations/)
