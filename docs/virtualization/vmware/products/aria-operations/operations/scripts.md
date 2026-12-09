---
description: "Aria Operations scripts: suite-api token authentication, API reference, credential handling and safe failure handling, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware
---
# Aria Operations — Scripts

<div class="kb-summary">
Guidance for scripting against VMware Aria Operations: token authentication on /suite-api, the API reference in the product, keeping credentials out of scripts, and releasing tokens when done.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page had scripts built on API paths we couldn't find in Broadcom's guide; they've
been removed.

```mermaid
flowchart LR
    A["POST /suite-api/api/<br/>auth/token/acquire"] --> B["Calls with<br/>OpsToken header"] --> C["POST .../auth/<br/>token/release"]
```

## Guidance

- Get a token from `POST /suite-api/api/auth/token/acquire` with user name, password and authentication source in the
  body. Send `Authorization: OpsToken <token>` on later calls.
- Use only endpoints in the API reference at `https://<node>/suite-api/docs/rest/index.html`.
- Read credentials from a vault or prompt, never from the script or command line.
- Release the token with `POST /suite-api/api/auth/token/release` when finished.
- Treat errors and empty results as UNKNOWN, not healthy. PowerCLI is another documented option.

---

## See also

- [Aria Operations — CLI Reference](../cli-reference/)
- [Aria Operations Procedures](../procedures/)
