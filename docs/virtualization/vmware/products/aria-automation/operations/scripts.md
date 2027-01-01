---
description: "Aria Automation scripts: APIs, source control, credential handling and safe shell checks, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - operations
  - vmware
---
# Aria Automation — Scripts

<div class="kb-summary">
Guidance for scripting VMware Aria Automation: use its REST APIs as documented for your version, keep cloud templates and pipelines in source control, keep credentials out of scripts, and run shell checks with commands from Broadcom's guide only.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page used vracli subcommands that don't exist; they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "API calls\n(documented)"
n_b: "Templates and\npipelines in Git"
n_c: "Shell checks:\nvracli status, kubectl"
n_a -> n_b
n_b -> n_c
```

## Guidance

- Use the API documentation for your version; don't guess endpoint paths.
- Keep cloud templates and pipelines in source control; Assembler and Pipelines integrate with Git.
- For appliance checks, script only documented commands such as `vracli status` and
  `kubectl get pods --all-namespaces`.
- Read credentials from a vault or prompt, never from the script or command line.
- Treat errors, timeouts and empty results as UNKNOWN, not healthy.

---

## See also

- [Aria Automation — CLI Reference](../cli-reference/)
- [Aria Automation — Operational Procedures](../procedures/)
