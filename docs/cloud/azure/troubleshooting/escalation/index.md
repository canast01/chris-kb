---
tags:
  - azure
  - troubleshooting
description: "Azure support: when to open a case, severity and response times by plan, what to write in the case, and how to share logs safely."
---
# Azure — Escalation

<div class="kb-summary">
When to open a case with Microsoft, how quickly they answer, and what they need to know so that you do not lose a day.

*Applies to: Azure*
</div>

```d2
direction: right

c: "Collect facts"
s: "Check for\nsecrets"
o: "Open a case"
w: "Work with\nthe engineer"
e: "Escalate"

c -> s -> o -> w
w -> e: "no progress"
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- [Service Health](../../monitoring/service-health/index.md) shows no known problem. If it does, a case usually doesn't speed it up.
- You have the role *Support Request Contributor*, *Contributor* or *Owner*.
- You know your plan: **Help + support** → **Support plans**.

## When to open a case

- Production is down, and you don't know the cause after 30 minutes. Keep searching in parallel.
- An error comes from the platform: `InternalServerError`, a resource stuck in *Updating*, resource health *Unavailable*.
- Before a risky step, such as repairing a vault or a gateway.

You don't need a paid plan for questions about billing, quotas and subscriptions.

## How quickly do they answer?

The time until the **first answer**, not until it's solved:

| Severity | Means | Developer | Standard | ProDirect |
|---|---|---|---|---|
| **A** critical | Business stands still | Not possible | Under 1 hour | Under 1 hour |
| **B** moderate | Works, but with trouble | Not possible | Under 4 hours | Under 2 hours |
| **C** minimal | Small problem, question | Under 8 business hours | Under 8 business hours | Under 4 business hours |

- With **A**, somebody at your company has to be reachable around the clock. Otherwise Microsoft can lower it to B.
- If it gets worse, raise the severity in the case. You don't need a new one.
- With *Unified*, your contract applies.

## Open a case

**Help + support** → **Create a support request**. One problem for each case.

```text
What:       VM vm-shop-prod-weu-01 can't be reached on port 443
Resource:   /subscriptions/…/virtualMachines/vm-shop-prod-weu-01
Since:      2026-12-22 08:14 UTC
Impact:     Online shop is down, about 400 users
Last change: none in the activity log in the last 24 hours
Tested:     IP flow verify = Allow, next hop = Internet, service runs in the VM
Error:      connection timeout, correlation ID …
Question:   Why do packets not arrive at the network card?
```

The full **resource ID**, **UTC time** and **correlation ID** save the most time:

```bash
az resource show --resource-group <rg> --name <name> --resource-type Microsoft.Compute/virtualMachines --query id --output tsv
az monitor activity-log list --resource-group <rg> --offset 24h --status Failed \
  --query "[].{time:eventTimestamp, what:operationName.value, correlation:correlationId}" --output table
```

If you select *Yes* for **Advanced diagnostic information**, Microsoft may collect logs from your resources. Ask your security team once and for all whether that's allowed.

## No progress?

1. Write in the case what's missing, and ask for a time for the next answer.
2. Ask for the **manager on duty** or for another team.
3. With ProDirect or Unified: call your contact at Microsoft.
4. If the engineer's shift ends, ask for a handover in writing.

## Verify resolution

- The cause is in the case in writing. Ask for it before you agree to close.
- Diagnostic access and shared files are removed.
- For failures of the platform: ask for the *Post Incident Review*, and check whether you're entitled to a credit under the SLA. You have to request it yourself.

## Sources

- [Response times](https://azure.microsoft.com/support/plans/response)
- [Open a case](https://learn.microsoft.com/azure/azure-portal/supportability/how-to-create-azure-support-request)
- [Plans](https://azure.microsoft.com/support/plans/)

## See also

- [Azure — Diagnostics](../diagnostics/index.md)
- [Azure Service Health](../../monitoring/service-health/index.md)
