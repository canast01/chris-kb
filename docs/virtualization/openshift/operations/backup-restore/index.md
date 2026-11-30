---
tags:
  - operations
description: "How to back up etcd and apps, and choose the right Red Hat recovery guide."
---
# OpenShift — Backup & Restore

<div class="kb-summary">
How to back up etcd and apps, and choose the right Red Hat recovery guide.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

check_the_cluster: "Check the cluster" {shape: rectangle}
back_up_one_control_plane_host: "Back up one control plane host" {shape: rectangle}
check_both_files: "Check both files" {shape: rectangle}
store_them_off_the_cluster: "Store them off the cluster" {shape: rectangle}
test_your_recovery_plan: "Test your recovery plan" {shape: rectangle}

check_the_cluster -> back_up_one_control_plane_host
back_up_one_control_plane_host -> check_both_files
check_both_files -> store_them_off_the_cluster
store_them_off_the_cluster -> test_your_recovery_plan
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

## What etcd Backup Covers

| What | In an etcd backup? |
|---|---|
| Cluster objects, such as deployments and secrets | Yes |
| Static pod resources | Yes, in the `static_kuberesources` file |
| **Data in persistent volumes** | **No.** Back it up separately |
| Images in a registry | No |

## Backup Methods Comparison

| Method | Use it for |
|---|---|
| `cluster-backup.sh` | The cluster's state |
| [OADP](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/backup_and_restore/oadp-application-backup-and-restore) | Apps and their data. It's **not** for etcd, OpenShift Operators or full cluster recovery |
| [CSI snapshots](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/storage/using-container-storage-interface-csi) | Copies of volumes. A snapshot on the same storage isn't a separate backup |

## etcd Backup Procedure

- Don't back up etcd in the **first 24 hours** after installation, before the first
  certificate rotation finishes
- If you're turning on etcd encryption, wait until
  [all three checks finish](../../security/encryption/index.md#enable-etcd-encryption-at-rest)
- Use **one** control plane host. Don't take a backup from each one
- Take a backup **before every update**. To restore, you need a backup from the **same
  z-stream release**, such as 4.22.1

```bash
oc get clusterversion
oc get proxy cluster -o yaml
oc debug --as-root node/<control-plane-node>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/etcd/backing-up-and-restoring-etcd-data
```

In the debug session, run the commands below. If the cluster uses a proxy, set
`HTTP_PROXY`, `HTTPS_PROXY` and `NO_PROXY` first:

```bash
chroot /host
/usr/local/bin/cluster-backup.sh /home/core/assets/backup
ls -l /home/core/assets/backup
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/etcd/backing-up-and-restoring-etcd-data
```

Check that the script succeeded, and that there are **two new files with the same
timestamp**:

- `snapshot_<timestamp>.db`
- `static_kuberesources_<timestamp>.tar.gz`

Copy both to secure storage **outside the cluster** using your company's approved method.
Compare their checksums with the originals. Keep SSH host key checks on. Both files
contain sensitive data. If etcd is encrypted, the second file has the keys, so **store it
separately, but keep both**.

## Automated etcd backups

In 4.22, the built-in automatic backups are a **Technology Preview**. Turning on
`TechPreviewNoUpgrade` **can't be undone** and blocks minor updates, so don't use it in
production. If you use your own tool, make sure it copies both files off the cluster,
checks them, and alerts you if it fails.

## etcd Restore Procedure (Full DR — Quorum Lost)

!!! danger "Contact Red Hat Support first"
    Don't start by restoring a backup. Restoring is a **destructive last resort**, and it
    **isn't a way to roll back an update**. If you skip a step, you can make the damage
    worse.

| Situation | Where to start |
|---|---|
| One member is unhealthy, but etcd still has quorum | [Replace Single etcd Member](#replace-single-etcd-member) |
| Quorum is lost on a highly available cluster | [Restoring etcd quorum](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/backup_and_restore/control-plane-backup-and-restore). `quorum-restore.sh` **doesn't need a backup**, but you may lose data if the recovery host isn't up to date |
| Every control plane host is lost | Contact Red Hat Support. Red Hat's recovery steps need **at least one healthy control plane host** |
| Control plane certificates have expired | [Expired certificates](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/backup_and_restore/control-plane-backup-and-restore) |
| You have to go back to an earlier state | Contact Red Hat Support, then use [the restore guide](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/backup_and_restore/control-plane-backup-and-restore) for your type of cluster |

Single-node clusters, Two-Node with Fencing and control plane machine sets have different
steps. During recovery:

- **Never delete the recovery host's machine**
- For a restore on multiple nodes, connect to **every** control plane host with SSH
  **before** you start, because the API will stop responding
- Use both files from **the same backup**
- Check each certificate request. Don't approve them all in one go
- Afterwards, check your apps' data, volume attachments and storage credentials. Apps
  might connect to **the wrong data**, because the volumes weren't restored with etcd

## Replace Single etcd Member

Take a backup first. If the machine or node **may recover soon, don't replace the
member**. The etcd Operator syncs it automatically when it's healthy again.

```bash
oc get etcd -o=jsonpath='{range .items[0].status.conditions[?(@.type=="EtcdMembersAvailable")]}{.message}{"\n"}{end}'
oc get nodes -l node-role.kubernetes.io/master
oc -n openshift-etcd get pods -l k8s-app=etcd -o wide
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/etcd/backing-up-and-restoring-etcd-data
```

The right steps depend on whether the machine is stopped, the node is `NotReady`, the pod
keeps crashing, or it's a bare-metal host. Use the matching steps in
[Red Hat's etcd guide](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/etcd/backing-up-and-restoring-etcd-data). There isn't one set of steps that's safe for
all of these, so don't remove a member or delete its pod as a quick fix.

## Application Backup (OADP)

Use the [OADP guide](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/backup_and_restore/oadp-application-backup-and-restore) that
matches your OpenShift and OADP versions. Test a restore in a **separate** project or
cluster. Check the app and its data, not just that the job finished.

## PV Snapshot Backup (CSI)

Check that your storage supports snapshots, and follow
[the CSI guide](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/storage/using-container-storage-interface-csi). Find out how to
take an app-consistent snapshot, and keep another copy on separate storage.

## Verify

- Both etcd files are from the same run and stored outside the cluster, and the checksums match
- Any encryption key file is stored separately, and the right people can get to it
- You know which OpenShift version each backup came from
- You've tested restoring your apps and their data
- Your team knows which recovery guide applies, and how to contact Red Hat

---

## See also

- [OpenShift — Procedures](../procedures/)
- [OpenShift — Common Issues](../../troubleshooting/common-issues/)
- [OpenShift — Health Checks](../health-checks/)
