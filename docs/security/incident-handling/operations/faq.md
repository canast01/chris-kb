---
tags:
  - incident-handling
  - faq
  - operations
description: "Short answers about turning off a server, deleted logs, ransomware, backups, automatic reactions, and practising for security incidents."
---
# Incident Handling — FAQ

<div class="kb-summary">
Short answers to common questions about security incidents.

*Applies to: Windows Server 2016 and later, Red Hat Enterprise Linux 8 and 9, Ubuntu LTS, VMware vSphere 8 and 9, and NSX*
</div>

## In the First Hour

### Should I turn the server off?

```d2
direction: down
a: "Affected server"
b: "Can you disconnect it\nfrom the network?" {shape: diamond}
c: "Disconnect it.\nLeave it running"
d: "Is it encrypting files\nor spreading?" {shape: diamond}
e: "Turn it off.\nMemory is lost, but the damage stops"
f: "Leave it on and\nask the security team"
a -> b
b -> c: yes
b -> d: no
d -> e: yes
d -> f: no
```

### Can I run a virus scan first?

Ask the security team. A scan changes files and can delete evidence. A scan without findings doesn't prove that the server is clean.

### Can I sign in and have a look?

Not with a domain admin account. The attacker may be waiting to steal exactly that. Look in the security software and the central logs first.

### An alert shows unusual admin activity. What now?

Call the admin on a number you already have. If it wasn't them, or you can't reach them and it looks bad, follow [A Suspicious Sign-In](../../security-monitoring/operations/index.md#a-suspicious-sign-in).

### Someone clicked a link in a fake mail. Is that an incident?

Yes, a small one, until you know more. Did they type a password? Block the account's sessions and change the password. Did they open a file? Isolate the computer. Then find out who else got the mail. Thank the person for telling you.

## Logs and Evidence

### The logs on the server were deleted. Is everything lost?

No. Look in the central log system, the security software, the firewall, DNS, the domain controllers and backups of the server. Don't work on the server itself: experts can sometimes recover deleted logs from an untouched disk.

### How long do I keep evidence?

Until legal says you can delete it. A court case or an insurance claim can take years.

## Ransomware

### Can we just restore the backup?

Not yet. First isolate, find out how they got in and since when, and close that way. Otherwise it happens again, and they may encrypt the backups too.

### Should we pay?

That's a decision for management and legal, with the police and your insurance. Paying doesn't guarantee that you get your data back, or that stolen data is deleted. In some cases it's against the law. Check [No More Ransom](https://www.nomoreransom.org/) for a free tool that can decrypt the files.

## Being Prepared

### How often do we practise?

At least once a year. PCI DSS asks for a test of the plan at least every 12 months. A discussion around a table takes two hours. Also test the technical parts: isolating a server, using an emergency account, and restoring a server from a backup.

### Can a tool react automatically?

Yes, but begin with small, reversible actions, such as isolating one normal computer. Leave domain controllers, storage and service accounts to people. A wrong automatic reaction can be an outage of its own.

### When do we update the plan?

After every real incident and every practice, when people or systems change, and at least once a year.

## See also

- [Incident Handling](../index.md)
- [Incident Handling Procedures](procedures/index.md)
- [Security Monitoring FAQ](../../security-monitoring/operations/faq.md)
