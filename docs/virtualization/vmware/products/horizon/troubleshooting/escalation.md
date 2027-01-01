---
description: "Horizon 8 escalation: knowledge base, log bundles, support requests on Omnissa Customer Connect and large file uploads, from Omnissa's documentation."
tags:
  - horizon
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Horizon — Escalation

<div class="kb-summary">
Escalating Omnissa Horizon 8 problems: check Omnissa's knowledge base, collect a log bundle at the right log level, record versions and what changed, then file a support request on the Omnissa Customer Connect portal and attach the bundle.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Search\nkb.omnissa.com"
n_b: "Log bundle"
n_c: "Support request\n(Customer Connect)"
n_d: "Attach files"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Gather

- Horizon version and build of every Connection Server, and agent and client versions
- When the problem started and what changed
- A log bundle from [Diagnostics](diagnostics.md), taken after reproducing at the right log level
- Health status from Monitor > Infrastructure

## File the Request

1. Search the Omnissa knowledge base (kb.omnissa.com) first.
2. File a support request on the Omnissa Customer Connect portal and attach the bundle.
3. To add files later, open **Support Request History**, find the request and attach them. For files of 10 MB or
   more, ask Omnissa support for upload instructions.

## Don't

- Don't edit the Horizon LDAP (AD LDS) directly unless Omnissa support asks you to.
- Don't stop Connection Server component services one by one; stop only the Connection Server service.

---

## See also

- [Horizon — Diagnostics](../diagnostics/)
- [Horizon — Common Issues](../common-issues/)
