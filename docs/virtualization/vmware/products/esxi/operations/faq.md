---
tags:
  - operations
  - esxi
  - vmware
description: "Short answers about ESXi: versions, SSH, settings, updates, lost connections and backups."
---
# ESXi — Questions

<div class="kb-summary">
Short answers to common ESXi questions, with links to the steps.

*Applies to: ESX 9.x (VCF/VVF 9) and ESXi 8.0 U3 (support ends 2027-10-11)*
</div>

## Versions

**Q: Which version should I use?**

For new hosts: 9.x, if your hardware is in the [Broadcom Compatibility Guide](https://compatibilityguide.broadcom.com/) for it. On vSphere 8, use the newest patch of 8.0 U3. Its support ends on 2027-10-11. See the [release notes](../release-notes.md) for the current builds.

**Q: ESX or ESXi?**

The same product. From 9.0 it's called ESX again.

**Q: How do I see my version?**

`esxcli system version get`, or in vCenter on the *Summary* page of the host.

## Settings

**Q: Should SSH be on?**

No. Turn it on for a task: *host → Configure → Services → SSH → Start*. Turn it off afterwards.

**Q: How do I keep all hosts the same?**

With a **vSphere Configuration Profile** for the cluster. Host Profiles still work, but are deprecated in 9.0. See [Standards](../architecture/design-standards.md#one-configuration-for-the-cluster).

**Q: How do I add a host to a cluster?**

*Right-click the cluster → Add Hosts*. The host needs a working DNS name, the right time, and a free licence. It starts in maintenance mode. See [Deploy](../deploy/index.md).

## Updates

**Q: How do I update without downtime?**

With an image in Lifecycle Manager. It empties one host at a time. See [Install & Upgrade](install-upgrade.md).

**Q: Can I go back to the old version?**

Yes, once: press **Shift+R** when the host starts. See [Go back](install-upgrade.md#go-back).

## Problems

**Q: The host is *Not responding* or *Disconnected*. Are the virtual machines down?**

Often not. Check them first, for example with `ping`.

1. Can you reach the host over the network? Can you open `https://<host>/ui`?
2. If yes, restart the two management services over SSH. The virtual machines keep running:

    ```bash
    /etc/init.d/hostd restart
    /etc/init.d/vpxa restart
    ```

3. If no, look at the management board of the server, the network cable and the switch.

**Don't restart the host while virtual machines still run on it.** And don't use `services.sh restart` on hosts with vSAN, NSX or LACP: it can cut the network of the virtual machines. Broadcom explains it in [KB 320280](https://knowledge.broadcom.com/external/article/320280).

**Q: *CPU Ready* is high. What does it mean?**

The virtual machines wait for a processor. Give big machines fewer virtual CPUs, or move some to another host. See [High CPU ready time](../troubleshooting/common-issues.md#high-cpu-ready-time).

## Backup

**Q: Should I back up the hosts?**

Save the settings before each update, and after changes. You can only restore them to the same build. See [Backup & Restore](backup-restore.md).

**Q: Where do I keep the files?**

In a protected place. They hold password hashes, so **not in Git**.

## See also

- [ESXi — Operations](index.md)
- [ESXi — Troubleshooting](../troubleshooting/index.md)
