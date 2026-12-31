---
tags:
  - operations
  - security
description: "Review security alerts, handle a suspicious sign-in or password spraying, improve and add alert rules, and report, with Sentinel and Splunk examples."
---
# Security Monitoring — Procedures

<div class="kb-summary">
How to go through alerts, react to suspicious sign-ins, and make alert rules better.

*Applies to: Microsoft Sentinel, Microsoft Entra ID, Active Directory and Splunk Enterprise*
</div>

## Before you begin

- **Know who decides.** Blocking an account or a server can stop a business service. Agree beforehand who may do it at night
- **Have a second way to talk.** If mail may be compromised, use the phone
- **Don't clean up first.** Deleting files or restarting a server can destroy evidence
- **Field names:** in Splunk they depend on your add-ons. Change the examples to match

## Review Alerts Every Day

```d2
direction: down
a: "Did all sources send logs?" {shape: diamond}
b: "Fix that first"
c: "Open the most serious alert"
d: "Known, and proven harmless?" {shape: diamond}
e: "Close it with the reason"
f: "Investigate"
g: "Signs of an attack?" {shape: diamond}
h: "Start incident handling"
a -> b: no
b -> c
a -> c: yes
c -> d
d -> e: yes
d -> f: no
f -> g
g -> h: yes
g -> e: no
```

In Sentinel, this shows computers that sent logs in the last week but not in the last day:

```kql
Heartbeat
| where TimeGenerated > ago(7d)
| summarize LastSeen = max(TimeGenerated) by Computer
| where LastSeen < ago(1d)
```

## Investigate an Alert

1. **What** happened, on which system, with which account, and when?
2. Is it normal for this account? Compare it with the last 30 days.
3. What happened **just before and just after**?
4. Has the same address, file or account been seen elsewhere?
5. Ask the person or the system owner. Use a phone number you already have, not one from the message.
6. Write down what you see, with times and time zone.

**Not sure?** Pass it on. A false alarm costs less than a missed attack.

## A Suspicious Sign-In

1. Look at the account's sign-ins:

```kql
SigninLogs
| where TimeGenerated > ago(30d)
| where UserPrincipalName =~ "user@example.com"
| project TimeGenerated, ResultType, Location, IPAddress, AppDisplayName, ClientAppUsed, DeviceDetail
| order by TimeGenerated desc
```

2. Call the person. Was it them? VPNs and phones can show the wrong country.
3. **It wasn't them, or you can't reach them and it looks bad?** Block the account first, then end its sessions:

```powershell
# Cloud account
Connect-MgGraph -Scopes 'User.EnableDisableAccount.All','User.RevokeSessions.All'
Update-MgUser -UserId 'user@example.com' -AccountEnabled:$false
Revoke-MgUserSignInSession -UserId 'user@example.com'

# Account from your own Active Directory: block it there too
Disable-ADAccount -Identity '<user name>'
```

!!! warning "This stops the person's work"
    Don't use it on a service account or an emergency account without asking its owner. Access that is already open can go on for a while, often up to an hour.

4. Look for what an attacker leaves behind: new MFA methods, mail forwarding rules, new app permissions and new devices. **Remove these before you turn the account on again.**
5. Set a new, random password and give it to the person by phone or face to face. Never use one from a document. For an account in your own Active Directory, Microsoft recommends changing it **twice**.
6. Did they get in? Start [Incident Handling](../../incident-handling/index.md).

## Many Failed Sign-Ins

| What you see | Probably |
|---|---|
| One address, many accounts, a few tries each | Password spraying |
| One account, very many tries | Password guessing, or an old password saved somewhere |
| Failures from your own server | A service or task with an old password, or a compromised server |

```kql
// Wrong password for many accounts from one address
SigninLogs
| where TimeGenerated > ago(1h)
| where ResultType == "50126"
| summarize Accounts = dcount(UserPrincipalName), Tries = count() by IPAddress
| where Accounts > 10
| order by Accounts desc
```

```text
index=wineventlog EventCode=4625 earliest=-1h
| stats dc(user) as accounts count by src_ip
| where accounts > 10
| sort - accounts
```

**If it's spraying:**

1. **Did any sign-in from that address work?** That matters most. Look for `ResultType` `"0"`. Also look for `"50074"` and `"50076"`: the password can be right, and only MFA stopped the attacker.
2. Block those accounts and change their passwords, as above.
3. Block the address: on the firewall for your own systems, or with a Conditional Access named location for Microsoft Entra ID. Attackers change addresses, and an address can belong to a shared VPN, so this alone isn't enough.
4. Check that MFA is required, and that old sign-in methods without MFA are blocked.

**Don't lock all the accounts that were tried.** That does the attacker's work and stops your users.

## Improve a Noisy Rule

1. Look at 30 days of its alerts. Which account, server or program causes most of them?
2. **Fix the cause** if you can, such as a task with an old password.
3. If it's really harmless, make a **narrow** exception: this account **and** this server **and** this action. An exception for a whole account or network gives an attacker a place to hide.
4. Test that the rule still finds the bad case.
5. Record who, why, and when to look at it again.

## Add a Rule

1. Start with one question, for example "Was a new account made an admin within an hour?"
2. Check that you collect the events it needs.
3. Try the search on old data:

```kql
SecurityEvent
| where TimeGenerated > ago(7d) and EventID == 4720
| project Created = TimeGenerated, NewUser = TargetUserName, TargetSid
| join kind=inner (
    SecurityEvent
    | where TimeGenerated > ago(7d) and EventID in (4728, 4732, 4756)
    | project Added = TimeGenerated, GroupName = TargetUserName, MemberSid, AddedBy = SubjectUserName
  ) on $left.TargetSid == $right.MemberSid
| where Added between (Created .. (Created + 1h))
```

4. Make a test event in a **test** system, and check that the alert arrives.
5. Run it without automatic actions for a week or two.
6. Write down what to do when it fires. An alert without a next step is noise.

## Report Every Month

Sentinel adds a new row each time an incident changes. Without `arg_max`, you count the same incident many times:

```kql
SecurityIncident
| where TimeGenerated > ago(30d)
| summarize arg_max(TimeGenerated, *) by IncidentNumber
| where CreatedTime > ago(30d)
| summarize Incidents = count() by Severity, Status, Classification
```

In Splunk, use **Export** above the search results. The `outputcsv` command writes only to a folder on the Splunk server, and Splunk Cloud Platform doesn't have it.

Show how long it took to notice and to react, which sources were missing, and which rules were changed. The number of alerts alone says little.

## Verify

- [ ] All important sources sent logs in the last day
- [ ] No serious alert is open without an owner
- [ ] A test event creates an alert, and someone sees it
- [ ] Every exception has a reason and a date

## See also

- [Security Monitoring](../index.md)
- [Security Monitoring FAQ](faq.md)
- [Microsoft: password spray investigation](https://learn.microsoft.com/security/zero-trust/security-operations-playbook-password-spray)
- [Microsoft: revoke user access](https://learn.microsoft.com/entra/identity/users/users-revoke-access)
- [Microsoft: Sentinel incident metrics](https://learn.microsoft.com/azure/sentinel/manage-soc-with-incident-metrics)
- [Splunk: outputcsv](https://docs.splunk.com/Documentation/Splunk/latest/SearchReference/Outputcsv)
