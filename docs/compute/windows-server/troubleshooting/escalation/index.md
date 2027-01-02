---
tags:
  - troubleshooting
  - windows
description: "How to get help from Microsoft for Windows Server: what not to touch, how to keep the crash dump, what to collect, and how to open the case."
---
# Windows Server — Escalation

<div class="kb-summary">
What to leave alone, what to collect, and how to open a case for Windows Server.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Stop changing\nthings"
b: "2. Collect logs and\nwrite the story"
c: "3. Open the case"
a -> b -> c
```
## Before you begin

- **Rights:** administrator on the server
- **A login** for Microsoft support that is linked to your contract. Test it before you need it
- **Find your last good backup now.** You may need it soon

!!! danger "Logs can contain secrets"
    Logs, dumps and transcripts can hold passwords, keys and customer data. Ask your security team what you may send. Use only the upload of the case, never email or chat. Was a password sent by mistake? Tell the security team at once, and change the password.

## 1. Don't Make It Worse

| Don't | Do |
|---|---|
| Switch the server off while a **blue screen** still counts up | Wait for 100%, and let it restart by itself. Windows saves the memory first, and makes the dump file **during the next start** |
| Restart again and again | Restart once, if you must. Before that, collect what you can |
| Clear the event logs | Export them. They survive a restart |
| Install or remove updates just to try | Write down what was installed last. Then decide with Microsoft |
| `chkdsk /f` on a disk with problems | First make a backup. `chkdsk C: /scan` only looks for errors, while the server runs |

## 2. Collect

```powershell
$d = 'C:\temp\case'; New-Item -ItemType Directory $d -Force | Out-Null
wevtutil epl System "$d\System.evtx"
wevtutil epl Application "$d\Application.evtx"
systeminfo > "$d\systeminfo.txt"
Get-HotFix | Sort-Object InstalledOn -Descending | Out-File "$d\updates.txt"
msinfo32 /nfo "$d\msinfo.nfo"
# Dump files after a blue screen
Get-ChildItem C:\Windows\MEMORY.DMP, C:\Windows\Minidump -ErrorAction SilentlyContinue
```

**Copy `MEMORY.DMP` to another disk.** The next crash normally overwrites it.

**No dump file?** Look at **System → Advanced system settings → Startup and Recovery**. *Automatic memory dump* is the normal setting. The disk C: needs enough free space.

**Microsoft often asks for its own tool, TSS.** It collects what fits the problem. Read [how to use it](https://learn.microsoft.com/en-us/troubleshoot/windows-client/windows-tss/introduction-to-troubleshootingscript-toolset-tss).

**Write down the story.** This saves the most time:

```text
Windows version and build:
Problem, in one sentence:
Started at (with time zone):
Last time it worked:
What changed in the 24 hours before:
What we tried, and what happened:
Who and what is affected:
```

## 3. Open the Case

1. Sign in at [engagecenter.microsoft.com](https://engagecenter.microsoft.com/). It replaced Services Hub in 2026 ([Microsoft](https://learn.microsoft.com/en-us/services-hub/support/faq)).
2. Choose the product: **Windows Server**, and your version.
3. Title: what is broken, and for how many. Example: *Windows Server 2022: file server restarts with a blue screen every hour, 50 people can't work*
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

- [ ] The server also works **after a restart**
- [ ] No new critical events, and no new dump files
- [ ] The program works, tested by a person who uses it
- [ ] The backup runs again
- [ ] The cause is written down, and who prevents it next time

Source: [Microsoft, blue screens and dumps](https://learn.microsoft.com/en-us/troubleshoot/windows-server/performance/troubleshoot-stop-errors-best-practices-dump-configuration-recommendations).

## See also

- [Windows Server — Diagnostics](../diagnostics/index.md)
- [Windows Server — Common Issues](../common-issues/index.md)
- [Active Directory — Escalation](../../active-directory/troubleshooting/escalation.md)
