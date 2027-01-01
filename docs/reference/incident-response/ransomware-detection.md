---
tags:
  - security
  - incident-response
  - data-protection
description: "First actions when files are being encrypted: disconnect, call security, save evidence, protect the backups and restore only clean data."
---
# INC-003: Ransomware / Crypto Attack Detected

<div class="kb-summary">
Files are being encrypted, or a ransom note appears. Disconnect the systems, call security, protect the backups. Restore comes much later.

*Applies to: VMware, storage and backup environments*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Disconnect from\nthe network"
b: "Call security.\nUse the phone"
c: "Protect backups\nand snapshots"
d: "Save evidence"
e: "Find everything that\nis affected"
f: "Remove the attacker"
g: "Restore clean data\nto a separate network"
a -> b -> c -> d -> e -> f -> g
```

**This is a P1 from the first minute,** also at night, and also if you aren't sure.

## First Fifteen Minutes

1. **Disconnect the affected systems from the network.** Leave them switched on: the memory can hold evidence, and sometimes a key.
    - A VM: *Edit Settings*, then clear *Connected* at its network adapter
    - Many systems: ask the network team to cut them off at the switch
    - **Only if you can't disconnect a system,** switch it off ([CISA](https://www.cisa.gov/stopransomware/ive-been-hit-ransomware))
2. **Call the security team and your manager.** Use the phone. The attacker may read your mail and chat.
3. **Let security lead.** They tell you who else must know: management, lawyers, the insurer, the police, the data protection authority. Some of these have deadlines.
4. **Protect the backups.** Disconnect the backup server and the repositories if they aren't affected yet. Stop jobs that delete old restore points.
5. **Stop replication** if security agrees. It can copy the damage to the other site.
6. **Write down** every step with the time.

## Signs

- Many files get new names or endings, or can't be opened
- Notes that ask for money
- Snapshots or backups disappear, or somebody changed the backup jobs
- Very high write load on many VMs at once
- Alerts from the virus scanner, the storage or the backup software

## Don't

!!! danger "These mistakes can't be undone"
    - **Don't delete snapshots,** and don't go back to one. You would destroy evidence and newer data
    - **Don't clean up, scan or patch** affected systems before security has their copy
    - **Don't sign in to affected systems with an admin account.** The attacker can steal it
    - **Don't connect a backup** to a network where the attacker may still be
    - **Don't answer the attacker,** and don't pay, on your own. That's a decision for management, lawyers and the police

## Evidence

Security decides what they need. The steps for memory, disks and logs, with commands: [Save evidence](../../security/incident-handling/operations/procedures/index.md#save-evidence).

A VM snapshot **with memory** can help them, but it needs space on the datastore. Check that first, and ask.

## Which Copies Are Still Good?

| Copy | Check |
|---|---|
| Backups that can't be changed | Is the lock still active? When does it end? |
| Copies that are offline, such as tape | Keep them offline |
| Storage snapshots that are locked (Pure SafeMode, ONTAP SnapLock) | How long are they kept? Ask the vendor to help you keep them longer |
| Normal snapshots | The attacker may have deleted or changed them |

**Older than the first sign doesn't mean clean.** Attackers are often in the network for days or weeks before. Veeam can look for the [last clean restore point](../../backup/products/veeam/security/malware-detection/index.md#find-the-last-clean-restore-point).

## Restore

Only when security says that the attacker is out:

1. **Build a separate network** for the restore.
2. **Start with** Active Directory, DNS and vCenter. Everything else needs them.
3. **Restore as new VMs or volumes,** never over the old ones.
4. **Scan them** during the restore: [Secure Restore](../../backup/products/veeam/security/malware-detection/index.md#secure-restore).
5. **Change the passwords** of all admin and service accounts before you connect anything.
6. The app owner checks the data. Then you connect it.

## Verify

- [ ] Security has closed the way in
- [ ] All restored systems are scanned, and are patched
- [ ] Old passwords and keys no longer work
- [ ] New backups run, to a place that can't be changed
- [ ] The report is written: what happened, and what would have shown it earlier

## See also

- [Incident handling, step by step](../../security/incident-handling/operations/procedures/index.md)
- [Be ready before it happens](../../security/incident-handling/operations/index.md)
- [#StopRansomware Guide (CISA)](https://www.cisa.gov/stopransomware/ransomware-guide)
- [Incident playbooks](index.md)
