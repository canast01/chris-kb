---
tags:
  - troubleshooting
  - incident-response
search:
  boost: 1.5
description: "Something is broken? Choose what you see: down, slow, full, no sign-in, certificate, network, storage, backup or a failed change. Two taps to the right steps."
---
# Something Is Broken

<div class="kb-summary">
Choose what you see. The second tap opens the right steps.

*Applies to: All products in this knowledge base*
</div>

!!! danger "Files have strange names, or there's a ransom note?"
    **Stop here.** Disconnect the machine from the network, and **don't restart it**. Go to [Ransomware](reference/incident-response/ransomware-detection.md).

## What Do You See?

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="#down">
  <strong>Something is down</strong>
  <span>A server, VM, host or vCenter</span>
</a>

<a class="kb-card" href="#slow">
  <strong>Something is slow</strong>
  <span>An app, VM, server or disk</span>
</a>

<a class="kb-card" href="#full">
  <strong>Something is full</strong>
  <span>A disk, datastore or array</span>
</a>

<a class="kb-card" href="#login">
  <strong>Nobody can sign in</strong>
  <span>Password, account or domain</span>
</a>

<a class="kb-card" href="#cert">
  <strong>Certificate warning</strong>
  <span>Expired, or not trusted</span>
</a>

<a class="kb-card" href="#network">
  <strong>No connection</strong>
  <span>Network, DNS or firewall</span>
</a>

<a class="kb-card" href="#disk">
  <strong>Storage is gone</strong>
  <span>A disk, path or datastore</span>
</a>

<a class="kb-card" href="#backup">
  <strong>Backup or copy failed</strong>
  <span>Backup, snapshot or replication</span>
</a>

<a class="kb-card" href="#change">
  <strong>It broke after a change</strong>
  <span>Upgrade, update or move</span>
</a>

</div>

Many alarms at once? They often have **one** cause. See [Alert storm](virtualization/vmware/topics/scenarios/aria-ops-alert-storm.md).

## Something is down { #down }

- [vCenter doesn't open](reference/incident-response/vcenter-unreachable.md): the VMs normally keep running
- [An ESXi host is *Not responding*](reference/incident-response/host-disconnected.md): check its VMs first
- [An ESXi host has a purple screen](virtualization/vmware/topics/scenarios/psod-esxi-kernel-panic.md)
- [A VM stopped, or is *inaccessible*](virtualization/vmware/topics/scenarios/vm-inaccessible-ha-failover.md)
- [A Linux server restarted by itself](compute/linux/troubleshooting/common-issues/index.md#the-server-restarted-by-itself)
- [A Linux service doesn't start](compute/linux/operations/runbooks/service-restart.md)
- [A Linux server doesn't come back](compute/linux/operations/runbooks/server-reboot.md#if-it-doesnt-come-back)
- [A Windows server restarted by itself](compute/windows-server/troubleshooting/common-issues/index.md#the-server-restarted-by-itself)
- [A Windows service doesn't start](compute/windows-server/troubleshooting/common-issues/index.md#a-service-wont-start)

[↑ Back to the list](#what-do-you-see)

## Something is slow { #slow }

- [A VM is slow](virtualization/vmware/topics/scenarios/vm-performance-degraded.md)
- [Many VMs on one host are slow](virtualization/vmware/topics/scenarios/vm-cpu-memory-contention.md)
- [The storage is slow](storage/troubleshooting/storage-latency/index.md)
- [A Linux server is slow](compute/linux/troubleshooting/common-issues/index.md#the-server-is-slow)
- [A Linux processor is at 100%](compute/linux/troubleshooting/high-cpu/index.md)
- [A Windows server is slow](compute/windows-server/troubleshooting/common-issues/index.md#the-server-is-slow)
- [A backup job is slow](backup/products/veeam/troubleshooting/common-issues/index.md#job-is-slow): Veeam

[↑ Back to the list](#what-do-you-see)

## Something is full { #full }

- [A datastore or array is full](reference/incident-response/storage-array-full.md): VMs can stop
- [A vSAN datastore is almost full](virtualization/vmware/topics/scenarios/vsan-capacity-alarm.md)
- [A NetApp volume is full](storage/products/netapp/ontap/troubleshooting/common-issues.md#a-volume-is-full)
- [A Linux disk is full](compute/linux/operations/runbooks/disk-space-cleanup.md)
- [A Windows drive is full](compute/windows-server/troubleshooting/common-issues/index.md#a-drive-is-full)
- [The backup repository is full](backup/products/veeam/troubleshooting/common-issues/index.md#repository-is-full): Veeam

[↑ Back to the list](#what-do-you-see)

## Nobody can sign in { #login }

- [Sign-in to vCenter fails](virtualization/vmware/operations/troubleshooting/login-access-issue.md)
- [The root password of vCenter or ESXi is lost](virtualization/vmware/topics/scenarios/forgotten-root-password.md)
- [The root password of a Linux server is lost](compute/linux/operations/runbooks/forgotten-root-password.md)
- [Windows or domain sign-in fails](security/troubleshooting/authentication-failures/index.md)
- [SSH to a Linux server fails](compute/linux/troubleshooting/common-issues/index.md#i-cant-log-in-with-ssh)
- [Remote Desktop doesn't connect](compute/windows-server/troubleshooting/common-issues/index.md#remote-desktop-doesnt-connect)
- [The server lost its domain trust](compute/windows-server/troubleshooting/common-issues/index.md#the-server-lost-its-domain-trust)
- [The time is wrong](virtualization/vmware/topics/scenarios/ntp-drift-sso-certificate.md): looks like a sign-in problem

[↑ Back to the list](#what-do-you-see)

## Certificate warning { #cert }

- [A certificate has expired](security/certificates/troubleshooting/common-issues/index.md#the-certificate-has-ended)
- [It isn't trusted](security/certificates/troubleshooting/common-issues/index.md#it-isnt-trusted)
- [The name is wrong](security/certificates/troubleshooting/common-issues/index.md#the-name-is-wrong)
- [Everything fails at once](security/certificates/troubleshooting/common-issues/index.md#everything-fails-at-once)
- [A certificate of vCenter or ESXi](virtualization/vmware/operations/troubleshooting/certificate-issue.md)

[↑ Back to the list](#what-do-you-see)

## No connection { #network }

- [A name isn't found](networking/troubleshooting/dns-resolution/index.md): DNS
- [A server can't be reached](networking/troubleshooting/network-connectivity/index.md)
- [A VM or host has no network](virtualization/vmware/operations/troubleshooting/network-connectivity-issue.md)
- [VMs on NSX can't reach each other](virtualization/vmware/topics/scenarios/nsx-connectivity-broken.md)
- [A firewall in NSX blocks an app](virtualization/vmware/topics/scenarios/nsx-dfw-blocking-application-traffic.md)
- [NSX can't reach the outside](virtualization/vmware/topics/scenarios/nsx-edge-failure-bgp-down.md): Edge or BGP
- [A Linux server has no network](compute/linux/troubleshooting/common-issues/index.md#the-network-doesnt-work)

[↑ Back to the list](#what-do-you-see)

## Storage is gone { #disk }

- [A datastore is *inaccessible*](virtualization/vmware/topics/scenarios/storage-apd-datastore-inaccessible.md)
- [A vSAN disk failed](virtualization/vmware/topics/scenarios/vsan-disk-component-failure.md)
- [The two vSAN sites lost contact](virtualization/vmware/topics/scenarios/vsan-stretched-cluster-split-brain.md)
- [A server can't see its disks, Brocade switches](san/brocade/fabric-os/troubleshooting/common-issues.md#a-host-cant-see-its-storage)
- [A server can't see its disks, Cisco switches](san/cisco/mds/troubleshooting/common-issues.md#a-host-cant-see-its-storage)
- [A server lost its NetApp disk](storage/products/netapp/ontap/troubleshooting/common-issues.md#a-server-lost-its-iscsi-or-fc-disk)
- [NFS or Windows shares don't work, NetApp](storage/products/netapp/ontap/troubleshooting/common-issues.md#nfs-doesnt-work)
- [A Linux file system is read-only](compute/linux/troubleshooting/common-issues/index.md#a-file-system-became-read-only)

[↑ Back to the list](#what-do-you-see)

## Backup or copy failed { #backup }

- [A backup failed](backup/dr-operations/troubleshooting/backup-failures/index.md): any product
- [A Veeam job failed](backup/products/veeam/troubleshooting/common-issues/index.md)
- [The copy at the other site is too old](reference/incident-response/replication-lag-alert.md)
- [Replication has stopped](storage/troubleshooting/replication-failures/index.md): read it **before** you restart it
- [*Consolidation needed* on a VM](virtualization/vmware/topics/scenarios/vm-snapshot-consolidation-required.md)

[↑ Back to the list](#what-do-you-see)

## It broke after a change { #change }

- [A vCenter upgrade failed](virtualization/vmware/topics/scenarios/vcenter-upgrade-failure.md)
- [A VCF upgrade hangs](virtualization/vmware/topics/scenarios/vcf-sddc-manager-upgrade-stalled.md)
- [A VxRail upgrade failed](virtualization/vmware/topics/scenarios/vxrail-lcm-upgrade-failure.md): **don't retry**
- [I want to go back after a VMware upgrade](virtualization/vmware/reference/upgrade-readiness/rollback-planning.md)
- [A vMotion fails](virtualization/vmware/topics/scenarios/vmotion-failing.md)
- [A Windows update fails](compute/windows-server/troubleshooting/common-issues/index.md#an-update-fails)
- [A new zone doesn't work](san/cisco/mds/troubleshooting/common-issues.md#a-new-zone-doesnt-work): Cisco

[↑ Back to the list](#what-do-you-see)

## I Know the Product

Open its *Common Issues* page:

- **VMware:** [vCenter](virtualization/vmware/products/vcenter/troubleshooting/common-issues.md) · [ESXi](virtualization/vmware/products/esxi/troubleshooting/common-issues.md) · [vSAN](virtualization/vmware/products/vsan/troubleshooting/common-issues.md) · [NSX](virtualization/vmware/products/nsx/troubleshooting/common-issues.md) · [VxRail](virtualization/vmware/products/vxrail/troubleshooting/common-issues.md)
- **Storage:** [PowerMax](storage/products/dell/powermax/troubleshooting/common-issues.md) · [PowerStore](storage/products/dell/powerstore/troubleshooting/common-issues.md) · [Unity](storage/products/dell/unity/troubleshooting/common-issues.md) · [PowerScale](storage/products/dell/powerscale/troubleshooting/common-issues.md) · [ONTAP](storage/products/netapp/ontap/troubleshooting/common-issues.md) · [FlashArray](storage/products/pure/flasharray/troubleshooting/common-issues.md)
- **SAN:** [Brocade](san/brocade/fabric-os/troubleshooting/common-issues.md) · [Cisco MDS](san/cisco/mds/troubleshooting/common-issues.md)
- **Backup:** [Veeam](backup/products/veeam/troubleshooting/common-issues/index.md) · [NetBackup](backup/products/netbackup/troubleshooting/common-issues/index.md) · [Commvault](backup/products/commvault/troubleshooting/common-issues/index.md)
- **Servers:** [Linux](compute/linux/troubleshooting/common-issues/index.md) · [Windows](compute/windows-server/troubleshooting/common-issues/index.md)
- **Security:** [CyberArk](security/products/cyberark/troubleshooting/common-issues/index.md) · [Venafi](security/products/venafi/troubleshooting/common-issues/index.md)

## While You Work

1. **Look before you act.** A restart can delete the evidence.
2. Ask: **what changed last?**
3. Change **one thing at a time**, and write down the time.
4. Tell people early, and open the vendor case early.

More: [the first ten minutes](reference/incident-response/index.md#the-first-ten-minutes).
