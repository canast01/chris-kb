---
tags:
  - troubleshooting
  - dell-aiops
  - dell
  - known-issues
description: "Known issues for Dell AIOps (formerly CloudIQ): connectivity, data and alert behaviour."
---
# Dell AIOps — Known Issues and Error Codes

<div class="kb-summary">
Known issues for Dell AIOps (formerly CloudIQ): connectivity, data and alert behaviour.

*Applies to: Dell AIOps / CloudIQ AIOps*
</div>
![Dell AIOps — Known Issues and Error Codes](../../../../../assets/storage-dell-dell-aiops-troubleshooting-known-issues.svg)

## Before you begin

- Dell AIOps is the new name of CloudIQ: the same SaaS product, not a layer on top of it.
- Data comes through secure connect gateway, or the Dell AIOps Collector for VMware and switches.

Source: Dell white paper "Dell AIOps: A Detailed Review" (H15691) and the Collector Security Configuration Guide.

## Connectivity and data

| Symptom | Cause | Fix |
|---|---|---|
| System has a gray health score | Connectivity problem | Check the system's secure connect gateway connectivity |
| VMware or switch data missing after setup | Data takes time to arrive | Allow up to 24 hours after the Collector is set up, then check the Collectors section |
| Alerts from PowerVault or Connectrix missing | Not supported yet | Use the system's own tools |
| Some health categories show a dash | Category not supported for that product (for example PowerEdge and PowerSwitch only support Components) | None needed |
| Alert won't clear in Dell AIOps | Alerts clear only on the system | Clear it on the system |

See also [CloudIQ known issues](../../../cloudiq/troubleshooting/known-issues/).

---

## See also

- [Dell CloudIQ — Known Issues](../../cloudiq/troubleshooting/known-issues.md)
