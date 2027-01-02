---
tags:
  - security
description: "A simple template for a data retention policy: how long to keep what, when to stop deleting, how logs disappear too early, and how to erase media."
---
# Data Retention Policy

<div class="kb-summary">
How long do we keep which data, and who may delete it? A template to fill in.

*Applies to: any company. This is not legal advice: your legal team decides the times*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Time is over"
b: "Legal hold?"
c: "Owner says yes,\nin writing?"
e: "Delete, and\nkeep proof"
k: "Keep it"
a -> b
b -> c: "no"
c -> e: "yes"
b -> k: "yes, or not sure"
c -> k: "no"
```
!!! danger "Not sure? Don't delete"
    Deleted data doesn't come back. Backups, copies and archives count too.

## Before you begin

- **Who decides:** legal and compliance decide the times. IT only carries them out
- **Access:** an account that may change the settings
- **Way back:** save the old settings. **A shorter time deletes data, often at once**

## Fill In This Table

| Data | Keep for | Who decides | Where |
|---|---|---|---|
| Security logs | ___ | security, legal | SIEM |
| Contracts, invoices | ___ | finance, legal | |
| Personnel files | ___ | HR, legal | |
| E-mail | ___ | legal | |
| Backups | ___ | IT, legal | backup system |

The right times depend on your country and your business. We don't suggest any here.

**Two rules that always help:**

- **Not longer than needed.** For personal data, laws such as GDPR can demand that you delete it
- **A backup isn't an archive.** It's for getting systems back, not for searching after ten years

## Legal Hold

A lawsuit or an investigation can mean that **nothing** may be deleted, even if its time is over.

1. Legal tells you in writing: who, which data, from when to when
2. Stop **every** automatic deletion for it: e-mail, files, logs, backups, snapshots
3. Write down what you stopped, where and when
4. Only legal ends it. Then the normal times count again

**Microsoft 365:** use a hold in *Microsoft Purview eDiscovery*. Legal and the Microsoft 365 team do this together.

!!! warning "Immutable backups aren't a legal hold"
    *Immutable* only means: can't be deleted **until a certain day**. After that, the normal deletion goes on. An older version of this page mixed this up. Ask your backup team how to keep these backups longer, for example as an export to another place.

## Logs Can Disappear Too Early

**Splunk** deletes old data when **one of two** limits is reached: the time **or the size**. The size limit is 500,000 MB per index if you don't set it. So "keep for 2 years" can end after a few weeks.

```ini
[security_logs]
homePath   = $SPLUNK_DB/security_logs/db
coldPath   = $SPLUNK_DB/security_logs/colddb
thawedPath = $SPLUNK_DB/security_logs/thaweddb
# 2 years, in seconds
frozenTimePeriodInSecs = 63072000
# Work this out: MB per day x 730 days, and some extra
maxTotalDataSizeMB = <size-in-MB>
# Without this line, old data is deleted. With it, it's moved here
coldToFrozenDir = <archive-folder>
```

Nobody cleans up the archive folder for you. Its data needs an end date too. Source: [Splunk](https://help.splunk.com/en/splunk-enterprise/administer/manage-indexers-and-indexer-clusters/10.4/back-up-and-archive-your-indexes/set-a-retirement-and-archiving-policy).

**Windows and Linux** only keep logs for a short time on the computer itself. Send them to a central place: [Log Retention](../../operations/log-retention/index.md).

**Test it:** once a quarter, search for the **oldest** entry. Is it as old as your policy says?

## Delete Safely

1. No legal hold. Look it up, don't guess
2. The data owner says yes, in writing
3. Look for copies: snapshots, replicas, backups, archives, test systems
4. A second person checks the name or serial number
5. Delete, and keep the proof

## Erase Disks and Tapes

The guide for this is **NIST SP 800-88 Revision 2**, from September 2025. Revision 1 is withdrawn.

| Level | Means | Afterwards |
|---|---|---|
| **Clear** | written over once, with normal commands | can be used again |
| **Purge** | the special erase of the drive, or its key destroyed | normally can be used again |
| **Destroy** | shredded, melted or burned | gone |

- **Once is enough.** Writing over it 3 or 7 times is an old rule
- **SSD and NVMe:** writing zeros doesn't reach every cell. Use the erase function of the maker
- **A strong magnet (degaussing)** doesn't work on SSDs, and for NIST it isn't *Destroy*
- **One LUN on a storage system:** ask the maker. Zeros don't prove that every copy is gone. PowerMax: [read this first](../../../storage/products/dell/powermax/operations/procedures.md#before-any-powermax-change)
- **Cloud:** you can't touch the disk. Delete the data **and** the key, if the key is yours
- **Another company does it:** ask for a certificate with the **serial numbers**

Source: [NIST SP 800-88 Rev. 2](https://csrc.nist.gov/pubs/sp/800/88/r2/final).

## Exceptions

| What | Who must agree |
|---|---|
| Keep longer | data owner and security |
| Delete earlier | data owner **and** legal |
| Delete during a legal hold | **nobody can allow this.** Ask legal |

Write down who, when, why, and until when.

## Verify

- Every line in the table has a time and a name
- The oldest log entry is as old as the policy says
- A list shows all legal holds, and somebody checks it every quarter

## See also

- [Data Classification](../data-classification/index.md)
- [Data Governance](../data-governance/index.md)
- [Log Retention](../../operations/log-retention/index.md)
