---
tags:
  - linux
  - troubleshooting
search:
  boost: 1.5
description: "How to get help from Red Hat or Canonical: save the logs before a restart, create an sos report, open the case, and how fast they answer."
---
# Linux — Escalation

<div class="kb-summary">
What to save before a restart, how to make an sos report, and how to open a case at Red Hat or Canonical.

*Applies to: RHEL 8 / 9 / 10 · Ubuntu 22.04 / 24.04 / 26.04 LTS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
s: "1. Stop changing things"
c: "2. Save the logs,\nbefore any restart"
r: "3. Make an sos report"
o: "4. Open the case"
p: "Production down?\nAlso call"
s -> c -> r -> o -> p
```

## Before you begin

- **Rights:** `root` or `sudo`
- **A contract with support.** Check it: `subscription-manager identity` on RHEL, `pro status` on Ubuntu
- **Ubuntu Pro alone isn't enough.** You need the version **with support** to open a case

!!! danger "Logs can contain secrets"
    An sos report holds settings, names and addresses, and sometimes passwords. Ask your security team what you may send. Use only the upload of the case, never email or chat. Was a password sent by mistake? Tell the security team at once, and change it.

## 1. Don't Make It Worse

| Don't | Do |
|---|---|
| Restart before you saved the logs | On many systems, the journal is only in memory, and **gone after a restart** |
| Run `fsck` on a disk that is in use | It can destroy data. Unmount it first |
| Install updates now | Wait until the cause is known |
| Delete files in `/var/crash` or `/var/log` | Support needs them. Is the disk full? Copy them away first |

## 2. Collect

```bash
mkdir -p /root/case && chmod 700 /root/case && cd /root/case
cat /etc/os-release > system.txt; uname -a >> system.txt
# Since the last start, and the time before it
journalctl -b 0 --no-pager > journal-now.txt
journalctl -b -1 --no-pager > journal-before.txt
dmesg -T > dmesg.txt
systemctl --failed > failed.txt
df -h > disk.txt; free -h > memory.txt
# Is there a memory dump of a crash?
ls -lh /var/crash/
# What was installed lately? First line RHEL, second line Ubuntu
dnf history | head -20
tail -40 /var/log/apt/history.log
```

**Then the sos report.** Support always asks for it. It takes some minutes, and the last lines show where the file is:

```bash
# Install it, if it's missing: dnf install sos, or apt install sosreport
sos report --batch
# The same, but hides names and addresses. Check the result, it isn't perfect
sos report --batch --clean
```

!!! warning "Ubuntu: don't use apport-collect for a case"
    `apport-collect` sends data to a bug report in the **public** bug tracker of Ubuntu. It makes no file for support ([manual](https://manpages.ubuntu.com/manpages/noble/man1/apport-collect.1.html)).

**Write down the story.** This saves the most time:

```text
System and kernel version:
Problem, in one sentence:
Started at (with time zone):
Last time it worked:
What changed in the 24 hours before:
What we tried, and what happened:
Who and what is affected:
```

## 3. Open the Case

=== "Red Hat"

    1. Sign in at [access.redhat.com/support/cases](https://access.redhat.com/support/cases/), and open a new case.
    2. Choose the product and version. Paste your story.
    3. Choose the severity, and upload the sos report.
    4. Severity 1 or 2? Also [call](https://access.redhat.com/support/contact/technicalSupport/).

    | Severity | Meaning | Premium | Standard |
    |---|---|---|---|
    | **1** | Business stands still | 1 hour, day and night | 1 business hour |
    | **2** | Works, but badly | 2 hours, day and night | 4 business hours |
    | **3** | Works, but something is wrong | 4 business hours | 1 business day |
    | **4** | A question | 8 business hours | 2 business days |

    Upload a file later: `sos upload <file>`. Source: [Red Hat](https://access.redhat.com/support/offerings/production/sla).

=== "Canonical (Ubuntu)"

    1. Sign in at [support-portal.canonical.com](https://support-portal.canonical.com/), and choose **New ticket**.
    2. Paste your story. Write how it hurts your company.
    3. Choose the severity, and upload the sos report.
    4. Severity 1? Also call. The number is in the portal.

    | Severity | Meaning | 24/7 | Weekday |
    |---|---|---|---|
    | **1** | Production is down | 1 hour | 4 hours |
    | **2** | Works, but badly | 2 hours | 8 business hours |
    | **3** | A small effect | 6 hours | 12 business hours |
    | **4** | A question | 12 hours | 24 business hours |

    Source: [Canonical](https://documentation.ubuntu.com/pro/support-overview).

The times are for the first answer, not for the repair.

## 4. It Goes Too Slowly

- Write in the case what the delay costs: people, orders, money
- Did it get worse? Ask for a higher severity
- **Call**, and ask for a manager
- One case for one problem. A second case only splits the information

## Is Your Version Still Supported?

| System | Normal support ends | Longer, for extra money |
|---|---|---|
| RHEL 10 | May 2035 | Yes |
| RHEL 9 | May 2032 | Yes |
| RHEL 8 | May 2029 | Yes |
| Ubuntu 26.04 | 2031 | Until 2036, with Pro |
| Ubuntu 24.04 | 2029 | Until 2034, with Pro |
| Ubuntu 22.04 | **2027** | Until 2032, with Pro |
| Ubuntu 20.04 | Ended 2025 | Until 2030, with Pro |

## Verify resolution

- [ ] `systemctl --failed` shows nothing
- [ ] No new errors: `journalctl -p err --since "1 hour ago"`
- [ ] The program works, tested by a person who uses it
- [ ] It still works after a planned restart
- [ ] The cause is written down, and who prevents it next time

## See also

- [Linux — Diagnostics](../diagnostics/index.md)
- [Linux — Common Issues](../common-issues/index.md)
