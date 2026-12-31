---
tags:
  - patch-compliance
  - faq
  - operations
description: "Short answers about wrong patch reports, servers that stop reporting, clusters, automatic updates, undoing an update, and evidence for auditors."
---
# Patch Compliance — FAQ

<div class="kb-summary">
Short answers to common questions about patching.

*Applies to: Windows Server 2016 and later, Red Hat Enterprise Linux 8 and 9, and Ubuntu LTS*
</div>

## Which Report Is Right?

```d2
direction: down
a: "The patch tool says OK.\nThe scanner says missing"
b: "Is a restart waiting?" {shape: diamond}
c: "Restart, then scan again"
d: "Does the patch tool know\nthis product?" {shape: diamond}
e: "Add the product,\nor patch it another way"
f: "Compare the version on the server\nwith the vendor's page"
a -> b
b -> c: yes
b -> d: no
d -> e: no
d -> f: yes
```

## Reports

### A server shows 0% or no data. What does it mean?

It probably isn't reporting. Is it on, does its agent run, and does it point to the right update server? Until you know, count it as **not patched**.

### The scanner finds an old version on Red Hat, but the server is up to date. Why?

Red Hat often adds the fix to the older version and keeps the version number. Look for the CVE number:

```bash
rpm -q --changelog <package> | grep CVE-2026-12345
```

A scan **with a sign-in** makes this mistake less often than a scan from outside.

### Is `Get-HotFix` a full list?

No. It leaves out updates installed by Windows Installer and those for other products.

## Installing

### Can I install critical updates automatically?

Yes, in steps: test group first, production later. On Ubuntu, automatic security updates are normally on already, and automatic restarts are off. On Red Hat, use `dnf-automatic` and set `upgrade_type = security`.

In WSUS, don't include the **Upgrades** classification in an automatic rule. It can move computers to a new version of Windows.

### How do I patch many servers without an outage?

Make groups, so that two servers with the same job are never in the same group. Patch one node of a cluster at a time. Stop after each group and check.

### Do I need to restart?

If the tool says so, yes. Until then, the old code can still be running.

## After

### Can I remove a bad update?

Usually. See [Undo a Bad Update](index.md#undo-a-bad-update). Plan another protection for the time without it.

### How long do I keep the reports?

It depends on your auditor, your contracts and the law. Ask your compliance team, and write the answer in your policy.

## See also

- [Patch Compliance](../index.md)
- [Patch Compliance Procedures](index.md)
- [Vulnerability Management FAQ](../../vulnerability-management/operations/faq.md)
