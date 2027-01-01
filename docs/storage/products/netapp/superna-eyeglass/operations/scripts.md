---
description: "Superna Eyeglass scripts: safe use of read-only igls commands in monitoring scripts, from Superna's 2.15.1 CLI guide."
tags:
  - dell
  - operations

---
# Superna Eyeglass — Scripts

<div class="kb-summary">
Scripting checks against Superna Eyeglass: wrapping the read-only igls admin commands, treating failures as unknown, and keeping passwords out of scripts.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system. Earlier versions of this page used igls commands that don't exist; they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "igls admin health"
n_b: "success true?" {shape: diamond}
n_c: "OK"
n_d: "UNKNOWN / alert"
n_a -> n_b
n_b -> n_c: "yes"
n_b -> n_d: "no, error or timeout"
```

## Guidance

- Use only read-only commands: `igls admin health`, `igls admin version`, `igls admin schedules`.
- `igls admin health` returns `{"success": true}` when healthy. Treat anything else, an error or a timeout as
  UNKNOWN, not healthy.
- Never put passwords in scripts. Run the script on the appliance as a user that can run igls.
- Don't script failovers. Use the failover wizard with a person watching.

---

## See also

- [Superna Eyeglass — Procedures](../procedures/)
- [Superna Eyeglass — CLI Reference](../cli-reference/)
- [Superna Eyeglass — Health Checks](../health-checks/)
