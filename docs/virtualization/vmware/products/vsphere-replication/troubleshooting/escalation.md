---
tags:
  - troubleshooting
  - vmware
  - vsphere-replication
search:
  boost: 1.5
description: "What to record, protect and avoid before contacting Broadcom Support."
---
# vSphere Replication — Escalation

<div class="kb-summary">
What to record, protect and avoid before contacting Broadcom Support.

*Applies to: vSphere Replication 9.0.x*
</div>

```d2
direction: down

protect_both_copies: "Protect both copies" {shape: rectangle}
record_the_current_state: "Record the current state" {shape: rectangle}
collect_both_sites_data: "Collect both sites data" {shape: rectangle}
contact_support: "Contact support" {shape: rectangle}
agree_each_recovery_step: "Agree each recovery step" {shape: rectangle}

protect_both_copies -> record_the_current_state
record_the_current_state -> collect_both_sites_data
collect_both_sites_data -> contact_support
contact_support -> agree_each_recovery_step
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

- **Version:** these steps were checked against the **9.0** guide. In 9.1, the separate
  vSphere Replication appliance is **deprecated**, so check
  [Release Notes](../release-notes.md) before you install or upgrade
- **Site Recovery:** safe recovery tests use a **recovery plan**, not vSphere
  Replication's **Recover** button
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check **both sites** before you change anything
- **Testing:** these steps follow Broadcom's docs, but **weren't run on real systems**

## When to Escalate

Contact Broadcom Support before you continue if:

- A real recovery was started by mistake, failed or had an unclear result
- You don't know which VM copy has the correct or newest data
- Both the source and recovered VMs might be running
- Several replications, the site pair or recovery plans failed
- You may lose the last usable replica or need to clean up a deleted appliance

Your support agreement sets severity, response times and contact details. The old phone
numbers and response table had no confirmed source, so they were removed.

## Protect Both Sites

1. Stop tests, recovery, failback and replication changes.
2. Record which VMs are running and how they're connected. **Don't turn VMs on or off just
   to check them.**
3. Make sure the wrong copy can't be used by people or apps.
4. Protect the current replica and separate backups. **Don't delete or overwrite either.**
5. Give one person responsibility for recovery decisions at both sites.

If someone has started a recovery, tell Support which site, VM, wizard choice and recovery
point they used, and the exact time. If you don't know something, say **unknown**.

## Collect for Support

- Product, ESXi and vCenter versions at both sites
- Replication mode, names and IDs, latest replica time, RPO and full error
- Site Recovery plan, test, cleanup and recovery history, if used
- Network paths, storage health, recent changes and event times
- Support bundles from both sites. Check them for private data before you send them

Use [Diagnostics](diagnostics.md#step-7-collect-a-support-bundle). Don't wait for every bundle
if the situation is urgent.

## What NOT to Do

- Don't use **Recover**, stop a replication or reverse it as a test
- Don't remove replicas, seeds, appliances, extensions, tags or site pairs
- Don't reset CBT, delete logs, run Linux disk commands or restart services without a
  supported reason
- Don't send passwords, tokens, keys or unchecked customer data
- Don't run steps from Support until you've checked the site, VM, data and rollback plan

## Case Updates

Include each action, who did it, the exact time and its result. Record the source VM,
recovered VM, networks and latest replica after **every** step. If a check fails or you
aren't sure, mark it as UNKNOWN.

## Verify resolution

- Everyone agrees which copy is active and which data is correct
- Replication and backups protect the active copy again
- Both sites, recovery plans and permissions work as expected
- Any approved recovery test was cleaned up successfully

---

## See also

- [vSphere Replication — Diagnostics](../diagnostics/)
- [vSphere Replication — Common Issues](../common-issues/)

---
