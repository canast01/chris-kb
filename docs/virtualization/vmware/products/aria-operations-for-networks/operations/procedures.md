---
description: "Aria Operations for Networks 6.14 procedures: data sources, collectors, services, certificates and passwords, from Broadcom's documentation."
tags:
  - aria-networks
  - operations
  - vmware

---
# Aria Operations for Networks — Procedures

<div class="kb-summary">
Procedures for Aria Operations for Networks 6.14 from Broadcom's guide: add, edit, migrate and delete data sources, add a collector with a shared secret, restart services with the CLI, apply a custom UI certificate, and change the consoleuser password.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system. Earlier versions of this page edited nginx files and used scripts that aren't documented; they've been
removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Settings > Accounts\nand Data Sources"
n_b: "Add, edit,\nmigrate, delete"
n_c: "consoleuser CLI"
n_d: "services, custom-cert,\nmodify-password"
n_a -> n_b
n_c -> n_d
```

**Add a data source**

**Settings > Accounts and Data Sources > Add Source**, pick the type, the collector and the credentials. Bulk add
and bulk edit are also available, or the Python SDK.

**Migrate data sources to another collector**

Use the migrate option on the data source page (see the guide's Migrate Data Sources to a Different Collector).

**Delete a data source**

**Settings > Accounts and Data Sources**, the Delete Data Source icon, then **Yes**.

**Add a collector**

**Settings > Infrastructure and Support > Overview and Updates > Add Collector VM**, copy the shared secret, deploy
the collector OVA with it.

**Restart services**

In the CLI: `services restart nginx`, or `services {start|stop|restart} {all|launcher-service|nginx|ntp}`.

**Custom UI certificate**

`custom-cert copy` (copies the files over scp), then `custom-cert apply`; `custom-cert display` shows it.

**Change a CLI password**

`modify-password` in the CLI.

## Verify

- `show-service-status` shows all services running afterwards

---

## See also

- [vRNI Health Checks](../health-checks/)
- [vRNI Common Issues](../../troubleshooting/common-issues/)
- [vRNI CLI Reference](../cli-reference/)
