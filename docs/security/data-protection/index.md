---
tags:
  - security
description: "Data protection: decide how sensitive data is, encrypt it, keep the keys safe, and delete it at the right time."
---
# Security — Data Protection

<div class="kb-summary">
How to classify, encrypt, keep and delete data.

*Applies to: Microsoft Purview, SQL Server, AWS KMS and NetApp ONTAP*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="data-classification/">
  <strong>Data Classification</strong>
  <span>How sensitive is it? With Purview labels.</span>
</a>

<a class="kb-card" href="data-encryption/">
  <strong>Data Encryption</strong>
  <span>Check disks, network and databases.</span>
</a>

<a class="kb-card" href="key-management/">
  <strong>Key Management</strong>
  <span>Change keys safely, and never lose one.</span>
</a>

<a class="kb-card" href="data-retention-policy/">
  <strong>Data Retention</strong>
  <span>How long to keep it, and how to delete it.</span>
</a>

<a class="kb-card" href="data-governance/">
  <strong>Data Governance</strong>
  <span>Who owns the data and approves access.</span>
</a>

</div>

## The order

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "1. Who owns it?"
b: "2. How sensitive is it?"
c: "3. Who may see it?"
d: "4. Encrypt it,\nprotect the key"
e: "5. Delete it\nwhen time is up"
a -> b -> c -> d -> e
```

**If you lose the key, the data is lost too.** Keep a tested copy of every key.
