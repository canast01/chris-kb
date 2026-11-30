---
tags:
  - architecture
  - dell
description: "How to connect VMware, backup, monitoring and automation tools to PowerStore safely."
---
# PowerStore — Integrations

<div class="kb-summary">
How to connect VMware, backup, monitoring and automation tools to PowerStore safely.

*Applies to: PowerStore T, Q and X models. Features depend on the model and version.*
</div>

```d2
direction: down

s1: "Check that all versions work together" {shape: rectangle}
s2: "Give each tool its own account" {shape: rectangle}
s3: "Use trusted certificates" {shape: rectangle}
s4: "Test failures away from production" {shape: rectangle}
s5: "Watch it and review access" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

Product details come from Dell's **5.x CLI guides**, the **4.3.0.0 release notes** and the
[PowerStoreOS matrix](https://www.dell.com/support/kbdoc/en-us/000175213). Get the guides for your model and version from the
[Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). The rest is general safety advice. Nothing here was run on a real array.

!!! danger "Don't copy logins or certificate settings from old pages"
    The old examples **turned off certificate checks** in Ansible and sent an Active
    Directory password over **unencrypted LDAP**. If they were used with a real login, ask
    your security team about replacing the password. Also check what access it had and how
    it was used.

## Check Every Tool

1. Check that the **exact versions** of the tool, PowerStore and everything in between are
   supported.
2. Give it its own account and the [least access](../security/access-control.md#choose-a-role)
   it needs. **Don't guess which role to use.**
3. Use trusted certificates and an approved password vault. Don't put secrets in code,
   commands or logs.
4. Check what it can **read, change and delete**. Don't give a monitoring tool permission to
   make changes.
5. Test failed sign-ins, lost connections, empty or incomplete results, and partly finished
   changes. **It must never report a failed check as healthy.**
6. Record its owner, how to turn it off safely, and when its access will be reviewed.

## VMware

- Check PowerStore, ESXi, vCenter, VASA, multipath and plug-in versions **together**. Check
  that VMware **still supports vVols** in your version before you plan to use them.
- Attach shared VMFS volumes to the right **host group** only. Check the WWN, size and paths
  on **every host**. Never format a disk that isn't empty, or that you can't identify.
- For NFS, use the PowerStore and VMware guides. Some setups need root access, so **limit it
  to the exact ESXi hosts**, never a whole network.
- For vVols, find out what happens if VASA or certificates fail. Test recovery away from
  production.

### Site Recovery Manager

Use a storage adapter (SRA) that supports your **exact** versions and replication type.
Follow the [SRM adapter
steps](../../../../../virtualization/vmware/products/srm/architecture/integrations.md#storage-replication-adapters).
**SRM tests can run custom steps that change production.** Follow the [safe test
steps](../../../../../virtualization/vmware/products/srm/operations/procedures.md#safe-recovery-test).

## Backup Tools

Check whether the tool uses PowerStore snapshots, VMware or the app, and who removes its
temporary copies. Limit what its account can delete. A finished backup **doesn't prove** it
can be restored. Use the [backup steps](../operations/backup-restore.md#back-up-with-other-software),
then test restoring the **whole app**.

## Monitoring and Logs

- Check **every array**. Make sure missing data raises an alert and **never counts as
  healthy**.
- Use secure versions of SNMP and log forwarding, if your version supports them.
- Test that real alerts reach the right people. Watch for logs that stop arriving.
- Before you send data to a cloud service, check what's sent, where it goes, who can see it
  and whether your company allows it. **Don't promise that it contains no private data.**

## Directory Sign-in

Use a trusted, encrypted connection. Check certificates, groups, roles and what happens if
the directory is down. Follow the [sign-in steps](../security/authentication.md#change-the-sign-in-method)
so you don't lock people out. **Array sign-in and NAS file access are separate.**

## Ansible and Terraform

1. Use an approved version and its current documentation. Pin the version, and check where
   it came from.
2. Keep certificate checks on and protect secrets. Terraform **state files can contain
   private data**, so limit who can open them.
3. Review the full plan. **Check every item it will replace or delete**, along with its
   array, ID, hosts, snapshots and replication.
4. Test it away from production. Get approval for the **exact plan**. Stop if anything has
   changed since it was made.
5. Use any deletion safeguards the tool has, but don't rely on them alone. Keep a tested
   backup on another system.
6. After a failure, find out **what changed** before you run it again.

## Verify

- Every version is supported, and each tool has an owner and only the access it needs
- Certificate checks are on, and passwords aren't in code or logs
- Failures, missing data and partial changes **raise an alert**
- Recovery works without relying on just one tool

---

## See also

- [Powerstore — How It Works](../how-it-works/)
- [Powerstore — Design Standards](../design-standards/)
