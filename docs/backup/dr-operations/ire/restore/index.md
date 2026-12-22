---
tags:
  - dr
description: "Restore after ransomware: before you start, how to choose a recovery point, the order of systems, Active Directory, a SQL Server example, and the return to production."
---
# IRE — Restore

<div class="kb-summary">
Restore into the isolated environment, never straight into production. The security team must first know how the attacker got in, or it will happen again.
</div>

---

## Before you start

!!! danger "Protect the evidence and the backups first"
    Don't delete or reinstall the affected systems until the security team has what it needs. Stop **backup expiry and pruning** now: the only clean copy may be about to expire. Then disconnect the protected copy from everything except the recovery environment.

- [ ] The incident lead has decided to recover, and the insurer, legal team and authorities are informed as needed
- [ ] The [isolation](../isolation/index.md) was checked today
- [ ] The likely date of the first intrusion is known, even if only roughly

---

## Choose the recovery point

1. Ask the security team for the **earliest sign** of the attacker, not the time of the encryption.
2. For **systems**, use a copy from before that date, or rebuild them.
3. For **data**, use the newest copy that isn't encrypted or changed. Data from after the intrusion can be fine. Its owner has to check it.
4. If no copy is old enough, rebuild the system and import only the data.

So system and data may come from different dates. Write both down for each system.

---

## Order

```d2
direction: right

a: "1. Network,\nDNS, time"
b: "2. Active Directory,\nnew administrators"
c: "3. Management,\nbackup, security tools"
d: "4. Databases,\nfile services"
e: "5. Applications,\nmost important first"
f: "6. Users'\ncomputers"

a -> b -> c -> d -> e -> f
```

**Active Directory** decides about all other sign-ins, so it's the most critical step. Follow [Microsoft's forest recovery guide](https://learn.microsoft.com/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-guide) exactly. In short: restore **one** writable domain controller per domain in isolation, reset the administrator passwords and the `krbtgt` password **twice**, clean up the lost domain controllers, then install new ones. Never restore several old domain controllers side by side.

---

## Example: SQL Server

```sql
-- What's in the backup? Use the logical names in the next step
RESTORE FILELISTONLY FROM DISK = N'<path>\<full>.bak';

-- Restore under a new name. Without REPLACE, it can't overwrite an existing database
RESTORE DATABASE [<db>_recovered]
FROM DISK = N'<path>\<full>.bak'
WITH MOVE N'<logical_data>' TO N'D:\Data\<db>_recovered.mdf',
     MOVE N'<logical_log>'  TO N'L:\Log\<db>_recovered.ldf',
     NORECOVERY, STATS = 10;

-- Then every log backup in order, and stop just before the damage
RESTORE LOG [<db>_recovered]
FROM DISK = N'<path>\<log>.trn'
WITH NORECOVERY, STOPAT = N'<yyyy-mm-ddThh:mm:ss>';

-- Bring it online, then check it
RESTORE DATABASE [<db>_recovered] WITH RECOVERY;
DBCC CHECKDB (N'<db>_recovered') WITH NO_INFOMSGS;
```

After `RECOVERY`, you can't add more logs. If you stopped too early, start again. Logins, jobs and linked servers aren't in the database. Create them new, and don't copy unknown ones.

---

## Back to production

Only after [validation](../validation/index.md):

1. Production is rebuilt or cleaned, and the way in is closed.
2. All passwords, keys and certificates are new.
3. Monitoring and security tools run on the systems **before** users do.
4. Move systems in small groups, and watch each group before the next.
5. Start new backups at once, in a **new** chain. Keep the old ones as evidence.
6. Keep the recovery environment until the incident is closed.

---

## How long does it take?

Measure it in a test. A rough guess: **data size ÷ measured restore speed**. For example, 10 TB at 500 MB/s takes about 5.6 hours. Many restores at once share that speed. Scans, checks and approvals often take longer than the copy.

---

## Common problems

| Problem | Solution |
|---|---|
| The backup server itself is encrypted | Install a new one, then import its configuration backup and the protected copy |
| The backups are encrypted, and the key was in production | Keep a copy of the keys offline. **Check this today** |
| The database stays in "Restoring" | Apply the missing logs, or finish with `RESTORE DATABASE [<db>] WITH RECOVERY` |
| Restored servers can't sign in to the domain | Restore Active Directory first. A server's own password may be older than the domain's copy |
| Restored machines conflict with each other | Use one isolated network for each application |

---

## Sources

- [CISA: StopRansomware guide](https://www.cisa.gov/stopransomware/ransomware-guide)
- [Microsoft: Active Directory forest recovery, initial recovery](https://learn.microsoft.com/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-perform-initial-recovery)
- [Microsoft: RESTORE](https://learn.microsoft.com/sql/t-sql/statements/restore-statements-transact-sql)

## See also

- [IRE — Clean Room](../clean-room/index.md)
- [DR Runbooks](../../runbooks/index.md)
