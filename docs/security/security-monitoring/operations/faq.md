---
tags:
  - security-monitoring
  - faq
  - operations
description: "Short answers about too many alerts, missing logs, blocking addresses, account lockouts, log retention, and backing up alert rules."
---
# Security Monitoring — FAQ

<div class="kb-summary">
Short answers to common questions about security monitoring.

*Applies to: Any SIEM. Examples use Microsoft Sentinel and Splunk*
</div>

## Alerts

### There are thousands of open alerts. Where do I start?

```d2
direction: down
a: "Thousands of alerts"
b: "Look at the serious ones\nfrom the last days first"
c: "Which few rules make\nmost of the rest?"
d: "Can the cause be fixed?" {shape: diamond}
e: "Fix it"
f: "Make a narrow exception,\nor change the rule"
a -> b
b -> c
c -> d
d -> e: yes
d -> f: no
```

Don't close old alerts all at once without looking at the serious ones. One of them may be real.

### Why did we get no alert?

Check in this order: did the server record the event, did it reach the SIEM, is the rule on, does the rule match the event, and did the message reach a person?

### Should I hide low alerts?

Don't send messages for them, but keep the data. During an investigation, small events show what happened before the big one.

## Reacting

### Can I block the address and be done?

No. First check whether a sign-in from it worked. Attackers have many addresses.

### An account is locked again and again. Is it an attack?

Often it's an old password on a phone, in a service or in a scheduled task. Event 4740 on the domain controllers names the computer. See [Account Unlock](../../operations/runbooks/account-unlock/index.md).

## Logs

### How do I add a server?

Install the agent or set up forwarding, choose which logs to send, and add it to the inventory. Then make a test event, such as a failed sign-in, and find it in the SIEM.

### How long do I keep logs?

Your rules decide. PCI DSS asks for at least 12 months, with three months ready to use. Attackers can be inside for months before anyone notices, so short retention hurts investigations.

### A clock on one server is wrong. Does it matter?

Yes. You can't put events in the right order. Fix the time source, and note the difference in your investigation.

## Rules

### How do I back up alert rules?

Export them and keep them in version control, such as Git, after each change. Test that you can import them again. Remove passwords and keys from the export first.

### Where do I get new rules?

From your SIEM vendor, or from the open [Sigma rules](https://github.com/SigmaHQ/sigma). Test each one with your own data before you turn it on. MITRE ATT&CK helps you see which kinds of attack you can't detect yet.

## See also

- [Security Monitoring](../index.md)
- [Security Monitoring Procedures](index.md)
- [Incident Handling FAQ](../../incident-handling/operations/faq.md)
