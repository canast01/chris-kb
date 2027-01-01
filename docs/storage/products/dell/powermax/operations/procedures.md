---
tags:
  - dell
  - operations
description: "Dell PowerMax procedures: safety steps, pre- and post-change checks, and host provisioning with storage, initiator and port groups and masking views, from Dell's SE 10.5 guide."
---
# PowerMax — Procedures

<div class="kb-summary">
PowerMax procedures with SYMCLI commands from Dell's Solutions Enabler 10.5 guide: safety steps before any change, checks before and after, and provisioning a host (storage group, initiator group, port group, masking view). SnapVX and SRDF changes point to their own guides.

*Applies to: PowerMax 2500 / 8500*
</div>

## Before you begin

<!-- b1-pm2 -->
Commands come from Dell's **Solutions Enabler 10.5 Array Controls and Management CLI User Guide**. Nothing was run on
a real array. Read the safety steps below before any change.

## Before Any PowerMax Change

These are general safety steps. The snapshot rules come from Dell's **Solutions Enabler 10.0
TimeFinder SnapVX guide**, so check the guide for your version. Nothing here was run on a
real array.

1. Match the **array ID, device IDs, WWNs, storage group, masking view, hosts and owner**. A
   name alone isn't enough. Check whether anything shares them with another host or cluster.
2. Check snapshots, linked targets, restores, clones, SRDF and backups. For anything that
   uses SRDF, follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change)
   too.
3. Check for legal holds. Make sure there's a **tested backup** that the change can't damage.
4. Save the current settings, plan how to recover, and get approval. Have a second person
   check each target.
5. Use Dell's steps for your exact version, **one at a time**. Don't skip prompts or use
   force. **If anything unexpected happens, stop** and contact Dell Support.
6. Check the array, every host path and the app before the next step. **Never write to a disk
   to test it.**

| Action | Risk |
|---|---|
| **Delete or change access** | A masking view, host group or port group may be shared. **One change can stop several live hosts.** Don't delete one because its name is taken or it's in use |
| **Link or relink a snapshot** | Any data that's **only on the target is lost** |
| **Restore a snapshot** | It copies old data back to the **original devices**. A device that wasn't in the snapshot becomes Not Ready. Unmount it from the hosts first, and protect newer data |
| **Terminate a snapshot** | It might be your only recovery copy. Dell says it can't have linked targets or a restore session. **Don't remove those just so you can delete it** |
| **Use a secure snapshot** | Its expiry can be extended, but **not shortened**. You can't delete it early without Dell Support. **It keeps using space** |
| **Delete or wipe a device or drive** | **You may not be able to get the data back** |

## Checks Before and After a Change

Run these before the change and again afterwards, and compare:

```text
symcfg list -v -sid <SymmID>
symcfg list -dir all -sid <SymmID>
symcfg -sid <SymmID> list -srp -detail
symrdf list -sid <SymmID>
symsnapvx -sid <SymmID> list
symevent list -sid <SymmID> -start <hh:mm> -end <hh:mm> -v
```

Also check every host's paths with its multipathing tool, and that the application owners confirm the service.

## Provision Storage to a Host

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Check SRP capacity"
n_b: "Storage group"
n_c: "Initiator group"
n_d: "Port group"
n_e: "Masking view"
n_f: "Host rescan"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
n_e -> n_f
```

Creating and changing groups and views **changes the array**. Follow the safety steps above.

**Step 1: Check Capacity**

```text
symcfg -sid <SymmID> list -srp -detail
symcfg -sid <SymmID> list -sl -detail -all
```

**Step 2: Create the Storage Group**

```text
symsg -sid <SymmID> create <SgName> -sl <SLName> -srp <SRPName>
symsg -sid <SymmID> -sg <SgName> add dev <dev>
```

**Step 3: Create the Initiator Group**

```text
symaccess -sid <SymmID> create -name <IgName> -type initiator -wwn <wwn>
symaccess -sid <SymmID> -name <IgName> add -type initiator -wwn <second-wwn>
```

**Step 4: Create the Port Group**

```text
symaccess -sid <SymmID> -name <PgName> -type port create -dirport <Dir>:<Port>,<Dir>:<Port>
```

On PowerMaxOS 10, add `-protocol <NVME_FC | SCSI_FC>`. Use ports on more than one director.

**Step 5: Create the Masking View**

```text
symaccess -sid <SymmID> create view -name <MvName> -sg <SgName> -pg <PgName> -ig <IgName>
```

**Step 6: Check on the Array and the Host**

```text
symaccess -sid <SymmID> show view <MvName> -detail
symaccess list logins -sid <SymmID>
```

Rescan on the host and check every path.

## Investigate Host Access

```text
symaccess -sid <SymmID> list view
symaccess -sid <SymmID> show <IgName> -type init -detail
symaccess list logins -sid <SymmID>
symaccess -sid <SymmID> list no_assignments
```

## SnapVX and SRDF

Snapshot and SRDF actions can overwrite or remove data. Use the SnapVX and SRDF guides for your version, the safety
steps above, and for SRDF the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).
See also [Backup and Restore](backup-restore.md).

## Verify

- The masking view shows the expected storage group, initiators and ports
- The host sees every device on all expected paths
- The checks after the change match the checks before it

---

## See also

- [Powermax — Health Checks](../health-checks/)
- [Powermax — CLI Reference](../cli-reference/)
- [Powermax — Common Issues](../../troubleshooting/common-issues/)
