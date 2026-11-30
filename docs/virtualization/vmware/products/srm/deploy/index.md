---
tags:
  - deployment
  - srm
  - vmware
search:
  boost: 1.5
description: "How to set up SRM at both sites, pair them, protect VMs and plan a safe first test."
---
# SRM — Deploy

<div class="kb-summary">
How to set up Site Recovery Manager (SRM) at both sites, pair them, protect VMs and plan a safe first test.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "1. Check versions, names, time and network" {shape: rectangle}
s2: "2. If used, deploy vSphere Replication at both sites" {shape: rectangle}
s3: "3. Deploy SRM at both sites" {shape: rectangle}
s4: "4. Connect each SRM to the correct vCenter" {shape: rectangle}
s5: "5. Pair the sites" {shape: rectangle}
s6: "6. Set up replication and mappings" {shape: rectangle}
s7: "7. Protect VMs and review custom steps" {shape: rectangle}
s8: "8. Run an approved safe test" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
s5 -> s6
s6 -> s7
s7 -> s8
```

## Before you begin

These steps use Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf), plus general safety advice. They're a summary, so follow
the full guide for your **exact version** too. Get the change approved for both sites.

!!! danger "Check these first"
    - **vCenter can't be changed later.** After you configure the SRM appliance, you can't
      select a different vCenter.
    - **Version problems can break the vSphere Client.** SRM and vSphere Replication must
      work together, so check before you deploy them.
    - **NAT isn't supported between the sites.** Pairing fails if the connection uses it.

## Phase 1: Check Both Sites

1. Check that SRM, vCenter, ESXi and replication work together in Broadcom's
   [Interoperability Matrix](https://interopmatrix.vmware.com/Interoperability).
2. Use full DNS names (FQDNs) wherever you can, **not short names**. Check that they
   resolve correctly from both sites.
3. Set up NTP so the clocks match on vCenter, SRM and the ESXi hosts.
4. Use a **private** connection between the sites, without NAT. Get the ports from the
   [ports page](../architecture/ports.md).
5. If you use custom certificates, check the
   [certificate rules](../security/encryption.md#certificates).
6. Check that the recovery site has enough compute, memory and storage.
7. Choose the replication type. Set your data loss target (RPO) using the limits for your
   **exact product and version**.

## Phase 2: Deploy vSphere Replication, If You Use It

Deploy a compatible version at **both sites before SRM**. Follow the
[vSphere Replication deploy page](../../vsphere-replication/deploy/index.md) and Broadcom's
guide for your version.

You can't use vSphere Replication with Live Recovery to replicate VMs within one vCenter.

## Phase 3: Deploy SRM at Both Sites

1. Get the SRM files from Broadcom, and check them against its published checksum.
2. In the vSphere Client at the protected site, right-click a host and select **Deploy OVF
   template**.
3. Enter the URL, or mount the ISO and select these files from its `bin` folder:
   `srm-va_OVF10.ovf`, `srm-va-system.vmdk`, `srm-va-support.vmdk`, `srm-va_OVF10.cert`
   and `srm-va_OVF10.mf`.
4. Follow the wizard. Use the sizing guidance for your version, and a full DNS name.
5. Set different, strong passwords for `admin` and `root`, and keep them in your password
   vault. Add the NTP servers. Only turn on SSH if you need it.
6. Check the settings, select **Finish**, then power on the appliance.
7. Repeat these steps at the recovery site.

## Phase 4: Connect SRM to vCenter

Do this at **both sites**:

1. Open `https://<srm-appliance-fqdn>` and launch the appliance management page. Check the
   certificate before you enter a password.
2. Sign in as `admin`. On the **Summary** tab, select **Configure appliance**.
3. Enter that site's vCenter details, using an account in the vCenter SSO administrators
   group. If you're asked to check a certificate, confirm its thumbprint with the vCenter
   owner **in another way**.
4. **Stop and check the vCenter name.** With Enhanced Linked Mode, the list can include
   other vCenters. **You can't choose a different one later.**
5. Use a different site name for each SRM server, but the **same extension ID** for the
   pair. Use the default for a standard pair. Shared recovery sites need a custom one, so
   plan it first.
6. Check the settings, then select **Finish**.

## Phase 5: Pair the Sites

1. In the vSphere Client, select **Site Recovery** > **Open Site Recovery** > **New Site
   Pair**.
2. Select the local vCenter and the right pair type: the same SSO domain or a different
   one.
3. Enter the other site's vCenter address. It must **exactly match** the one used when SRM
   was set up there. Check any certificate in another way before you accept it.
4. Select the vCenter and services to pair, check them, then select **Finish**.
5. Check the pair from **both sites**.

## Phase 6: Set Up Replication and Mappings

1. **Array-based replication:** use the vendor's guide and the
   [storage adapter steps](../architecture/integrations.md#storage-replication-adapters).
   Don't use Windows installers for the Linux appliance.
2. **vSphere Replication:** use its
   [procedures](../../vsphere-replication/operations/procedures.md), and check each VM's
   first copy.
3. Set up the network, folder and resource mappings. Reprotect needs them at **both
   sites**, so plan for both directions.
4. Choose placeholder datastores at **both sites**. Planned migration and reprotect need
   them.
5. Check IP changes, routing, DNS, and [NSX and firewall rules](../architecture/integrations.md#networks-and-nsx).
6. For encrypted VMs, check that their [keys are available](../security/encryption.md#encrypted-vms).

A script with no output **doesn't prove** that replication is healthy. Check that every
expected VM is listed, and look at the time of its latest copy.

## Phase 7: Protect VMs and Build the Plan

1. Create the protection groups. Compare their VMs with your approved list, and fix every
   error.
2. Create the recovery plan. Start the services that others depend on first, such as DNS,
   sign-in and databases.
3. Use the [custom step rules](../operations/procedures.md#add-custom-steps-to-a-recovery-plan).
   **A test can run custom steps that change production.**
4. Set who can [test and run plans](../security/access-control.md#assign-roles).
5. Record the plan owner, the approval steps, how long recovery should take, and how
   you'll undo changes outside SRM.

## Phase 8: Run a Safe First Test

1. Get approval, then follow **every** [safe test step](../operations/procedures.md#safe-recovery-test).
2. Have app owners check their apps and data on the test network.
3. Record the results and timing. **A real recovery can take longer.**
4. Run cleanup, make sure it succeeds, and check any systems the custom steps use.
5. Fix every problem, get approval, then test again. Agree how often to test.

---

## See also

- [SRM — How It Works (VMware Platform)](../architecture/how-it-works/)
- [SRM — Health Checks](../operations/health-checks/)
- [VMware SRM — Common Issues](../troubleshooting/common-issues/)

## Verify

Don't start a recovery to check the setup. At **both sites**, check that:

- The site pair is connected and SRM opens without errors
- Every expected VM is protected, and its latest copy is recent enough
- Mappings and placeholder datastores are set up
- Only the right people can test or run plans
- The last approved test and cleanup succeeded, and every problem has an owner
