---
tags:
  - dr
  - security
description: "Use a clean room after ransomware: rebuild or restore, what to look for in restored systems, limits of malware scans, and when to stop."
---
# IRE — Clean Room

<div class="kb-summary">
The clean room is the part of the recovery environment where restored systems are examined and cleaned. Nothing leaves it without approval. A malware scan alone doesn't prove that a system is clean.
</div>

---

## Rebuild or restore?

**Rebuild the system and restore only the data** whenever you can. Attackers often have access for days or weeks before they encrypt anything, so older backups can already contain their way back in.

| System | Preferred |
|---|---|
| Web and application servers | Install again from trusted sources, then restore the data |
| Databases | New server, restore the database, check its accounts and jobs |
| Active Directory | Follow Microsoft's forest recovery guide, with the security team |
| Appliances and hypervisors | Install again from the vendor's files, then import a checked configuration |
| Old systems nobody can rebuild | Restore, examine closely, and keep them in a restricted network |

---

## The process

```d2
direction: down

b: "Protected backup" {shape: cylinder}
r: "Restore to the isolated area\nno network access"
s: "Signs of the attacker?" {shape: diamond}
x: "Keep it as evidence\nTry an earlier copy, or rebuild"
h: "Update, harden,\nchange all passwords and keys"
v: "Owners test the application" {shape: diamond}
p: "Go to validation"

b -> r -> s
s -> x: "Yes, or not sure"
x -> b
s -> h: "None found"
h -> v
v -> p: "Works"
v -> x: "Doesn't"
```

---

## What to look for

The security team knows how this attacker worked. Look for that first, then for:

- New or changed accounts, and new members of administrator groups
- Scheduled tasks, services, startup programs and cron jobs that nobody knows
- Remote access tools that aren't yours
- Changed group policies, sign-in scripts and SSH keys
- Security software that was turned off, or new exclusions
- Files that can't be opened, and file dates from the time of the attack

Use a scanner with **current** signatures, and preferably a second tool that looks at behavior. Scan before the system gets any network access.

---

## Common problems

| Problem | Solution |
|---|---|
| The scan finds nothing, but the security team has doubts | The doubt wins. Go to an earlier copy or rebuild |
| Files open but contain nonsense | They were encrypted before the backup. Use an earlier copy |
| The application needs passwords from production | Create new ones. Every password that was used in production counts as stolen |
| There isn't enough room for all systems | Work in groups, the most important first |
| Management pushes to skip checks | The order and the approvals were agreed beforehand. Point to them |

---

## Sources

- [CISA: StopRansomware guide](https://www.cisa.gov/stopransomware/ransomware-guide)
- [NIST SP 800-184: cybersecurity event recovery](https://csrc.nist.gov/pubs/sp/800/184/final)

## See also

- [IRE — Validation](../validation/index.md)
- [IRE — Isolation](../isolation/index.md)
