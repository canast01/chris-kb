---
tags:
  - servicenow
  - incident-management
description: "Incident escalation: when to call whom, a three-sentence briefing, propose a major incident in ServiceNow, open a vendor case, and hand over between shifts."
---
# Incident Escalation

<div class="kb-summary">
Getting help early isn't a weakness. This page says when, from whom, and what you should have ready.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: down

a: "On-call"
b: "Specialist team"
m: "Major incident manager"
v: "Vendor"
g: "Management"
s: "Security"

a -> b: "20 minutes\nwithout progress"
b -> m: "critical, or\nseveral teams"
b -> v: "error in\nthe product"
m -> g: "1 hour, or\ndecision needed"
a -> s: "suspicion:\nat once"
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## When and to whom

Times to adapt. Agree on them **before** something happens.

| Situation | To | When |
|---|---|---|
| No progress | Specialist team | After 20 minutes when critical, otherwise 1 to 2 hours |
| Several teams needed | Major incident manager | At once |
| Error in the product | Vendor, **at the same time** as your own search | As soon as you suspect it |
| Decision about money, risk, or switching off | Management | As soon as it's needed |
| Attack, data lost or seen by others | Security and data protection | At once, also at night |

Escalating means getting **more** people. The incident stays yours until somebody takes it over aloud: *I'm taking INC0045120.*

## Three sentences are enough

```text
What:      Since 9:40 nobody can sign in to the shop, about 200 people, INC0045120.
Checked:   Server and network are fine. Log shows "certificate expired" for sso.example.com.
Need:      Somebody who's allowed to install certificates on the sign-in service. Now.
```

Don't say *it's urgent*. Say what happens if nothing is done.

## Major incident in ServiceNow

- Anybody working on incidents: open the incident → menu in the header → **Propose Major Incident**.
- The major incident manager accepts it (**Promote to Major Incident**) or rejects it.
- Similar incidents become its **children**. If it's resolved, they are too, and all callers are informed.
- The **Major Incident Workbench** has overview, messages, call and the report afterward in one place.
- Rules can propose it automatically, for example for an important service with priority 1.

Roles in a large incident: **one person leads** and doesn't type. One informs. One writes down. The others search.

## Vendor

Have this ready before you call:

- Contract number and serial number: [Support Contracts](../../asset-inventory/support-contracts/index.md)
- Exact version, and since when it happens
- **Business impact** in one sentence. It decides the severity
- What has already been tried
- Somebody who's reachable around the clock. For the highest level, vendors expect that

If it gets stuck: ask for the *duty manager*, then your account manager. Write the case number in the work notes. If you're waiting: *On Hold*, reason **Awaiting Vendor**.

## Handover between shifts

```text
Status:       what works, what doesn't
Tried:        with result, also what didn't help
Running now:  restore, 60 %, until about 18:30
Next step:    if restore works: start the application, then test with Lee
Watch out:    don't restart db01, the vendor needs its state
Contacts:     vendor case, name, phone
```

By phone **and** in the incident. The person who takes over repeats the next step.

## Going back down

If the service runs and has been stable for 30 minutes: lower the level, tell everybody, and send people to bed. The search for the cause can wait until tomorrow.

## Sources

- [Major incidents](https://www.servicenow.com/docs/r/it-service-management/incident-management/major-incident-management.html)
- [Process for major incidents](https://www.servicenow.com/docs/r/it-service-management/incident-management/major-incident-management-process.html)
- [Trigger rules](https://www.servicenow.com/docs/r/it-service-management/incident-management/major-incident-trigger-rules.html)

## See also

- [Incident Communications](../communications/index.md)
- [Emergency Change Procedure](../../change-management/emergency-change/index.md)
