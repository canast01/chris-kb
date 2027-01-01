---
description: "Deploying Aria Suite Lifecycle 8.18: Easy Installer ISO, installer options, admin@local sign-in and first configuration, from Broadcom's documentation."
tags:
  - aria-lcm
  - deployment
  - vmware
search:
  boost: 1.5

---
# Aria Suite Lifecycle — Deploy

<div class="kb-summary">
Deploying VMware Aria Suite Lifecycle 8.18 with Broadcom's Easy Installer, either Lifecycle alone or together with Aria Automation and VMware Identity Manager, then signing in as admin@local and adding a data center.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system.

- Download the Easy Installer from the Broadcom Support Portal (VMware Aria Universal, 8.x downloads).
- Size the appliance (2 vCPU, 6 GB, 78 GB thick) and reserve its IP address and DNS name.
- Open the [required ports](../architecture/ports.md).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Mount\nvra-lcm-installer.iso"
n_b: "Run vrlcm-ui-installer\n(win32, lin64 or mac)"
n_c: "Deploy Lifecycle\n(+ Automation, vIDM)"
n_d: "Sign in as\nadmin@local"
n_e: "Add data center\n(vCenter)"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Steps

1. Mount `vra-lcm-installer.iso` and open `vrlcm-ui-installer`, then the folder for your operating system.
2. Choose the installer: Lifecycle only, or Lifecycle with Aria Automation and VMware Identity Manager.
3. Give the vCenter, network, password and product details the wizard asks for, and run it.
4. Sign in to `https://<lifecycle-host>` as **admin@local**.
5. In Lifecycle Operations, add a data center and associate its vCenter, then create or import environments.

## Verify

- The My Services dashboard opens, and the data center's vCenter validates

---

## See also

- [Aria Suite Lifecycle — How It Works](../architecture/how-it-works/)
- [Aria Suite Lifecycle — Health Checks](../operations/health-checks/)
- [Aria Suite Lifecycle — Common Issues](../troubleshooting/common-issues/)
