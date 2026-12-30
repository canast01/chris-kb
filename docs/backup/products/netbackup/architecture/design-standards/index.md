---
tags:
  - netbackup
  - architecture
description: "Rules for a safe NetBackup design: three copies, server sizes, MSDP memory, storage lifecycle policies, catalog protection and names."
---
# NetBackup — Design Standards

<div class="kb-summary">
Rules for a design that survives a failure, and an attack.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

## The Target

```d2
direction: right
c: "Clients"
m: "MSDP\nfirst copy"
o: "Second site\nor cloud"
w: "Locked copy\nWORM"
c -> m: "backup"
m -> o: "copy"
m -> w: "copy"
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

**Keep three copies, on two kinds of storage, one of them away from the site, and one that nobody can change.** This is a general rule, not a NetBackup limit.

## Sizes

What Cohesity [recommends for one primary server](https://docs.cohesity.com/docs/netbackup/11.3/27801100-174078332-0/v146051743-174078332):

| What | Limit |
|---|---|
| Catalog | Under 4 TB, on SSD if you can |
| Media servers | 50 or fewer |
| Tape drives, libraries and disk pools together | 1,500 or fewer |
| Jobs | One per second and client at most |

What an [MSDP server](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v25295647-173135000) needs:

| What | Value |
|---|---|
| CPU | At least 4 cores with 2.2 GHz. Better 8. For 64 TB, 8 are required |
| Memory, 8 to 32 TB of storage | 1 GB for each TB |
| Memory, more than 32 TB | More than 32 GB |
| Memory for [instant access](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v165999635-174078201) | At least 16 GB, and 500 MB more for each machine that runs from backup |

**One server for all?** Primary and MSDP on one machine is meant for small sites with fewer than 100 jobs a day.

## Copies

- Use a **storage lifecycle policy (SLP)** to make copies. Don't build copies with scripts
- For a second site with its own NetBackup, use **Auto Image Replication**. [Cohesity recommends it](https://docs.cohesity.com/docs/netbackup/11.3/39129704-174078323-0/v66816821-174078323) over copying the live catalog
- For a copy that attackers can't reach, look at an [isolated recovery environment](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v156688908-173135000)
- Keep the locked copy at least as long as you need to notice an attack. Many attacks stay hidden for weeks

## The Catalog

- Back it up **every day**, to storage other than the catalog's own disk
- Save the recovery file to a network share. **Never only on the primary server**
- Keep the passphrase outside NetBackup
- With media servers of different versions: write the catalog backup to a media server with **the same version as the primary**

Steps: [Protect the catalog](../../deploy/index.md#6-protect-the-catalog).

## Policies

| Rule | Why |
|---|---|
| One policy for one kind of data and one keep time | Easy to understand and to change |
| Pick virtual machines by a query, not by hand | New machines are protected without extra work |
| Don't start everything at the same time | A crowd of jobs waits for storage |
| Set a limit of jobs for each media server | New in 11.3. Protects a small server |
| Test a restore of each important system twice a year | Only a restore proves a backup |

## Names

Use names that show kind, site and keep time. An example, change it as you like:

| Thing | Pattern | Example |
|---|---|---|
| Policy | `<kind>_<what>_<keep>` | `vmw_prod_30d` |
| Storage unit | `<site>_<type>_<number>` | `ath_msdp_01` |
| SLP | `slp_<keep>_<copies>` | `slp_30d_2copies` |

**Use the full DNS name of each server from the start.** NetBackup ties certificates and backups to it. A change later is a lot of work.

## See also

- [Policies and Lifecycle Policies](../../operations/policies-lifecycles/index.md)
- [How It Works](../how-it-works/index.md)
- [Encryption](../../security/encryption/index.md)
- [Health Checks](../../operations/health-checks/index.md)
