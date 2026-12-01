---
tags:
  - reference
description: "Before escalation, collect: - Host name - VM name - Cluster name - Datastore name - Timestamp - Timezone - Screenshot of alerts - Recent changes - Error..."
---
# Virtualization Escalation Checklist

<div class="kb-summary">
Before escalation, collect: - Host name - VM name - Cluster name - Datastore name - Timestamp - Timezone - Screenshot of alerts - Recent changes - Error message - Log snippet - Impact description - Current status Escalation should include: Scope Impact Timeline Evidence Next acti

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

Before escalation, collect:

- Host name
- VM name
- Cluster name
- Datastore name
- Timestamp
- Timezone
- Screenshot of alerts
- Recent changes
- Error message
- Log snippet
- Impact description
- Current status

Escalation should include:

Scope  
Impact  
Timeline  
Evidence  
Next action

```d2
direction: down

component_a: "Component A" {shape: rectangle}
component_b: "Component B" {shape: rectangle}
component_c: "Component C" {shape: rectangle}

component_a -> component_b: uses
component_b -> component_c: uses
```
