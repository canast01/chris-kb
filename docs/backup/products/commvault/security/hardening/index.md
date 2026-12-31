---
tags:
  - commvault
  - security
description: "Protect Commvault against attackers: locked copies, separate accounts, ransomware protection on MediaAgents, network, updates and alerts."
---
# Commvault — Hardening

<div class="kb-summary">
What protects your backups best, in the right order.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: down
a: "Attacker with a\nstolen password"
m: "Two-factor"
r: "Few rights"
s: "Second person\nmust approve"
l: "Locked copy"
a -> m -> r -> s -> l
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a CommCell administrator, root on the MediaAgents, and the owner of the storage
- **Changes:** **some steps can't be undone,** mainly the locks. Read the warnings
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

## The List, Best First

- [ ] **1. A locked copy** in another place. See [below](#locked-copies)
- [ ] **2. Two-factor** for all, also in your identity provider. See [Authentication](../authentication/index.md)
- [ ] **3. A second person** must approve deletions. See [Access Control](../access-control/index.md#a-second-person-must-approve)
- [ ] **4. A DR backup** in another place, and in the cloud. See [Recover the CommServe](../../operations/backup-restore/index.md#prepare-it-now-not-on-that-day)
- [ ] **5. Updates:** the newest maintenance release within two weeks
- [ ] **6. Not in your AD domain:** if someone takes over the domain, they mustn't get the backup servers too
- [ ] **7. Network:** only the [ports that are needed](../../architecture/ports.md). Command Center isn't on the internet
- [ ] **8. Ransomware protection** is on for each MediaAgent
- [ ] **9. Logs** go to your SIEM
- [ ] **10. Restore tests** each month

**Security IQ** in Command Center shows what is missing: [Security IQ dashboard](https://documentation.commvault.com/11.44/software/security_iq_dashboard.html). More: [Commvault's advice against ransomware](https://documentation.commvault.com/11.44/commcell-console/best_practices_for_ransomware_protection.html).

## Locked Copies

There are two kinds, and they aren't the same:

| | Compliance lock | Storage lock |
|---|---|---|
| Where is the lock? | In Commvault | **In the storage itself** |
| Stops a Commvault administrator | Yes | Yes |
| Stops someone with the cloud account or a login to the storage | **No** | **Yes** |
| Costs more space | No | Yes |

**Use Storage lock for the second copy.**

**For Amazon S3:**

1. Make a **new bucket** with *Object Lock*. Don't set a default retention on the bucket
2. Add a lifecycle rule that removes old versions
3. In Command Center: **Manage > Storage > Cloud**, open it, **Configuration > Immutability > Storage lock**
4. Choose the time. Type `Confirm`

!!! danger "Nobody can shorten it later"
    Not you, not Commvault, not Amazon. Test with a **new bucket and a few days** first. Look at the cost. Then do the real one.

**Good to know:**

- If the storage has a longest allowed lock time, set it to **at least 20 days more** than the retention in Commvault
- Put **no** backups of the deduplication database or of the index on a locked copy
- With *Flex lock*, watch the deduplication database: if it's offline for **more than 5 days**, its backups stop

More: [Storage lock](https://documentation.commvault.com/11.44/software/configuring_storage_lock.html), [locks for disk storage](https://documentation.commvault.com/11.44/software/configuring_immutability_on_disk_libraries.html), [Compliance lock](https://documentation.commvault.com/11.44/software/manage_compliance_lock_on_storage.html), [advice](https://documentation.commvault.com/11.44/software/recommendations_for_worm_storage.html). For Data Domain: [Retention Lock](https://documentation.commvault.com/11.44/software/enabling_worm.html).

## Ransomware Protection on MediaAgents

It lets only Commvault write to the backup folders.

**Windows:** it's on by itself. If someone turns it off on a MediaAgent with disk storage, it comes back after 24 hours. See [Windows](https://documentation.commvault.com/11.44/software/enabling_ransomware_protection_on_windows_mediaagent.html).

**Linux:** you must turn it on. It uses SELinux.

1. Check [the requirements](https://documentation.commvault.com/11.44/software/system_requirements_for_ransomware_protection.html)
2. Put the MediaAgent into [maintenance mode](../../operations/procedures/index.md#work-on-a-mediaagent)
3. Save the list of mounts, look up the instance, and stop the services:

    ```bash
    cp /etc/fstab /etc/fstab.backupfile
    commvault -all status
    commvault -all stop
    ```

4. Turn it on, then restart the server:

    ```bash
    cd /opt/commvault/MediaAgent64
    ./cvsecurity.py enable_protection -i Instance001
    reboot
    ```

5. After the restart:

    ```bash
    cd /opt/commvault/MediaAgent64
    ./cvsecurity.py restart_cv_services -i Instance001
    ```

6. Turn maintenance mode off. Test a backup and a restore

**It doesn't protect** the deduplication database, the index, or cloud storage. A share on NFS needs an extra step. **Before each update of the kernel or the system,** pause the protection. The commands are in the [considerations](https://documentation.commvault.com/11.44/software/considerations_for_ransomware_protection.html). All steps: [Linux](https://documentation.commvault.com/11.44/software/configuring_ransomware_protection_for_linux_mediaagent.html).

## Antivirus

Leave Commvault's folders out of the live scan, or backups become slow, and files can be locked. Use **exactly** Commvault's lists: [CommServe](https://documentation.commvault.com/11.44/commcell-console/antivirus_exclusions_for_commserve_server.html), [Linux](https://documentation.commvault.com/11.44/software/antivirus_exclusions_for_linux.html). Don't turn the antivirus off completely.

## Sessions

In the old CommCell Console, a session never ends by itself. Set a time: [Inactive sessions](https://documentation.commvault.com/11.44/commcell-console/setting_time_out_period_for_inactive_sessions.html).

## Security Notices

Commvault publishes holes here: [Security advisories](https://documentation.commvault.com/securityadvisories/). Look each week, or ask your security team to follow it.

## See also

- [Cyber Resilience](../cyber-resilience/index.md)
- [Access Control](../access-control/index.md)
- [Encryption](../encryption/index.md)
- [Release Notes](../../release-notes.md)
