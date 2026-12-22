---
tags:
  - azure
  - compute
description: "Azure compute: when to use a VM, a scale set or something else, what one VM, zones and scale sets guarantee, and links to all compute pages."
---
# Azure Compute

<div class="kb-summary">
Servers in Azure: create them, keep them running if a data center fails, update them, and help yourself when one doesn't start.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

lb: "Load balancer"
z1: "Zone 1" {
  a: "VM"
}
z2: "Zone 2" {
  b: "VM"
}
z3: "Zone 3" {
  c: "VM"
}

lb -> z1.a
lb -> z2.b
lb -> z3.c
```

## Which one?

| You need | Use |
|---|---|
| One server, for example for bought software | [Virtual machine](virtual-machines/index.md) |
| Several equal servers, more or fewer as needed | [Scale set](vm-scale-sets/index.md) |
| A website or an API without looking after a server | App Service or Container Apps |
| Containers with Kubernetes | [AKS](../cli-reference/aks/index.md) |

## What Azure promises

| Setup | Availability of the VMs | Protects from |
|---|---|---|
| One VM with Premium SSD | 99.9% | A broken disk |
| Two or more in an availability set | 99.95% | Also a broken rack |
| Two or more in different zones | 99.99% | Also the loss of a data center |

The promise is about the VM, not about your application. And it only means money back, not that nothing fails. Read the present [agreement](https://www.microsoft.com/licensing/docs/view/Service-Level-Agreements-SLA-for-Online-Services).

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="virtual-machines/">
  <strong>Virtual Machines</strong>
  <span>Create, resize, stop, connect safely</span>
</a>

<a class="kb-card" href="vm-scale-sets/">
  <strong>VM Scale Sets</strong>
  <span>Many equal servers, repair and scale by themselves</span>
</a>

<a class="kb-card" href="availability-zones/">
  <strong>Availability Zones</strong>
  <span>Survive the loss of a data center</span>
</a>

<a class="kb-card" href="availability-sets/">
  <strong>Availability Sets</strong>
  <span>The older way, for regions without zones</span>
</a>

<a class="kb-card" href="images/">
  <strong>VM Images</strong>
  <span>Build your own template for new servers</span>
</a>

<a class="kb-card" href="extensions/">
  <strong>VM Extensions</strong>
  <span>Small programs that Azure puts into a VM</span>
</a>

<a class="kb-card" href="patching/">
  <strong>Patching</strong>
  <span>Updates on a schedule</span>
</a>

<a class="kb-card" href="boot-diagnostics/">
  <strong>Boot Diagnostics</strong>
  <span>See the screen of a VM that doesn't start</span>
</a>

<a class="kb-card" href="serial-console/">
  <strong>Serial Console</strong>
  <span>Sign in when the network is broken</span>
</a>

</div>

## Sources

- [Choose a compute service](https://learn.microsoft.com/azure/architecture/guide/technology-choices/compute-decision-tree)
- [Availability options for VMs](https://learn.microsoft.com/azure/virtual-machines/availability)

## See also

- [VM commands](../cli-reference/virtual-machines/index.md)
- [Managed Disks](../storage/managed-disks/index.md)
