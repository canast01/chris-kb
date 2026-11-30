---
tags:
  - operations
  - vmware
  - vsphere-replication
description: "How to use vSphere Replication tools safely and find supported API commands."
---
# vSphere Replication — CLI Reference

<div class="kb-summary">
How to use vSphere Replication tools safely and find supported API commands.

*Applies to: vSphere Replication 9.0.x*
</div>
![vSphere Replication — CLI Reference](../../../../../assets/virtualization-vmware-vsphere-replication-operations-cli-ref.svg)

## Before you begin

- **Version:** these steps were checked against the **9.0** guide. In 9.1, the separate
  vSphere Replication appliance is **deprecated**, so check
  [Release Notes](../release-notes.md) before you install or upgrade
- **Site Recovery:** safe recovery tests use a **recovery plan**, not vSphere
  Replication's **Recover** button
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check **both sites** before you change anything
- **Testing:** these steps follow Broadcom's docs, but **weren't run on real systems**

## Use the Right Tool

| Task | Safe place to start |
|---|---|
| Check replications | Site Recovery → the site pair → **Replications** and **Issues** |
| Configure or change a replication | Site Recovery, using the guide for your version |
| Automate tasks | Broadcom's documented REST API and its supported module |
| Collect support data | Appliance management page → **Summary → Download Support Bundle** |
| Test recovery | **Test** on a recovery plan. Don't use **Recover** |

## Appliance Access

Use the appliance's management page. Open SSH only for an approved support task, then
turn it off. Service names and log paths can differ between versions. **Don't restart
services, change system files or delete logs** unless Broadcom's steps for your version or
Support tells you to.

## REST API

Don't use the old `curl -k` commands. Their addresses and sign-in steps **don't match
Broadcom's documentation**, and they exposed passwords. Use the API reference for your
exact version. In the 9.0 guide, you sign in with
`POST /api/rest/vr/API_VERSION/session`, then send the session ID in the `x-dr-session`
header. Keep certificate checks on, protect session details and test with a read-only
account. Then use an account that can make changes only for the approved call.
See the [REST API guide](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/using-the-vsphere-replication-rest-api-gateway.html).

!!! warning "Some API calls make changes"
    They can stop, pause or delete replications, remove replica disks or change the
    appliance. Check the method, site, VM and full request before each change.

## PowerCLI

The old `Get-VmReplication` command and the `-Vr` commands on the cheat sheet **weren't in
the official command list we checked**. Broadcom's guide uses the `VMware.Sdk.Vr` module,
and signs in with `Connect-VrServer`. These commands only help you find others:

```powershell
Get-Command -Module VMware.Sdk.Vr
Get-Help Connect-VrServer -Full
Get-Help Get-VrOperation -Full
```

`Get-VrOperation` finds the command for an API method and path. Read that command's help
before you use it, because it might make changes. Let PowerShell ask for your password. See
[the SDK guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-the-vsphere-replication-api-with-vmware-powercli/navigating-the-vsphere-replication-sdk-for-powershell.html).

## Connectivity

A successful TCP test shows only that a connection can be made. It doesn't prove that
replication, certificates or the route back work. Test from the **right source host to
the right target** with [Broadcom's ports](../architecture/ports.md#replication-traffic).

## Sync a Replication

Use the options shown in Site Recovery. First check its status, free space and the network
load. The old REST `/sync` command had no confirmed source, so it was removed.

## Verify

- You used the correct site, VM ID and product version
- The API response and the **final replication state** are both correct
- No passwords or tokens were stored in history, logs or tickets

---

## See also

- [vSphere Replication — Procedures](../procedures/)
- [vSphere Replication — Scripts](../scripts/)
- [vSphere Replication — Health Checks](../health-checks/)
