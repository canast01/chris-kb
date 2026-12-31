---
tags:
  - security
  - patch-compliance
search:
  boost: 1.5
description: "How to know which servers are missing security updates, how fast to install them, and what to do about servers you can't patch."
---
# Patch Compliance

<div class="kb-summary">
Patch compliance means knowing which servers are missing updates, and installing those updates in time. The steps are in Procedures.

*Applies to: Windows Server 2016 and later, Red Hat Enterprise Linux 8 and 9, and Ubuntu LTS*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="operations/"><strong>Procedures</strong><span>Find missing updates, test, approve, install, undo, and handle exceptions.</span></a>
<a class="kb-card" href="operations/faq/"><strong>FAQ</strong><span>Wrong reports, silent servers, clusters, automatic updates and evidence.</span></a>
<a class="kb-card" href="release-notes/"><strong>Changes to Know About</strong><span>The future of WSUS, and the new US rule for deadlines.</span></a>
</div>

## The Monthly Cycle

```d2
direction: down
a: "1. New updates are released"
b: "Is it being used in attacks,\nor very serious?" {shape: diamond}
c: "Emergency change:\nshort test, then install"
d: "2. Install on test servers"
e: "Any problems?" {shape: diamond}
f: "Hold the update. Look for a fix,\nand record an exception"
g: "3. Install in production,\none group at a time"
h: "4. Check: installed, restarted,\nservice works"
a -> b
b -> c: yes
b -> d: no
d -> e
e -> f: yes
e -> g: no
c -> h
g -> h
```

Microsoft releases its monthly security updates on the second Tuesday of the month. Linux updates come at any time, so check those at least every week.

## How Fast?

Your security policy decides. There is one table with examples and outside rules, so that the pages can't disagree: [How Fast to Fix](../vulnerability-management/index.md#how-fast-to-fix).

## Good Numbers to Follow

| Number | Why it matters |
|---|---|
| Servers with all updates that are past their deadline | This is the real compliance number |
| Servers that **haven't reported** for 7 days | They can look fine and be missing everything |
| Servers waiting for a restart | The update doesn't protect you until the restart |
| Open exceptions, and how many have ended | Old exceptions are forgotten risk |

**Compare the list with your server inventory.** A server that isn't in the patch tool is missing from the report, so the percentage looks better than it is.

## Tools

| Tool | Good for | Know this |
|---|---|---|
| WSUS | Windows, on your own network | Supported, but Microsoft no longer develops it. See [Changes to Know About](release-notes.md) |
| Microsoft Configuration Manager | Large Windows environments, with maintenance windows | Uses WSUS underneath |
| Azure Update Manager | Windows and Linux in Azure. Servers elsewhere need Azure Arc | Cloud service |
| `dnf`, `apt` | Linux | Use Ansible, Red Hat Satellite or similar for many servers |
| Vulnerability scanner | A second opinion | It also finds what the patch tool misses |

## See also

- [Patch Compliance Procedures](operations/index.md)
- [Vulnerability Management](../vulnerability-management/index.md)
- [Microsoft: WSUS overview](https://learn.microsoft.com/windows-server/administration/windows-server-update-services/get-started/windows-server-update-services-wsus)
