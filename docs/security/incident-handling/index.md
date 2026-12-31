---
tags:
  - security
  - incident-handling
search:
  boost: 1.5
description: "What to do first in a security incident, how serious it is, how to isolate a computer safely, who to tell, and the legal reporting deadlines."
---
# Security Incident Handling

<div class="kb-summary">
What to do when you think someone has broken in: who to call, what not to touch, and who must be told. The steps are in Procedures.

*Applies to: Windows Server 2016 and later, Red Hat Enterprise Linux 8 and 9, Ubuntu LTS, VMware vSphere 8 and 9, and NSX*
</div>

!!! danger "Is it happening now?"
    1. **Call the security team by phone.** Don't use mail or chat that the attacker may be reading.
    2. **Don't turn the computer off, restart it or clean it up**, unless the security team tells you to.
    3. **Is it spreading, or is data being encrypted?** Ask to have the computer disconnected from the network right away.
    4. Write down what you saw, and when.

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="operations/procedures/"><strong>Procedures</strong><span>Declare, isolate, save evidence, remove the attacker, restore and learn.</span></a>
<a class="kb-card" href="operations/"><strong>Be Ready</strong><span>What to prepare before an incident happens.</span></a>
<a class="kb-card" href="operations/faq/"><strong>FAQ</strong><span>Turning a server off, deleted logs, backups, ransom and practice.</span></a>
<a class="kb-card" href="release-notes/"><strong>Changes to Know About</strong><span>New NIST guidance and new reporting rules.</span></a>
</div>

## The Whole Path

```d2
direction: down
a: "Something looks wrong"
b: "Call the security team,\ngive it a level"
c: "Is it spreading?" {shape: diamond}
d: "Isolate now"
e: "Save evidence,\nthen isolate"
f: "Find every system and\naccount that is affected"
g: "Remove the attacker\nand close the way in"
h: "Restore and watch closely"
i: "Learn from it"
a -> b
b -> c
c -> d: yes
c -> e: no
d -> f: then save evidence
e -> f
f -> g
g -> h
h -> i
```

The path isn't a straight line. If you find another affected system, go back to isolating.

## How Serious Is It?

These levels are an example. Use the ones in your own plan.

| Level | Meaning | Examples | Start |
|---|---|---|---|
| **P1 Critical** | An attack is going on, or important data or admin accounts are in the wrong hands | Ransomware, a stolen domain admin account | Now, day or night |
| **P2 High** | A break-in is confirmed or likely, but limited | One infected computer, a password typed into a fake site | Within an hour |
| **P3 Medium** | Suspicious, with no sign of harm yet | An odd sign-in that nobody can explain | The same working day |
| **P4 Low** | A rule was broken, with no attack | An unapproved USB stick | Within a week |

**Not sure? Choose the higher level.** You can lower it later.

## Isolate a Computer During an Attack

!!! danger "Linux isolation commands removed"
    An older version of this page had Linux firewall commands. They allowed one management address, then dropped other **IPv4** traffic. This could also block traffic **inside the computer** and stop evidence collection. **It didn't change IPv6 rules**, so it might not have isolated the computer. **If someone used it, let the security team lead straight away.** Don't remove the rules, restart the computer, or assume it's isolated. Keep the logs and any working session. If people or services are affected, include the incident in your outage response.

1. **Contact the security team straight away.** Don't wait for this page if the attack could spread. Let the team choose the fastest approved way to contain it.
2. Use an approved, tested security or network tool. Cover IPv4, IPv6, every network connection, and VPN and cloud access.
3. The team should collect important evidence safely. **Don't delay urgent containment unless they tell you to.** Don't delete files, restart the computer or turn it off unless they tell you to.
4. Check that access needed for the response still works, and that **all other traffic is really blocked**. Test from another system.
5. Check important services with their owners. Let the security team decide when it's safe to reconnect the computer.

This is general safety guidance. Your approved incident plan and the security team's instructions come first.

An older version also turned off every network card with PowerShell. **Don't do that over the network:** it cuts off your own session and the security software too. Ways that keep control are in [Procedures](operations/procedures/index.md#isolate).

## Who to Call

Fill this in **before** you need it, print it, and keep a copy that works when your network doesn't.

| Who | When |
|---|---|
| Security lead | Every P1 and P2 |
| Management | Every P1 |
| Legal and data protection | Personal, customer or card data may be affected |
| Communications | Before anyone outside is told |
| Cyber insurance | Early. Many policies want to be told before you hire help |
| Outside incident response company | You can't handle it alone |
| Police or national cyber security center | As your plan and the law say |

## Who Must Be Told, and When

One incident can fall under several rules. **Legal decides.** Your job is to tell them early, because some clocks start when you become aware. Checked in December 2026.

| Rule | Who it's for | Deadline |
|---|---|---|
| GDPR, Article 33 | Personal data of people under EU law | To the authority without undue delay, where feasible within **72 hours** of becoming aware, unless a risk to people is unlikely |
| NIS2, Article 23 | Essential and important entities in the EU | First warning within **24 hours**, notification within **72 hours**, final report within one month after that |
| DORA | EU financial companies | **4 hours** after it's classed as major, and no later than **24 hours** after becoming aware |
| Card brands | Payment card data | Set by the brands, **not** by PCI DSS. Visa: within **3 calendar days**. Call your bank (acquirer) at once |
| SEC Form 8-K, Item 1.05 | Companies listed in the US | **Four business days** after deciding that it's material |

National laws and contracts can add shorter deadlines.

## See also

- [Incident Handling Procedures](operations/procedures/index.md)
- [Security Monitoring](../security-monitoring/index.md)
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final)
- [CISA: I've been hit by ransomware](https://www.cisa.gov/stopransomware/ive-been-hit-ransomware)
- [Visa: What To Do If Compromised](https://usa.visa.com/dam/VCOM/download/merchants/cisp-what-to-do-if-compromised.pdf)
