---
tags:
  - openshift
  - faq
  - operations
description: "Answers to common questions about OpenShift versions, updates, nodes, backups and recovery."
---
# Red Hat OpenShift — Frequently Asked Questions

<div class="kb-summary">
Answers to common questions about OpenShift versions, updates, nodes, backups and recovery.

*Applies to: OpenShift Container Platform 4.22*
</div>
![Red Hat OpenShift — Frequently Asked Questions](../../../assets/virtualization-openshift-operations-faq.svg)

## General

**Q: Which version should I use for a new cluster?**
A: Choose a supported version that works with your apps, Operators and platform. These
pages were checked against **4.22**, but OpenShift 5.0 is also available. Check the
[lifecycle page](https://access.redhat.com/support/policy/updates/openshift) before you
choose.

**Q: How do I check the version?**
A: Run `oc get clusterversion`. `oc version` also shows the version of the `oc` command.

## Configuration

**Q: Does OpenShift add or remove nodes automatically?**
A: Only if you set up both a `ClusterAutoscaler` and a `MachineAutoscaler`, on a platform
that supports them. See [autoscaling](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/machine_management/applying-autoscaling).

**Q: How do I set up GitOps?**
A: Use the Red Hat OpenShift GitOps Operator and its guide for your version. Limit which
repositories, projects and object types it can use. Test before you turn on automatic
pruning, because it can **delete objects**.

## Operations

**Q: How can I reduce disruption during an update?**
A: Run several replicas, keep spare capacity and test your disruption budgets. Nodes can
still reboot, and an update can affect apps. See
[the update steps](install-upgrade/index.md#standard-upgrade-procedure).

**Q: How do I add a worker node?**
A: If your cluster uses machine sets, scale one up. Other clusters need their platform's
steps. Check each [certificate request](procedures/index.md#approve-certificate-requests).

## Troubleshooting

**Q: What does it mean if an operator is degraded?**
A: It hasn't matched its required state for a while. Run `oc describe clusteroperator <name>`
to find out why. **This alone doesn't mean there's an outage**, but `Available=False`
needs action.

**Q: A pod is stuck in Pending. Where do I start?**
A: Run `oc describe pod <pod> -n <project>` and read the events. Then check capacity, node
rules, quotas and storage. Don't delete other pods to make room.

## Backup and Recovery

**Q: How often should I back up etcd?**
A: Set a schedule that meets your recovery target, and also take a backup **before every
update**. Use `cluster-backup.sh` on **one** control plane host, and copy both files
somewhere secure outside the cluster. See
[etcd backup](backup-restore/index.md#etcd-backup-procedure).

**Q: Can I use an etcd backup to restore one project?**
A: No. Restoring etcd affects the **whole cluster** and is a last resort. Use a tested app
backup, such as OADP, and back up the data too.

**Q: Can I roll back an update?**
A: **No. Rolling back isn't supported**, and an etcd restore isn't a rollback option. Contact
Red Hat Support.

---

## See also

- [OpenShift Operations](index.md)
- [OpenShift Troubleshooting](../troubleshooting/index.md)
