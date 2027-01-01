---
description: "VCF 9.0 scripts: sos, SDDC Manager API tokens, VCF PowerCLI, credential handling and safe failure handling, from Broadcom's documentation."
tags:
  - operations
  - vcf
  - vmware
---
# VCF — Scripts

<div class="kb-summary">
Guidance for scripting VCF 9.0: use the documented sos options and the SDDC Manager API with bearer tokens, use VCF PowerCLI for vSphere tasks, never put passwords in commands, and treat failures as unknown.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Earlier versions of this page used basic authentication and API paths that don't exist; they've been
removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Token from\nPOST /v1/tokens"
n_b: "Documented API\ncalls"
n_c: "Check result;\nfailure = UNKNOWN"
n_a -> n_b
n_b -> n_c
```

## Guidance

- For health reports, script `./sos --health-check --short` on SDDC Manager and keep the output.
- For the SDDC Manager API, get a token with `POST /v1/tokens` and send it as a Bearer token; check each path in
  Broadcom's API reference for your version.
- Use VCF PowerCLI for vSphere tasks; Broadcom documents it for VCF administration.
- Read credentials from a vault or prompt; never put them in scripts or command lines.
- Treat errors and empty output as UNKNOWN, not healthy.

---

## See also

- [VCF Operations — CLI Reference](../cli-reference/)
- [VCF — Procedures](../procedures/)
