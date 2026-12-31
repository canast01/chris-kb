---
tags:
  - security
  - security-monitoring
search:
  boost: 1.5
description: "Which logs to collect, which Windows and Linux events matter, and what to look at every day to notice an attack early."
---
# Security Monitoring

<div class="kb-summary">
Security monitoring means collecting the right logs, and noticing when something is wrong. The steps are in Procedures.

*Applies to: Windows Server 2016 and later, Red Hat Enterprise Linux 8 and 9, Ubuntu LTS, Microsoft Sentinel and Splunk*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="operations/"><strong>Procedures</strong><span>Daily review, suspicious sign-ins, password spraying, and better alert rules.</span></a>
<a class="kb-card" href="operations/faq/"><strong>FAQ</strong><span>Too many alerts, missing logs, blocking addresses and backups of rules.</span></a>
<a class="kb-card" href="release-notes/"><strong>Changes to Know About</strong><span>Microsoft Sentinel leaves the Azure portal in March 2027.</span></a>
</div>

## From Log to Action

```d2
direction: down
a: "Servers, firewalls, cloud\nand security tools"
b: "Central log system (SIEM)"
c: "Rule finds something unusual"
d: "Can it be explained?" {shape: diamond}
e: "Close it, with the reason.\nImprove the rule if it keeps happening"
f: "Incident handling"
a -> b: send logs
b -> c
c -> d
d -> e: yes
d -> f: no, or not sure
```

## Look at These Every Day

- Open alerts, the most serious first
- **Sources that stopped sending logs.** No alerts can also mean no data
- New admin accounts and changes to admin groups
- Admin sign-ins at unusual times or from unusual places
- Security software that was turned off or can't clean something

## Windows Events

| Event | Log | Meaning |
|---|---|---|
| 4624 / 4625 | Security | Sign-in worked / failed |
| 4648 | Security | Someone used other credentials, for example with *Run as*. Often normal |
| 4720 | Security | User account created |
| 4728, 4732, 4756 | Security | Someone was added to a global, local or universal group |
| 4740 | Security | Account locked |
| 4771 / 4776 | Security, on domain controllers | Kerberos sign-in failed / NTLM password check, good or bad |
| 4698 | Security | Scheduled task created |
| 4697 | Security | Service installed |
| 7045 | **System** | Service installed |
| 1102 | Security | **The security log was cleared.** Always look into this |
| 4719 | Security | **The audit settings were changed.** Always look into this |

Some of these are recorded only if the audit policy asks for them. Check with `auditpol /get /category:*`.

```powershell
# Last 24 hours on this server. Run as administrator
$since = (Get-Date).AddHours(-24)
Get-WinEvent -FilterHashtable @{ LogName='Security'; Id=1102,4719,4720,4728,4732,4756,4698; StartTime=$since } |
  Select-Object TimeCreated, Id, Message
Get-WinEvent -FilterHashtable @{ LogName='System'; Id=7045; StartTime=$since } |
  Select-Object TimeCreated, Id, Message
```

"No events were found" is an error message here, but it can be good news.

## Linux

```bash
# Failed SSH passwords in the last hour, by address
sudo journalctl -u ssh -u sshd --since "1 hour ago" |
  grep 'Failed password' | grep -oE 'from [0-9a-fA-F.:]+' | sort | uniq -c | sort -rn | head

# Commands run with sudo today
sudo journalctl _COMM=sudo --since today | grep COMMAND

# New users, if auditd is running
sudo ausearch -m ADD_USER -ts this-week -i
```

## Which Logs First?

1. Domain controllers and cloud sign-ins
2. Security software on servers and computers
3. Firewalls, VPN and other systems reachable from the internet
4. vCenter, backup and storage systems. Attackers go there to stop you from recovering
5. DNS and web traffic

**Send logs to another system right away.** An attacker with admin rights can delete them on the server. Set the same time source everywhere, or events won't line up.

## When to Alert

There is no number that is right for everyone. Measure what is normal for two to four weeks, then choose. These need **no** limit, because one is enough: a cleared security log, a new member of *Domain Admins*, and any use of an emergency account.

## See also

- [Security Monitoring Procedures](operations/index.md)
- [Incident Handling](../incident-handling/index.md)
- [Microsoft: events to monitor](https://learn.microsoft.com/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor)
