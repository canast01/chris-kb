---
tags:
  - reference
description: "What to have ready before you escalate a VMware problem to another team or to vendor support."
---
# Virtualization Escalation Checklist

<div class="kb-summary">
What to have ready before you hand a problem to another team or to vendor support.

*Applies to: vSphere 7.x / 8.x*
</div>

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

```d2
direction: right

i: "Who is affected?\nImpact"
f: "Facts\ntime, objects, error"
c: "What changed?\nWhat did you try?"
e: "Logs, checked\nfor secrets"
n: "Clear question\nand next step"

i -> f -> c -> e -> n
```

## When to escalate

- Data is lost or at risk, or VMs are inaccessible
- Many users are down, and you don't know why
- You've made no progress in the time that your team allows
- The next step can't be undone, and you aren't sure

**Escalate early.** You can close a case that you don't need.

## Collect this

| | |
|---|---|
| **Impact** | Who can't work? How many? Since when? |
| **Scope** | VM, host, cluster and datastore names |
| **Time** | Start time, with **time zone**. Is it still happening? |
| **Error** | The exact text, plus a screenshot |
| **Changes** | Everything that changed in the last days |
| **Tried** | What you did, when, and what happened |
| **Versions** | Product, version **and build** |
| **Logs** | [How to collect them](../../operations/runbooks/evidence-collection.md) |

## Message to copy

```text
Problem:      <one sentence>
Impact:       <who, how many, since when, time zone>
Affected:     <VMs, hosts, cluster, datastore>
Error:        <exact text>
Changes:      <what, when> or "none known"
Tried so far: <step -> result>
Versions:     vCenter <version, build>, ESXi <version, build>
Status now:   <down / slow / workaround in place>
I need:       <what you want from them, and by when>
Contact:      <name, phone, available until>
```

## Vendor case

- [ ] The severity matches the real impact. For a full outage, open the case **and call**
- [ ] The contract and serial numbers are ready
- [ ] Someone can answer at any time while it's a top-severity case
- [ ] The case number is in your ticket

## After the handover

Stay reachable, tell people when the next update comes, and don't change things without telling the new owner.

## See also

- [Incident Response](../../operations/runbooks/incident-response.md)
- [Emergency checks](emergency-checks.md)
- [Logs quick reference](logs-quick-reference.md)
