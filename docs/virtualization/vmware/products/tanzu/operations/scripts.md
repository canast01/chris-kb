---
description: "vSphere Supervisor scripts: documented kubectl commands, cluster YAML in version control, credential handling and safe failure handling, from Broadcom's documentation."
tags:
  - operations
  - tanzu
  - vmware

---
# Tanzu — Scripts

<div class="kb-summary">
Guidance for scripting vSphere Supervisor: script documented kubectl commands, keep cluster specs in version control as v1beta1 Cluster YAML, never put passwords in commands, and treat empty or failed output as unknown.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system. Earlier versions of this page used flags and objects that aren't in Broadcom's documents; they've been
removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Documented kubectl\ncommands"
n_b: "-o json"
n_c: "Check result;\nfailure = UNKNOWN"
n_a -> n_b
n_b -> n_c
```

## Guidance

- Script the commands in the [CLI Reference](cli-reference.md); add `-o json` and parse the output instead of columns.
- Keep cluster definitions as v1beta1 Cluster YAML in version control and apply them with `kubectl apply -f`.
- Let `kubectl vsphere login` prompt for the password, or use a credential vault; never put it in a script.
- Treat errors and empty output as UNKNOWN, not healthy.

---

## See also

- [Tanzu — CLI Reference](../cli-reference/)
- [Tanzu — Procedures](../procedures/)
