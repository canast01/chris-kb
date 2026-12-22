---
tags:
  - dr
description: "Plan and run recovery tests: types of test, a yearly plan, five scenarios with success criteria, how to run a test safely, what standards require, and follow-up."
---
# Recovery Testing

<div class="kb-summary">
A test shows whether the plan works, how long it really takes, and what's missing. Start small and test often. A test that finds problems is a good test.
</div>

---

## Types of test

| Type | What you do | Risk | Suggested frequency |
|---|---|---|---|
| **Tabletop** | Talk through a scenario with the runbook | None | Twice a year |
| **Component** | Restore or fail over one system in isolation | Low | Monthly |
| **Parallel** | Start a group of systems at the other site while production runs | Low, **if** the network is isolated | Twice a year |
| **Full failover** | Really run production from the other site, then go back | High | Yearly, if the business agrees |
| **Ransomware** | Rebuild from the protected copy, in isolation, without the normal domain | Low | Yearly |

---

## Example of a yearly plan

| Quarter | Tests |
|---|---|
| 1 | Tabletop: ransomware. Restore a domain controller and a database |
| 2 | Parallel test of the most important systems. Restore file services |
| 3 | Tabletop: loss of a site. Ransomware recovery in isolation |
| 4 | Full failover and failback. Plan next year from the results |

---

## Scenarios

| Scenario | Recover from | Success means |
|---|---|---|
| **One server is lost** | Latest backup | It runs, its owner confirms the data, and the time is within target |
| **A site is lost** | Replicas at the other site | Users can work. DNS, sign-in and external access work **without** the main site |
| **Ransomware** | A protected copy from **before** the attack | Systems are clean, the way in is closed, passwords are changed |
| **Data is corrupt** | A point in time just before the error | The right records are back, and correct new records aren't lost |
| **Something was deleted** | Recycle bin, version history or backup | Everything is back, including permissions |

For the ransomware test, assume that the attacker had administrator rights. That rules out the domain, the normal backup console and every online copy that it can delete.

---

## Run a test

```d2
direction: down

p: "Plan: goal, scope, success criteria, owner"
s: "Is the test isolated, and can\nyou stop it at any time?" {shape: diamond}
f: "Fix that first"
r: "Follow the runbook as written\nRecord the time of every step"
o: "Owners check the application and data"
c: "Clean up, and confirm that production\nand replication are normal"
d: "Review within a few days\nUpdate the runbook"

p -> s
s -> f: "No"
f -> s
s -> r: "Yes"
r -> o -> c -> d
```

**Before**

- [ ] The change is approved, and users and support know about it
- [ ] Production is healthy, with a fresh backup and normal replication
- [ ] The conditions for stopping the test are clear, and who decides
- [ ] The test network can't reach production. **Try it from a test machine**

**During**

- Use the written runbook only. If someone needs to remember a step, that's a finding.
- Let someone run it who didn't write it.
- Write down problems, but don't fix the runbook in your head.

**After**

- [ ] Test copies are removed, and replication is healthy again
- [ ] Real recovery time and data loss are compared with the targets
- [ ] Each problem has an owner and a date
- [ ] Failed parts are tested again, not only at next year's test

!!! danger "Use the test function of your product"
    Site Recovery Manager, Zerto, Veeam and storage arrays have a **test** mode that leaves replication running. A real failover, a break or a resync changes data. Check twice which one you're about to start. For a full failover, follow [Failover](../runbooks/failover/index.md) and [Failback](../runbooks/failback/index.md).

---

## What standards ask for

Check the current text with your auditor. Testing once a year is a common minimum, but not every standard says so.

| Standard | What it says about testing |
|---|---|
| **ISO 22301:2019**, 8.5 | Exercise at planned intervals and after significant changes, with a written report |
| **ISO/IEC 27001:2022**, A.5.30 | ICT readiness is planned, implemented, maintained **and tested** |
| **SOC 2**, A1.3 (availability) | Recovery plan procedures are tested |
| **PCI DSS 4.0.1**, 12.10.2 | The **security incident response** plan is reviewed and tested at least every 12 months. This isn't a DR test |
| **DORA** (EU financial sector), Article 11(6) | Test continuity and recovery plans at least yearly and after substantial changes. Most firms must include cyberattacks and switching to backup systems |

How long you keep the reports depends on your auditor and local law.

---

## Learn from it

Review the test while people still remember it. Ask what went well, what surprised you, and what was missing. Look for gaps in the process, not for someone to blame. Then sort the findings: runbook, technology, training, or a dependency nobody knew.

---

## Sources

- [NIST SP 800-84: test, training and exercise programs](https://csrc.nist.gov/pubs/sp/800/84/final) and [SP 800-184: cybersecurity event recovery](https://csrc.nist.gov/pubs/sp/800/184/final)
- [DORA, Regulation (EU) 2022/2554](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML?uri=CELEX:32022R2554)
- [CISA: StopRansomware guide](https://www.cisa.gov/stopransomware/ransomware-guide)

## See also

- [Backup Validation](../backup-validation/index.md)
- [Isolated Recovery Environment](../ire/index.md)
- [Failure Testing](../failure-testing/index.md)
