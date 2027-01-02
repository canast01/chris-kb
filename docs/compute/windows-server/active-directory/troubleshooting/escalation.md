---
tags:
  - troubleshooting
  - windows
search:
  boost: 1.5
description: "How to get help from Microsoft for Active Directory: what not to touch, what to collect with TSS, dcdiag and repadmin, and how to open the case."
---
# Active Directory — Escalation

<div class="kb-summary">
What to leave alone, what to collect, and how to open a case for Active Directory.

*Applies to: Windows Server 2019 / 2022 / 2025*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
s: "1. Stop changing things"
c: "2. Collect logs\nand write the story"
o: "3. Open the case"
p: "Production down?\nAlso call"
s -> c -> o -> p
```

## Before you begin

- **Rights:** Domain Admin, and for the whole forest Enterprise Admin
- **A login** for Microsoft support that is linked to your contract. Test it before you need it
- **Is a break-in possible?** Call your security team **first**. Don't clean up anything

!!! danger "Logs can contain secrets"
    Logs and query lists can hold passwords, keys and customer data. Ask your security team what you may send. Use only the upload of the case, never email or chat. Was a password sent by mistake? Tell the security team at once, and change it.

## 1. Don't Make It Worse

| Don't | Do |
|---|---|
| **Seize a role** (FSMO) while its server can come back | Repair the server, or *transfer* the role. Seize only if the old server **never** returns ([Microsoft](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/transfer-or-seize-operation-master-roles-in-ad-ds)) |
| Go back to a **VM snapshot** of a domain controller | Restore a real backup, or install a new one |
| Use a very old backup | It must be younger than the *tombstone lifetime*: 180 days, or 60 in old forests |
| Restart all domain controllers together | One at a time |
| Remove a server from the directory (*metadata cleanup*) that still runs | First make sure it's gone for ever |
| Change Group Policy while replication fails | Wait until it works again |

## 2. Collect

**The best way is Microsoft's own tool, TSS.** Download it from [Microsoft](https://learn.microsoft.com/en-us/troubleshoot/windows-client/windows-tss/introduction-to-troubleshootingscript-toolset-tss). For replication, run it on **both** servers at the same time, and make the error happen:

```powershell
.\TSS.ps1 -Scenario ADS_Auth
```

Source: [TSS for Active Directory](https://learn.microsoft.com/en-us/troubleshoot/windows-client/windows-tss/collect-data-analyze-troubleshoot-active-directory-scenarios).

**No time for that?** These commands only read:

```powershell
New-Item -ItemType Directory C:\temp -Force | Out-Null
# All domain controllers of the domain
dcdiag /a /v /f:C:\temp\dcdiag.txt
# Replication: who fails, and since when
repadmin /replsummary
repadmin /showrepl * /csv > C:\temp\replication.csv
# Who has the five roles?
netdom query fsmo
# Time. More than 5 minutes wrong, and Kerberos fails
w32tm /query /status
# Logs, on each server with problems
wevtutil epl System C:\temp\System.evtx
wevtutil epl "Directory Service" C:\temp\DirectoryService.evtx
```

**Sign-in problems?** Turn on the Netlogon log, make the error happen, and copy `C:\Windows\debug\netlogon.log`. **Then turn it off again** ([Microsoft](https://learn.microsoft.com/en-us/troubleshoot/windows-client/windows-security/enable-debug-logging-netlogon-service)):

```powershell
nltest /dbflag:0x2080ffff
nltest /dbflag:0x0
```

**Write down the story.** This saves the most time:

```text
Product and exact version:
Problem, in one sentence:
Started at (with time zone):
Last time it worked:
What changed in the 24 hours before:
What we tried, and what happened:
Who and what is affected:
```

## 3. Open the Case

1. Sign in at [engagecenter.microsoft.com](https://engagecenter.microsoft.com/). It replaced Services Hub in 2026 ([Microsoft](https://learn.microsoft.com/en-us/services-hub/support/faq)).
2. Choose the product: **Windows Server, Active Directory**. Describe the problem, and choose **Create support request**.
3. Title: what is broken, and for how many. Example: *DC03 does not replicate with DC01, error 8453. 200 people in Lyon cannot sign in*
4. Choose the severity, and write **why**. Paste your story.
5. Upload the files in the case.

**No contract?** You can buy help for one case there. That works only with a personal Microsoft account ([Microsoft](https://learn.microsoft.com/en-us/partner-center/benefits/mpn-benefits-technical-support)).

**How fast do they answer?** That depends on your contract. Look it up **now**, and write it in your emergency plan, with the phone number.

**Production is down?** Choose the highest severity, and also [call](https://support.microsoft.com/help/4051701/global-customer-service-phone-numbers). Somebody on your side must be reachable all the time.

## 4. It Goes Too Slowly

- Write in the case what the delay costs: people, orders, money
- Did it get worse? Ask for a higher severity
- With a Unified contract, call your Customer Success Account Manager

## Verify resolution

- [ ] `repadmin /replsummary` shows 0 failures
- [ ] `dcdiag` shows no failed tests
- [ ] `netdom query fsmo` shows five servers that run
- [ ] People at **each** site can sign in
- [ ] The Netlogon log is off
- [ ] The cause is written down, and who prevents it next time

## See also

- [Active Directory — Diagnostics](diagnostics.md)
- [Active Directory — Common Issues](common-issues.md)
