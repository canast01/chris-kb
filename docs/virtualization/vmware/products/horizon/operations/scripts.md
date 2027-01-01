---
description: "Horizon 8 scripts: documented tools, scheduled exports, API documentation, credential handling and safe failure handling, from Omnissa's documentation."
tags:
  - horizon
  - operations
  - vmware

---
# Horizon — Scripts

<div class="kb-summary">
Guidance for scripting Omnissa Horizon 8: script documented command-line tools such as vdmadmin -H and vdmexport, use Omnissa's API documentation for your version for anything else, never put passwords on the command line, and treat failures as unknown.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. Earlier versions of this page used PowerShell cmdlets that aren't in Omnissa's documents (for example
for desktops and farm health); they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Documented tools\n(vdmadmin, vdmexport)"
n_b: "Output to file"
n_c: "Check result;\nfailure = UNKNOWN"
n_a -> n_b
n_b -> n_c
```

## Guidance

- For reports, script documented commands such as `vdmadmin -H -list -xml` and parse the XML.
- Horizon Console already schedules configuration backups; use `vdmexport` only for extra copies.
- For anything else, use the API or PowerCLI documentation Omnissa publishes for your Horizon version; don't guess
  cmdlet or endpoint names.
- Use `-b user@domain *` or a credential vault, never a password on the command line.
- Treat errors and empty output as UNKNOWN, not healthy.

---

## See also

- [Horizon — CLI Reference](../cli-reference/)
- [Horizon — Procedures](../procedures/)
