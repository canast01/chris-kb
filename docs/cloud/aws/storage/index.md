---
tags:
  - aws
description: "AWS storage in plain words: when to use EBS, S3, EFS or FSx, and what happens to the data if a zone fails."
---
# AWS Storage

<div class="kb-summary">
EBS is a disk for one server, EFS and FSx are shared folders, and S3 stores files that programs reach over HTTPS. The choice depends on how the data is used.

*Applies to: AWS*
</div>

```d2
direction: right

q: "Who needs the data?"
ebs: "EBS\ndisk"
efs: "EFS\nNFS share"
fsx: "FSx\nSMB, ONTAP, ZFS, Lustre"
s3: "S3\nobjects over HTTPS"

q -> ebs: "one server"
q -> efs: "several Linux servers"
q -> fsx: "Windows, or\nspecial needs"
q -> s3: "programs, backups,\narchives"
```

| Service | If one zone fails |
|---|---|
| EBS | The volume can't be reached, unless it's a Multi-AZ volume. Restore a snapshot in another zone |
| EFS Regional | Continues |
| EFS One Zone | Can't be reached |
| FSx | Depends on the type: Single-AZ or Multi-AZ |
| S3 | Continues, except for the One Zone classes |

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="ebs/"><strong>EBS</strong><span>Volume types, making disks larger, slow disks.</span></a>
<a class="kb-card" href="ebs-snapshots/"><strong>EBS snapshots</strong><span>Create, restore, copy and clean up.</span></a>
<a class="kb-card" href="s3/"><strong>S3</strong><span>Classes, access, protection and errors.</span></a>
<a class="kb-card" href="s3-lifecycle/"><strong>S3 Lifecycle</strong><span>Move and delete old data by itself.</span></a>
<a class="kb-card" href="s3-replication/"><strong>S3 replication</strong><span>A second copy in another bucket.</span></a>
<a class="kb-card" href="efs/"><strong>EFS</strong><span>NFS shares: mounting, speed and access.</span></a>
<a class="kb-card" href="fsx/"><strong>FSx</strong><span>Windows, ONTAP, OpenZFS and Lustre.</span></a>
</div>
