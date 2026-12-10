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

```mermaid
flowchart LR
    A["Search<br/>kb.omnissa.com"] --> B["Log bundle"] --> C["Support request<br/>(Customer Connect)"] --> D["Attach files"]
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
