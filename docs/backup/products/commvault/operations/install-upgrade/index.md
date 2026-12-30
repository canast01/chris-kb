---
tags:
  - commvault
  - operations
  - upgrade
description: "Upgrade Commvault to 11.44 in the right order: old clients first, then CommServe, Web Server, MediaAgents and the other clients."
---
# Commvault — Install and Upgrade

<div class="kb-summary">
How to upgrade to 11.44, in the right order, and how to install updates.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
o: "1. Clients on\n11.24 or older"
d: "2. DR backup"
c: "3. CommServe"
w: "4. Web Server,\nCommand Center"
m: "5. MediaAgents"
x: "6. Other\nclients"
o -> d -> c -> w -> m -> x
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** administrator in Commvault, root on the CommServe
- **Changes:** **an upgrade stops backups for some hours. You can't simply go back.** Plan it with everybody who may need a restore
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

For a new installation, see [Deploy](../../deploy/index.md).

## Which Way?

| You have | You do |
|---|---|
| 11.40 or 11.42 | Upgrade to 11.44 |
| 11.36 | Upgrade to 11.44 before June 2027. That's when its support ends |
| Service Pack 14 to 16 | First to 2022E (11.28), then further |
| Service Pack 13 or older | First to 11.24 or 11.26, then further |
| Main server on Windows | It can still be upgraded. Plan the move to Linux |

More: [Install updates](https://documentation.commvault.com/11.44/software/installing_commvault_software_updates.html) and [Upgrade the CommServe](https://documentation.commvault.com/11.44/commcell-console/upgrading_commserve_computer.html).

## Before the Upgrade

- [ ] **Find clients on 11.24 or older.** After the upgrade, they can't talk to the CommServe. Make a server group with the rule *client version v11, and feature release 24 or lower*. Upgrade these clients **first**
- [ ] **AVX:** the CommServe's processor offers it. See [the test](../../deploy/index.md#1-prepare)
- [ ] **Failover cluster:** SQL Server must be 2022 CU11 or newer on **all** nodes
- [ ] **Space:** the disk of the CommServe isn't nearly full
- [ ] **DR backup:** make a full one now. Check on the share that it's there. **A VM snapshot of the CommServe is no replacement**
- [ ] **Software:** download it to the CommServe before the day
- [ ] **Encryption keys** and the CommCell ID are written down
- [ ] **No jobs:** let running jobs end, then stop new ones
- [ ] The [health check](../health-checks/index.md) is clean

## Upgrade

1. **CommServe.** It may restart by itself, **even if you turned that off**
2. **Web Server and Command Center**, if they're on their own servers. The release must be the same as on the CommServe
3. **MediaAgents.** All MediaAgents that share a deduplication database need the **same release**. Do them on the same day
4. **Access nodes and other clients**, in small groups. Start with test servers

**Stop after step 1 if the CommServe has a problem.** The other servers can wait on their old version.

## After the Upgrade

- [ ] All services run: `commvault -all list`
- [ ] The version in Command Center is the new one
- [ ] All MediaAgents are online
- [ ] One backup, one copy, and **one restore** work
- [ ] A new DR backup is complete
- [ ] Jobs may run again

## If the CommServe Upgrade Fails

1. Save the logs, and open a case. See [Escalation](../../troubleshooting/escalation/index.md)
2. If support says to go back: install the **old** release on a clean server, and [recover from the DR backup](../backup-restore/index.md#recover-the-commserve)
3. Jobs that ran after the DR backup are then unknown to the CommServe

## Maintenance Releases

Install them within two weeks. They bring the security fixes. The order is the same: CommServe, MediaAgents, clients. You can make a schedule for the clients.

## Remove the Software

First [retire the server](../procedures/index.md#remove-a-server) in Command Center. If the software is still there:

=== "Linux"

    ```bash
    cvpkgrm -i all
    ```

=== "Windows"

    ```powershell
    .\Setup.exe /uninstall /silent
    ```

**This removes all Commvault software from this computer,** without another question. More: [Uninstall](https://documentation.commvault.com/11.44/software/uninstalling_software.html).

## See also

- [Release Notes](../../release-notes.md)
- [Known Issues](../../troubleshooting/known-issues.md)
- [Deploy](../../deploy/index.md)
