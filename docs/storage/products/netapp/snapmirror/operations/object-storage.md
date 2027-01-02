---
tags:
  - netapp
  - operations
description: "Two different SnapMirror features for object storage: SnapMirror Cloud for volumes, and SnapMirror S3 for buckets. Targets, licenses, takeover and restore."
---
# SnapMirror — Cloud and S3

<div class="kb-summary">
Back up volumes to object storage, and copy ONTAP S3 buckets to another place.

*Applies to: ONTAP 9.20.1 · Older releases where a line says so*
</div>

```d2
direction: down
v: "ONTAP volume"
o: "Object storage"
b: "ONTAP S3 bucket"
t: "Another bucket"
v -> o: "SnapMirror Cloud"
b -> t: "SnapMirror S3"
```

!!! note "What was checked"
    The facts come from NetApp's ONTAP 9 guides, read in December 2026. **Nothing was run on a real cluster.** Each section links to its source. Try everything on test clusters first.

## Before you begin

- **Access:** a cluster administrator. For a cloud target also the access key of the bucket
- **Changes:** a copy doesn't change your data. **A takeover makes the source bucket read-only**
- **Secrets:** don't type a secret key in a command, because it can stay in logs. Use System Manager for this step

## Two Names That Sound the Same

| | SnapMirror Cloud | SnapMirror S3 |
|---|---|---|
| **Protects** | **Volumes** with files or LUNs | **Buckets** in ONTAP S3 |
| **From** | ONTAP 9.8 | ONTAP 9.10.1 |
| **Copies** | Snapshots, only the changes | Objects, all the time |
| **Old versions** | Yes, that's its purpose | It isn't a set of snapshots |
| **Can take over?** | No. You restore | Only between ONTAP systems |

Source: [SnapMirror Cloud](https://docs.netapp.com/us-en/ontap/concepts/snapmirror-cloud-backups-object-store-concept.html), [SnapMirror S3](https://docs.netapp.com/us-en/ontap/s3-snapmirror/index.html)

## SnapMirror Cloud: How to Use It

You need a program that controls it:

| Tool | Targets |
|---|---|
| **NetApp Backup and Recovery**, in the NetApp Console | Amazon, Azure, Google, StorageGRID |
| **System Manager** | **Only StorageGRID and ONTAP S3** |
| **Backup software of a partner** | Ask the vendor |

- **From 9.19.1,** System Manager can't control NetApp Backup and Recovery any more. Use the NetApp Console
- **From 9.20.1,** you can restore a FlexVol volume in place, and only the changes come back
- **Up to 100 buckets** for each cluster from 9.19.1. Before: 6
- NetApp gives its programming interface mostly to backup partners

Source: [SnapMirror Cloud](https://docs.netapp.com/us-en/ontap/data-protection/cloud-backup-with-snapmirror-task.html), [NetApp Backup and Recovery](https://docs.netapp.com/us-en/ontap/data-protection/cloud-backup-using-cbs-task.html)

## SnapMirror Cloud: Licenses

If you use System Manager, you need three things:

1. The *SnapMirror* license
2. The *SnapMirror cloud* license. It's in the **ONTAP One Compatibility** bundle, **not** in normal ONTAP One. Ask your NetApp contact
3. A *SnapMirror cloud API* key, from the NetApp support site

**Order them early.** Check what you have under **Cluster > Settings > Licenses**.

Source: [Cloud license](https://docs.netapp.com/us-en/ontap/data-protection/install-snapmirror-cloud-license-task.html)

## SnapMirror S3: Targets

| Target | Can take over | Backup and restore |
|---|---|---|
| ONTAP S3, same or another cluster | Yes | Yes |
| Cloud Volumes ONTAP | Yes | Yes |
| StorageGRID | **No** | Yes |
| Amazon S3 | **No** | Yes |

The default policy is **Continuous**. Its target is to lose at most **1 hour** of data.

Source: [SnapMirror S3](https://docs.netapp.com/us-en/ontap/s3-snapmirror/index.html)

## SnapMirror S3: Set It Up

1. Both clusters run 9.10.1 or newer. The clusters and SVMs are [connected](../deploy/index.md)
2. Check that the **root** user of S3 has a key on both SVMs

    ```bash
    vserver object-store-server user show
    ```

    !!! danger "Never make a new root key if one exists"
        All programs and all copies with the old key stop working.

3. Install the CA certificates of the S3 servers on both sides
4. **Storage > Buckets**, choose the bucket, then **Protect**
5. Choose the target, and **Save**
6. Check it on the command line:

    ```bash
    snapmirror show -policy-type continuous -fields status
    ```

Official help: [NetApp, create remote mirror new bucket](https://docs.netapp.com/us-en/ontap/s3-snapmirror/create-remote-mirror-new-bucket-task.html).

Source: [Copy to another cluster](https://docs.netapp.com/us-en/ontap/s3-snapmirror/create-remote-mirror-new-bucket-task.html), [Copy to the cloud](https://docs.netapp.com/us-en/ontap/s3-snapmirror/create-cloud-backup-existing-bucket-task.html)

## SnapMirror S3: Take Over

**Prepare this before a disaster:** users, groups and policies are **not copied**. Make them on the other side now. If the programs should keep their keys, enter the same keys there.

Then, on the **destination** cluster:

```bash
snapmirror failover start -destination-path svm1_dr:/bucket/<bucket_name>
snapmirror show -fields status
```

Official help: [NetApp, takeover remote destination](https://docs.netapp.com/us-en/ontap/s3-snapmirror/takeover-remote-destination-task.html).

- The copy becomes writable, and the source becomes read-only
- When the source is back, both are brought together **by themselves**. You don't need a resync
- Programs must use the new address

Source: [Take over](https://docs.netapp.com/us-en/ontap/s3-snapmirror/takeover-remote-destination-task.html)

## SnapMirror S3: Restore

- Restore into a **new** bucket, or into an **empty** one
- It must be larger than the data in the backup
- **You can't go back to an earlier day.** You get what's in the copy now

!!! warning "Deleted objects are deleted in the copy too"
    If a lifecycle rule deletes the current version of an object, the same happens in the copy. So it doesn't protect you from a wrong rule. Use versioning or object lock as well.

**In System Manager:** **Protection > Relationships > SnapMirror S3**, menu, **Restore**.

Source: [Restore from a cluster](https://docs.netapp.com/us-en/ontap/s3-snapmirror/restore-remote-destination-task.html), [Restore from the cloud](https://docs.netapp.com/us-en/ontap/s3-snapmirror/restore-cloud-target-task.html), [Lifecycle rules](https://docs.netapp.com/us-en/ontap/s3-snapmirror/index.html)

## Verify

- [ ] You know which of the two features you use
- [ ] A test restore worked, into an empty place
- [ ] For S3: a test user could read the copy with its own key
- [ ] The licenses are installed, and you know when they end

## See also

- [Policies and Layouts](../architecture/policies-and-topologies.md)
- [Backup & Restore](backup-restore.md)
- [Integrations](../architecture/integrations.md)
