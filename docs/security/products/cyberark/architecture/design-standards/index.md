---
tags:
  - architecture
  - security
  - cyberark
description: "Design CyberArk Safes, names, access rules, password changes and servers, with the vendor defaults next to a suggestion."
---
# CyberArk — Design Standards

<div class="kb-summary">
How to plan Safes, names, rules and servers before you add the first account.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Who needs\nthe account?" {shape: diamond}
a: "Same people,\nsame rules"
b: "Other people or\nother rules"
s1: "Same Safe"
s2: "New Safe"
q -> a -> s1
q -> b -> s2
```

!!! note "Vendor facts and suggestions"
    The **defaults** below come from the vendor. The names and the values under "A good start" are suggestions, not vendor rules. Your own security policy decides.

## Before you begin

- **Ask the owner of each system** who needs access, and who may approve it
- Know your company's rules for passwords, recordings and how long to keep them
- Change these rules in a test system first. A change in the Master Policy is for **every** account at once

## Safes

You give rights for a **whole Safe**, so the Safe decides who can see what.

- **Put accounts together only if the same people need them, with the same rules**
- Don't make one big Safe for a whole department. Then everybody can use everything
- Give rights to **groups** from your directory, and never to single people
- Every Safe needs an owner, and someone who can take over
- Keep the accounts for CyberArk itself in their own Safe

## Names

Use one pattern, for example `<environment>-<system>-<team>`:

| Example | Meaning |
|---|---|
| `PRD-WIN-SRVADM` | Production, Windows servers, server team |
| `TST-ORA-DBA` | Test, Oracle, database team |

- **Safe names are short: 28 characters at most.** Test your longest name first
- Changing the pattern later is a lot of work, because scripts and reports use the names

## Rules for access

These are in the Master Policy. For some platforms you can make an exception.

| Rule | Vendor's default | A good start |
|---|---|---|
| Someone must approve | Off | On for the most important systems only |
| One person at a time | Off | On for shared accounts |
| New password after each use | Off | On where people can see the password |
| Change passwords | Every 90 days | What your policy says |
| Verify passwords | Every 7 days | Keep it |
| Sessions must go through the PSM | Off | **On** |
| Record sessions | On | Keep it |

- **Don't require approval for everything.** People then approve without looking, or find a way around it. An emergency at night also needs an approver
- Service accounts are different. Before the CPM changes one, **find every service and task that uses it**, or they stop working

## Servers

- The Vault gets **its own server, outside the domain, with nothing else on it**. In your own data center, the vendor requires a physical one
- Put the DR Vault at another site, and practise the switch
- Keep the Master key away from every server, in a physical safe

More: [Deploy](../../deploy/index.md#before-you-install) and [Encryption](../../security/encryption/index.md).

## Verify

With two test users, before you add real accounts:

- A person outside the group **doesn't see** the account
- A person with only *Use* can connect, but can't show the password
- Nobody can approve their own request
- A password change by the CPM works, and you can still sign in after it
- The recording of a session can be played

Nothing here was run on a real Vault.

Sources: [the Master Policy](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/the-master-policy.htm),
[Safes](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/safes-concept.htm),
[Safe names](https://live.paloaltonetworks.com/t5/pam-self-hosted-articles/safe-naming-convention-best-practices/ta-p/1429706),
[Vault server security](https://docs.cyberark.com/pam-self-hosted/latest/en/content/security/cyberark-dv-server-security-standards-requirements.htm)

---

## See also

- [How It Works](../how-it-works/index.md)
- [Access Control](../../security/access-control/index.md)
- [Ports](../ports.md)
