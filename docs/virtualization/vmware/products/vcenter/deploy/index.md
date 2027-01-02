---
tags:
  - deployment
  - vcenter
  - vmware
  - vsphere-8
search:
  boost: 1.5
description: "Install the vCenter appliance step by step: DNS and time, the two stages of the installer, sign-in, clusters, backup and logs."
---
# vCenter Deployment

<div class="kb-summary">
Prepare DNS and time, run the two stages of the installer, then set up access, hosts and backup.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "1. DNS, time, size"
a: "2. Stage 1:\nmakes the machine"
b: "3. Stage 2:\nsets it up"
c: "4. Backup"
e: "5. Sign-in and access"
h: "6. Clusters and hosts"
p -> a -> b -> c -> e -> h
```

**With VCF 9,** the VCF installer makes vCenter for you. Use this page for a single vCenter.

## Before you begin

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: How to Install VMware vCenter Server | Full Tutorial](https://www.youtube.com/watch?v=jrJnPkotRYI){ .md-button }
<!-- /video-link -->

- **Access:** the root password of an ESXi host, and a computer with Windows, Linux or macOS
- **The host:** not in maintenance mode, not in lockdown mode, and **not in a cluster with fully automatic DRS.** Otherwise the new machine may move during the installation
- **Ready:** a name, a fixed address, and two long passwords (root, and the SSO administrator)
- **Nothing to go back to:** if it fails, delete the new machine and start again

!!! warning "Three things are hard or impossible to change later"
    The **name** of vCenter, the **SSO domain,** and the **size** downwards. Decide them first.

## 1. DNS, Time and Size

**DNS in both directions.** Without the reverse entry, the installation fails.

```bash
nslookup vcenter.example.com
nslookup 10.0.10.20
```

**Time:** the host and vCenter must use the same time servers. A wrong clock also makes it fail.

**Size:**

| Size | Hosts | Machines | Disk, version 8 | Disk, version 9 |
|---|---|---|---|---|
| Tiny | 10 | 100 | 579 GB | 619 GB |
| Small | 100 | 1,000 | 694 GB | 734 GB |
| Medium | 400 | 4,000 | 908 GB | 933 GB |
| Large | 1,000 | 10,000 | 1,358 GB | 1,383 GB |
| X-Large | 2,000 | 35,000 | 2,283 GB | 2,308 GB |

Think of the next three years. You can go up later, but not down.

**SSO domain:** `vsphere.local` is fine. Use small letters, and **not** the name of your Active Directory domain.

Source: [Broadcom, before you start](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-installation-and-setup/deploying-the-vcenter-server-appliance/prerequisites-for-deploying-the-vcsa.html), [DNS](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-installation-and-setup/deploying-the-vcenter-server-appliance/vcenter-server-appliance-requirements/dns-requirements-for-vcsa.html).

## 2. Stage 1: Make the Machine

1. Open the ISO file, and start the installer in the folder `vcsa-ui-installer`.
2. **Install**, then accept the license.
3. Enter the ESXi host, `root` and its password. Compare the thumbprint.
4. Enter the name of the machine and a new root password.
5. Choose the size and the datastore. *Thin disk mode* saves space, but then watch the datastore.
6. **Network:** static address, and the **full name** in *FQDN*. Check both twice.
7. *Finish*, and wait. Don't close the window.

**Did you close it?** Open `https://<vcenter>:5480`, and go on with stage 2.

## 3. Stage 2: Set It Up

1. **Time:** *Synchronize with NTP servers*, and enter yours.
2. **SSH:** leave it off. You can turn it on when you need it.
3. **SSO:** *Create a new domain*, and enter the password for `administrator@vsphere.local`.
4. *Finish*. **You can't stop it now.**

Then open `https://<vcenter>/ui`, and sign in as `administrator@vsphere.local`. Save both passwords in the password safe.

**It failed?** Look at DNS and time first. Then delete the machine, and start again with stage 1.

Source: [Broadcom, stage 2](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-installation-and-setup/deploying-the-vcenter-server-appliance/gui-deployment-of-the-vcsa-and-psc-appliance/deploy-the-vcsa-embedded-architecture/stage-2-set-up-the-vcsa-with-an-embedded-psc.html).

## 4. Backup, Before Anything Else

Open `https://<vcenter>:5480` as root:

1. **Backup → Configure:** every day, to another system, with encryption. Then run the first one now: [runbook](../../../operations/runbooks/vcenter-backup.md).
2. **Syslog → Configure:** send the logs to your log server.
3. **Administration → Password:** check when the root password ends, and who gets the warning.

## 5. Sign-In and Access

1. Add [Active Directory with LDAPS](../operations/procedures.md#sign-in-with-active-directory).
2. [Give your admin group access](../operations/procedures.md#give-a-group-access), and test it.
3. Keep `administrator@vsphere.local` for emergencies. **Don't remove its rights.**
4. Add the license: vSphere Client → **Administration → Licensing**. The trial ends after 60 days.

Use a certificate of your own company? See [Certificates](../security/encryption.md).

## 6. Clusters and Hosts

1. Right-click vCenter → **New Datacenter**.
2. [Make a cluster](../operations/clusters-and-network.md#make-a-cluster), with HA and DRS.
3. [Add the hosts](../../../topics/scenarios/add-esxi-host-to-cluster.md).
4. [Make a distributed switch](../operations/clusters-and-network.md#make-a-distributed-switch).
5. Set up the [mail server and alarms](../operations/procedures.md#make-an-alarm).

## Verify

```bash
# On the appliance. Some services are stopped on purpose, such as vmcam and vmware-vcha
service-control --status --all
```

- [ ] The vSphere Client opens, and all hosts are connected
- [ ] The first backup is complete, and you know its password
- [ ] A person from the admin group can sign in, and others can't
- [ ] The time is the same as on the hosts
- [ ] A test alarm arrives by email
- [ ] SSH is off, and the license is entered

## See also

- [vCenter — Design Standards](../architecture/design-standards.md)
- [vCenter — Procedures](../operations/procedures.md)
- [vCenter — Common Issues](../troubleshooting/common-issues.md)
