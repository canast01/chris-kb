---
tags:
  - aria-operations
  - monitoring
description: "Top-10 Aria Operations (vROps) commands for alerts, metrics, policy management, and adapter status via REST API."
---
# Aria Operations Cheat Sheet

*Applies to: All products*

<div class="kb-summary">
Top-10 Aria Operations (vROps) commands for alerts, metrics, policy management, and adapter status via REST API.
</div>
![Aria Operations Cheat Sheet](../../assets/reference-cheat-sheets-aria-operations.svg)

## REST API (curl examples)


!!! danger "API commands that changed alerts and monitoring removed"
    The old block put passwords in commands and skipped the certificate check. It checked alerts and monitoring, but could also **dismiss an alert** and start a monitoring connection. If anyone used it, check the affected system, **every** dismissed alert and the connection. If a real password was used, tell the security team. If a secret may have been exposed, **contact the security team straight away and let them lead**. Keep the logs, and don't copy or share it. Deleting your copy doesn't make it safe again. **Dismissing an alert doesn't fix the problem.** Use the guide for your version, and check with the system's owner before you change anything. This is general safety guidance. It wasn't checked against a vendor guide.

## See also

- [Aria Operations Procedures](../../../virtualization/vmware/products/aria-operations/operations/procedures/)
- [Aria Operations Troubleshooting](../../../virtualization/vmware/products/aria-operations/troubleshooting/common-issues/)
