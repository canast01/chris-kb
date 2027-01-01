---
tags:
  - reference
  - vmware
  - aria
description: "Logs, API addresses and the few shell commands of Aria Suite Lifecycle."
---
# Aria Suite Lifecycle Cheat Sheet

<div class="kb-summary">
Where to find logs and the API of Aria Suite Lifecycle. Installs, upgrades and certificates are in the web interface.

*Applies to: VMware Aria Suite Lifecycle 8.18*
</div>

## Where to click

| Task | Where |
|---|---|
| Installs, upgrades, power on and off | **Lifecycle Operations > Environments** |
| Running and failed requests | **Lifecycle Operations > Requests** |
| Passwords, certificates and licences | **Locker** |

## Logs

| Command | What it shows |
|---|---|
| `tail -f /var/log/vrlcm/vmware_vrlcm.log` | Main log, live |
| `less /var/log/vrlcm/vrlcm-server.log` | Log of the engine |
| `less /var/log/vrlcm/vrlcm-xserver.log` | Log of the service layer |

## API

| Address | Use |
|---|---|
| `https://<host>/api/swagger-ui/` | All calls, with a form to try them |
| `GET /lcm/lcops/api/v2/environments` | Lists environments |
| `GET /lcm/request/api/v2/requests/<id>` | Shows one request |

!!! warning "Before an upgrade"
    Take a snapshot of the Lifecycle appliance and of the product you upgrade. A failed request can often be tried again from **Requests**: read the error first.

## See also

- [Command reference](../../virtualization/vmware/products/aria-suite-lifecycle/operations/cli-reference.md)
- [Procedures](../../virtualization/vmware/products/aria-suite-lifecycle/operations/procedures.md)
- [Health checks](../../virtualization/vmware/products/aria-suite-lifecycle/operations/health-checks.md)
