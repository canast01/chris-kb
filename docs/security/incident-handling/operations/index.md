---
tags:
  - operations
  - security
description: "Where to start in a security incident, and what to prepare before one happens: contacts, access, evidence storage, backups and practice."
---
# Incident Handling — Operations

<div class="kb-summary">
Where to find the steps, and what to have ready before an incident.

*Applies to: Windows Server 2016 and later, Red Hat Enterprise Linux 8 and 9, Ubuntu LTS, VMware vSphere 8 and 9, and NSX*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="procedures/"><strong>Procedures</strong><span>Declare, isolate, save evidence, remove the attacker, restore and learn.</span></a>
<a class="kb-card" href="faq/"><strong>FAQ</strong><span>Turning a server off, deleted logs, backups, ransom and practice.</span></a>
</div>

## What to Have Ready

```d2
direction: right
a: "People\nand phone numbers"
b: "Access that works\nwithout the domain"
c: "Tools for isolation\nand evidence"
d: "Backups an attacker\ncan't delete"
e: "Ready for an incident"
a -> e
b -> e
c -> e
d -> e
```

- [ ] A printed contact list, with someone to replace each person
- [ ] A way to talk that doesn't depend on your own mail, chat or sign-in system
- [ ] Emergency accounts, tested, for the cloud, vCenter, firewalls and backups
- [ ] Permission in writing: who may disconnect a server at night?
- [ ] An isolation method that has been tested on a real test server
- [ ] A storage place for evidence, with little access and enough space for memory and disks
- [ ] At least one backup copy that is offline or can't be changed
- [ ] Logs stored away from the servers that make them
- [ ] A practice run at least once a year

## See also

- [Incident Handling](../index.md)
- [Incident Handling Procedures](procedures/index.md)
- [CISA: #StopRansomware Guide](https://www.cisa.gov/stopransomware/ransomware-guide)
