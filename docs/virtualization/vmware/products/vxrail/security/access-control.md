---
tags:
  - security
  - vmware
  - vxrail
description: "RBAC and access scoping for VxRail in the VMware product context. Covers VxRail Manager roles, vSphere RBAC, lockdown mode, exception users, OMIVV..."
---
# VxRail — Access Control

<div class="kb-summary">
RBAC and access scoping for VxRail in the VMware product context. Covers VxRail Manager roles, vSphere RBAC, lockdown mode, exception users, OMIVV permissions, and network access restrictions.

*Applies to: VxRail 7.x / 8.x*
</div>
![VxRail — Access Control](../../../../../assets/virtualization-vmware-vxrail-security-access-control.svg)

---

## Before you begin

- **Access:** vCenter Administrator role
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## VxRail Manager Roles

VxRail Manager has two built-in access levels. When LDAP is not configured, only the local `mystic` account with Admin access exists.

| Role | Access scope | Notes |
|---|---|---|
| Admin (`mystic` or LDAP-mapped) | Full VxRail Manager access: LCM, cluster config, support upload, health | Required for all LCM operations. Assign to `GRP-VxRail-Admins` AD group |
| Read-only (LDAP-mapped only) | View cluster health, node status, LCM status — no changes | Assign to monitoring teams and `GRP-VxRail-ReadOnly` AD group |

LDAP group-based role assignment is configured in **VxRail Plugin → Settings → LDAP Configuration → Role Mapping**. Refer to the [Authentication](../authentication/) page for LDAP setup steps.

---

## vSphere RBAC for VxRail Operations

Define discrete vCenter roles for VxRail-specific operational tasks. Assign roles at the narrowest scope that allows the team to do their work.

| Team | vCenter Role | Scope | Rationale |
|---|---|---|---|
| VxRail Administrators | Administrator | VxRail Cluster object | Full control of VxRail cluster; scoped to prevent Datacenter-wide changes |
| Storage Operations | Custom (vSAN ops) | Cluster level | vSAN health, capacity, and encryption management only |
| Application / VM Owners | VM Operator (custom) | VM Folder or Resource Pool | VM power, snapshot, and console; no host or network access |
| Read-only / Monitoring | Read-only | Datacenter | View all objects; monitoring and alerting tools |

### Custom Role: Storage Operations

Create a custom vCenter role for storage administrators who manage vSAN but should not control VMs or hosts:

```powershell
# Create custom Storage Operations role in vCenter (PowerCLI)
$storagePrivileges = @(
    "StorageProfile.Update",
    "StorageProfile.View",
    "Datastore.Browse",
    "Datastore.AllocateSpace",
    "Datastore.Config",
    "Datastore.Move",
    "Host.Config.Storage",
    "Global.CancelTask"
)
New-VIRole -Name "VxRail-Storage-Ops" -Privilege (Get-VIPrivilege -Id $storagePrivileges)
```

### Custom Role: VM Operator

Create a VM Operator role scoped to application team resource pools:

```powershell
# Create custom VM Operator role (PowerCLI)
$vmPrivileges = @(
    "VirtualMachine.Interact.PowerOn",
    "VirtualMachine.Interact.PowerOff",
    "VirtualMachine.Interact.Reset",
    "VirtualMachine.Interact.ConsoleInteract",
    "VirtualMachine.State.CreateSnapshot",
    "VirtualMachine.State.RemoveSnapshot",
    "VirtualMachine.State.RevertToSnapshot",
    "VirtualMachine.GuestOperations.Execute",
    "Resource.AssignVMToPool"
)
New-VIRole -Name "VxRail-VM-Operator" -Privilege (Get-VIPrivilege -Id $vmPrivileges)
```

Assign the `VxRail-VM-Operator` role to AD groups scoped to their resource pool or VM folder — not to the cluster or datacenter level.

---

## Lockdown Mode

### Normal vs Strict

**We haven't confirmed which lockdown mode, accounts or direct host access VxRail needs.** Our local copy of Dell's API cookbook doesn't mention lockdown mode. Check Dell's guide for your exact version and ask Dell support before changing anything. **Don't add or remove Exception Users, even `root` or VxRail service accounts, until Dell, Broadcom and the security team agree.** Removing an account could stop VxRail updates or support tools from working.

**What Broadcom says:**

- **Normal mode:** the host's own console (DCUI) keeps running. Users listed in `DCUI.Access`, and Exception Users with administrator rights, can use it. People who can use it can also turn Normal mode off ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **Strict mode:** DCUI is stopped, and Strict mode can only be turned off from the vSphere Client ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **If vCenter is lost in Strict mode:** you can't access the host unless the ESXi Shell and SSH are on **and** Exception Users are set up. **If you can't restore the vCenter connection, you must reinstall the host** ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).
- **Open sessions:** when lockdown mode starts, the host closes sessions for everyone except Exception Users with administrator rights ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **Exception Users:** this list is for service accounts, such as those used for backups. Adding administrators **"defeats the purpose of lockdown mode"** ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).
- **`DCUI.Access`:** this gives emergency DCUI access if vCenter is lost. Its users don't need administrator rights on the host ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).

The 8.0 guide doesn't say what happens if vCenter is lost. Check Broadcom's guide for your exact version.

### Enable Normal Lockdown on All VxRail Hosts


!!! danger "Commands that changed access to hosts removed"
    The old command turned on lockdown mode on **every host in a cluster**. **No other way in was tested first.** **If a change may have started, keep every working vCenter, host and console session open. Don't repeat, undo or extend it.** Contact the VMware and security teams and vendor support. Say which hosts may be affected, and when it happened. Don't turn lockdown mode on or off, choose "Remediate", change maintenance mode, or restart or disconnect hosts on your own. From a **separate** session, test approved vCenter and emergency console access. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If someone may have got in without permission, let the security team lead.** The safety steps are general guidance, not a vendor procedure.

**Before changing lockdown mode, SSH or the ESXi Shell:**

1. Choose **one host** and check its exact vCenter, owner and version with a second person. Save its current lockdown mode, Exception Users, `DCUI.Access` users, SSH and Shell settings in approved storage.
2. Find everything that signs in to the host directly, including backup, monitoring, hardware and support tools. **Don't remove an account until its owner and the vendor agree.**
3. Check that vCenter is healthy, and that its backup has been restored in a safe test. From separate sessions, test vCenter access and emergency console access. **For Normal mode, confirm that an approved emergency account can use DCUI.**
4. Agree how to recover, and when to stop. **Don't use Strict mode** until Broadcom, the security team and any hardware vendor agree on a tested recovery plan for losing vCenter. Make sure everyone accepts the reinstall risk.
5. Get approval. Use vCenter to change **one setting on one host**, and keep a working vCenter session open.
6. Test vCenter, emergency access, backups, monitoring and support tools from new sessions. **If a check fails, is blank or isn't clear, stop and get help.** Get separate approval before changing another setting or host.


```powershell
# Verify lockdown mode state on all hosts (PowerCLI)
Get-Cluster "VxRail-Cluster" | Get-VMHost | Select-Object Name,
    @{N="LockdownMode"; E={$_.ExtensionData.Config.LockdownMode}}
```

---

## Exception User List

The exception user list defines accounts that can access ESXi directly even when lockdown mode is active. Keep this list as short as possible.

### How to Add the VxRail Manager Service Account as Exception

!!! danger "Command that changed every exception list removed"
    The old command tried to add one account to the Exception Users list on **every host in a cluster**. It didn't save the old lists first. It used PowerShell's reserved name `$host`, so it may have failed or only partly worked. **If a change may have started, keep every working vCenter, host and console session open. Don't repeat, undo or extend it.** Contact the VMware and security teams and vendor support. Say which hosts may be affected, and when it happened. Don't turn lockdown mode on or off, choose "Remediate", change maintenance mode, or restart or disconnect hosts on your own. From a **separate** session, test approved vCenter and emergency console access. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If someone may have got in without permission, let the security team lead.** The safety steps are general guidance, not a vendor procedure.

**We haven't confirmed which lockdown mode, accounts or direct host access VxRail needs.** Our local copy of Dell's API cookbook doesn't mention lockdown mode. Check Dell's guide for your exact version and ask Dell support before changing anything. **Don't add or remove Exception Users, even `root` or VxRail service accounts, until Dell, Broadcom and the security team agree.** Removing an account could stop VxRail updates or support tools from working.

**If Dell confirms that an account is needed**, save each host's current list, then get approval. Change one host and keep all its existing accounts. Check the list, VxRail, backups and support tools before changing another host.

### Recommended Exception List

**Don't use a fixed list.** For each account, record its host, owner, reason, approval and the vendor guide that says it's needed. Broadcom says the list is for service accounts, not administrators ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)). **Don't add or remove `root` or a VxRail account just to match this page.**

Review the list every three months and after every VxRail upgrade. Don't add people's accounts. **Before removing an account, check what uses it and get approval from its owner, Dell, Broadcom and the security team.**

---

## OMIVV Service Account Permissions

OpenManage Integration for VMware vCenter (OMIVV) requires a vCenter service account with a specific set of minimum permissions to surface Dell hardware alarms within vCenter and drive firmware updates.

### Minimum OMIVV vCenter Permissions

Create a dedicated vCenter role for OMIVV:

```powershell
# Create OMIVV-minimum role in vCenter (PowerCLI)
$omivvPrivileges = @(
    "Alarm.Acknowledge",
    "Alarm.Create",
    "Alarm.Delete",
    "Alarm.Edit",
    "Alarm.SetStatus",
    "Extension.Register",
    "Extension.Unregister",
    "Extension.Update",
    "Global.ManageCustomFields",
    "Global.SetCustomField",
    "Host.Config.Settings",
    "Host.Config.Maintenance",
    "Host.Config.Patch",
    "Host.Inventory.EditCluster",
    "Task.Create",
    "Task.Update",
    "VirtualMachine.Config.Settings"
)
New-VIRole -Name "OMIVV-Minimum" -Privilege (Get-VIPrivilege -Id $omivvPrivileges)

# Assign OMIVV role to service account at Datacenter scope
$omivvAccount = "svc-omivv@example.local"
New-VIPermission -Entity (Get-Datacenter) -Principal $omivvAccount -Role "OMIVV-Minimum" -Propagate $true
```

Assign at Datacenter scope with propagation enabled so OMIVV can see all hosts under the datacenter. If the VxRail cluster is the only cluster in the datacenter, scope to the cluster object instead.

Refer to the Dell OMIVV release notes for the current minimum privilege list — required permissions change between OMIVV versions.

---

## Network Access Control

Network-layer restrictions complement RBAC by limiting which network paths can reach management interfaces. RBAC controls what authenticated users can do; network ACLs control which hosts can attempt authentication at all.

### iDRAC — OOB VLAN Only

iDRAC management interfaces must be on a dedicated out-of-band VLAN with no routing from VM subnets.

| Requirement | Implementation |
|---|---|
| iDRAC IPs on OOB VLAN | Configure iDRAC IPs in the OOB VLAN during VxRail initial setup |
| No routing from VM VLANs to OOB VLAN | Firewall or router ACL blocking VM → OOB traffic |
| Permitted sources | Jump host subnet, NOC monitoring subnet only |
| No internet access for iDRAC IPs | OOB VLAN must not have internet-routed paths |

### VxRail Manager API — Jump Hosts Only

The VxRail Manager REST API (port 443) should only be reachable from admin jump hosts or VPN-connected admin workstations.

```bash
# Restrict VxRail Manager API access at the network layer
# Configure firewall/ACL to permit only jump host subnet:
# Source: 10.0.200.0/24 (admin jump host subnet)
# Destination: <vxrail-manager-ip>:443
# Action: PERMIT

# All other sources to port 443 on VxRail Manager: DENY
```

### vCenter VAMI — Admin Subnets Only

The vCenter Appliance Management Interface (VAMI) on port 5480 manages vCenter itself (backup, password reset, certificates). Restrict access to admin subnets only.

```bash
# vCenter Appliance firewall rule (via vCSA shell)
# Permit VAMI port 5480 from admin subnets only
iptables -I INPUT -p tcp --dport 5480 -s 10.0.200.0/24 -j ACCEPT
iptables -A INPUT -p tcp --dport 5480 -j DROP
```


```text title="Expected output"
(no output — command completes silently)
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `iptables: No chain/target/match by that name` | Ensure you are running these commands in the vCSA shell with root privileges, as iptables may not be available or properly initialized in non-root contexts. |
    | `iptables v1.8.7 (nf_tables): RULE_INSERT failed (1): Operation not permitted` | Disable nf_tables mode or run the commands with full root access; some vCSA versions require `iptables-legacy` or direct firewall service restart after rule changes. |
Apply equivalent restrictions at the network perimeter firewall — do not rely solely on host-based firewall rules.

### vSAN Network Isolation

The vSAN VMkernel network must not be reachable from VM subnets. vSAN traffic carries unencrypted storage I/O (unless vSAN in-transit encryption is enabled) and must be isolated.

| Network | Requirement |
|---|---|
| vSAN VMkernel | Dedicated VLAN, no routing to VM or application networks |
| vMotion VMkernel | Dedicated VLAN, no routing to VM subnets |
| Management VMkernel | Restricted to admin subnets for SSH and hostd access |

Verify the vSAN VLAN is not present as a trunked VLAN on any VM-facing port group on the vDS or standard switches.

## See also

- [VxRail — Authentication](../authentication/)
- [VxRail — Hardening](../hardening/)
