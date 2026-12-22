---
tags:
  - dr
  - security
description: "Isolate a recovery environment from production: separate network, identity, management and backups, with a table of checks to run regularly."
---
# IRE — Isolation

<div class="kb-summary">
Assume that the attacker is an administrator in production. Then nothing in the recovery environment may depend on production, and nothing in production may reach it.
</div>

---

## What must be separate

| Part | In the IRE |
|---|---|
| **Sign-in** | Its own accounts and directory. No trust with the production domain |
| **Network** | No route from production. Internet is blocked by default |
| **DNS, DHCP, time** | Its own |
| **Virtualization and storage management** | Its own, with other passwords |
| **Backups** | A copy that nobody can change or delete before its end date, administrators included |
| **Workstations** | Clean computers used only for this. An infected laptop breaks the isolation |
| **Documents** | Runbook, contacts, software and license keys, available offline |

```d2
direction: right

p: "Production\nassume it's compromised"
c: "Protected backup copy\ncan't be changed" {shape: cylinder}
i: "Recovery environment" {
  j: "Jump host\nmultifactor sign-in"
  s: "Restore area"
  r: "Clean room"
}
t: "Recovery team\nclean workstations"

p -> c: "one way, only while copying"
c -> i.s: "read only"
t -> i.j
i.j -> i.s
i.s -> i.r: "after scanning"
```

**"Air gap"** means there's no connection. Many products only open the network for the copy, or rely on locked storage. That's good protection, but it isn't a real gap. Know which one you have.

---

## Check the isolation

Do this when you build it, after every network change, and before each use.

| Check | From | Good result |
|---|---|---|
| Reach IRE hosts: ping, and ports 22, 443, 445, 3389 | Production | Everything is blocked |
| Reach production hosts on the same ports | IRE | Everything is blocked |
| Find the production domain: `nltest /dsgetdc:<prod-domain>` | IRE | An error |
| Sign in to the IRE with a production account | Jump host | Refused |
| Open a website | IRE | Blocked |
| Delete a protected backup **test** copy as an administrator | Backup system | Refused |
| Look for forgotten links: VPN, remote support, management ports, shared switches | Network team | None |

A failed ping alone doesn't prove isolation, because many firewalls only block ping. Test the real ports, and read the firewall rules too.

---

## Common problems

| Problem | Solution |
|---|---|
| A restored server looks for the production domain | Restore Active Directory in the IRE first. See [Restore](../restore/index.md) |
| Security updates or scanner signatures are missing | Bring them in on checked media, or through one tightly limited proxy |
| Someone adds a "temporary" rule to production | Every rule needs two approvals and an end date |
| The backup server is a member of the production domain | Take it out of the domain, and give it its own accounts |

---

## Sources

- [NCSC: ransomware-resistant backups on premises](https://www.ncsc.gov.uk/collection/ransomware-resistant-backups/principles-for-ransomware-resistant-on-premises-backups) and [in the cloud](https://www.ncsc.gov.uk/collection/ransomware-resistant-backups/principles-for-ransomware-resistant-cloud-backups)
- [NIST IR 8374: ransomware risk management](https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8374r1.pdf)
- [Google: isolated recovery environments](https://cloud.google.com/blog/topics/threat-intelligence/isolated-recovery-environments-modern-cyber-resilience)

## See also

- [IRE — Security](../security/index.md)
- [IRE — Restore](../restore/index.md)
