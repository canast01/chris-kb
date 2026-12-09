---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Escalating Dell VPLEX problems to Dell Support: first checks, safe data collection, collect-diagnostics on request, the case description, and what not to do."
---
# Dell VPLEX — Escalation

<div class="kb-summary">
How to escalate a Dell VPLEX problem to Dell Support: what to check first, what to collect with read-only commands from Dell's GeoSynchrony 6.2 SP2 CLI guide, how to describe the problem, and what not to do during an incident.

*Applies to: VPLEX*
</div>

![Dell VPLEX — Escalation](../../../../../assets/storage-dell-vplex-troubleshooting-escalation.svg)

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

Commands come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). The rest
is general advice: Dell's support pages and your support contract define how cases, severities and response times
work. Nothing here was run on a real system.

!!! danger "In a Metro, don't choose a winner on your own"
    During an inter-cluster link outage, choosing the wrong winning cluster discards the other cluster's writes.
    Don't run `consistency-group choose-winner`, detach anything or restart directors while you wait for Dell,
    unless you're following the documented steps in [Procedures](../operations/procedures.md#metro-inter-cluster-link-outage)
    with the application owners.

## Pre-Escalation Self-Check

These only show information. Run them at the `VPlexcli:/>` prompt:

| Check | Command | What to record |
|---|---|---|
| Overall health | `health-check` | Every error and warning |
| Clusters | `cluster status` | Health state, operational status, health indications |
| Versions | `version -a` | GeoSynchrony and component versions |
| Configuration | `validate-system-configuration` | Any check that isn't ok |
| Rebuilds | `rebuild status` | Active rebuilds and progress |
| Consistency groups | `consistency-group summary` | Any suspended group |
| WAN (Metro) | `connectivity validate-wan-com` | Port groups that aren't ok |
| Cluster Witness (Metro) | `ll /cluster-witness` | Its state |

## Collect Diagnostics

Run `collect-diagnostics` **only when Dell Support asks**. It writes a base file and a larger extended file to
`/diag/collect-diagnostics-out` on the management server; Dell's guide recommends sending the base file first. Send
files only through the secure upload in your Dell case.

## Write the Timeline

```text
VPLEX serial numbers (TLA) and type (Local or Metro):
GeoSynchrony version:
Issue first seen (time and time zone):
Last known healthy:
Changes in the 72 hours before:
What hosts and applications see:
cluster status and health-check results:
Steps already taken (and steps deliberately NOT taken):
Existing Dell case number, if any:
```

## Opening the Case

Open the case through Dell Support for your system's serial number, following Dell's current support site and your
contract. Choose the severity from **business impact**: for example, I/O stopped at both clusters is more severe
than one director down with I/O continuing. For production-down problems, also phone Dell Support, using the number
on Dell's support site or in your contract. If a case isn't moving, ask Dell to escalate it, and involve your Dell
account team.

## Support Response Times

Response times depend on your Dell support contract and the case severity. Check your contract or ask your Dell
account team. This page doesn't list them, because they change.

## What NOT to Do

| Don't | Why | Instead |
|---|---|---|
| Choose both clusters as the winner | Both clusters write independently; one side's changes are lost | Wait for Dell, or follow the documented recovery |
| Run resume-at-loser with applications still running there | Applications see their data change | Stop the applications first |
| Restart directors or the management server | Hosts can lose paths, and evidence is lost | Let Dell decide |
| Destroy, detach or unexport objects | Data loss or lost access | Freeze changes until Dell confirms |
| Open a second case for the same incident | It splits the history | Update the existing case |

## Verify resolution

- `health-check` shows no errors and `cluster status` shows **ok** at every cluster
- `consistency-group summary` shows no suspended groups, and `rebuild status` shows no unexpected rebuilds
- Hosts have all their paths back, and the application owners confirm their systems work

---

## See also

- [Vplex — Diagnostics](../diagnostics/)
- [Vplex — Common Issues](../common-issues/)
