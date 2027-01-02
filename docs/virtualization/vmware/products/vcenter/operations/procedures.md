---
tags:
  - operations
  - vcenter
  - vmware
  - vsphere-8
description: "Find the vCenter task you need: hosts, access for a group, alarms, backup, virtual machines, clusters and distributed switches."
---
# vCenter — Procedures

<div class="kb-summary">
Pick your task below. Hosts, access, alarms and backup are on this page. Virtual machines and clusters each have a short page.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

## Pick Your Task

| I want to… | Go to |
|---|---|
| Add or **reconnect a host** | [Hosts](#add-or-reconnect-a-host) |
| Give a **group access** | [Access](#give-a-group-access) |
| Let people sign in with **Active Directory** | [Sign-in](#sign-in-with-active-directory) |
| Get an **alarm** by email | [Alarms](#make-an-alarm) |
| Start a **backup** | [Backup](#back-up-vcenter) |
| **Link** several vCenters | [Linking](#link-several-vcenters) |
| **Move** a machine, clean up snapshots, use templates, tags or an OVA file | [Virtual machines](virtual-machines.md) |
| Make a **cluster**, set up HA, DRS or EVC, or a **distributed switch** | [Clusters and network](clusters-and-network.md) |
| Renew a **certificate** | [Certificates](../security/encryption.md) |
| **Update or upgrade** vCenter | [Install & Upgrade](install-upgrade.md) |
| Fix a **broken service** | [vCenter outage](../../../operations/runbooks/vcenter-outage.md) |

## Before you begin

- **Access:** *Read-only* is enough to look. Each task below says what else it needs
- **Backup:** last night's file-based backup worked
- **PowerCLI:** connect first, with `Connect-VIServer <vcenter>`. It asks for the password
- **Notes:** save what you see before and after

## Add or Reconnect a Host

**A new host:** follow [Add a host to a cluster](../../../topics/scenarios/add-esxi-host-to-cluster.md). It needs DNS, the right time, and ports 443 and 902 open.

**A host that shows *Disconnected* or *Not responding*:**

1. Right-click it → **Connection → Connect**.
2. If it asks for the root password or about a new certificate, compare the thumbprint with the console of the host.
3. Still not connected? See [The host is not responding](../../esxi/operations/procedures.md#the-host-is-not-responding).

!!! warning "Don't remove and add the host to fix it"
    Its machines lose their folders, their history and their distributed switch settings ([KB 416633](https://knowledge.broadcom.com/external/article/416633)).

To empty or remove a host, see [ESXi procedures](../../esxi/operations/procedures.md).

## Give a Group Access

Access has three parts: **who** (a group), **what** (a role) and **where** (a folder, cluster or other object).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
w: "Who?\nA group"
r: "What?\nA role"
o: "Where?\nA folder"
p: "Permission"
w -> p
r -> p
o -> p
```

1. **Role:** Administration → **Access Control → Roles → New**. Tick only the privileges that they need. Or clone a role that fits almost.
2. Select the folder → **Permissions → Add**.
3. Choose the domain, the group and the role. Write the group's name exactly as in Active Directory.
4. Tick **Propagate to children**, then *OK*.
5. Test it with an account of that group.

```powershell
# Who has access to this folder?
Get-VIPermission -Entity (Get-Folder -Name 'Production') |
    Select-Object Principal, Role, Propagate, Entity
```

**Good habits:**

- Groups, not single people
- As low as possible: a folder, not the whole vCenter
- **Be careful with *Global Permissions*.** With *Propagate*, they apply to everything, in all linked vCenters
- **Before you remove a permission:** save the list above, and make sure that another administrator can sign in

More: [vCenter access control](../security/access-control.md).

## Sign In with Active Directory

Use **LDAPS**. *Integrated Windows Authentication* is gone in 9.0 ([KB 314324](https://knowledge.broadcom.com/external/article/314324)).

1. Administration → **Single Sign On → Configuration → Identity Sources → Add**.
2. Choose **Active Directory over LDAP**.
3. Fill in the fields:

| Field | Example |
|---|---|
| Base DN for users | `OU=Staff,DC=example,DC=com` |
| Base DN for groups | `OU=Groups,DC=example,DC=com` |
| Domain name | `example.com` |
| Domain alias | `EXAMPLE` |
| User name | `svc-vcenter@example.com`. It only needs to read |
| Server | `ldaps://dc01.example.com:636`, and a second one |
| Certificate | The one of your domain controllers, or of the CA that signed it |

4. **Nobody has access yet.** Now [give a group access](#give-a-group-access).
5. Test it in a private browser window, and stay signed in as `administrator@vsphere.local` until it works.

**A new certificate on the domain controllers?** Then remove this entry and add it again. Otherwise nobody from the domain can sign in. Note the end date.

Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-authentication/vsphere-authentication-with-vcenter-single-sign-on/configuring-vcenter-single-sign-on/add-a-vcenter-single-sign-on-identity-source/active-directory-ldap-server-identity-source-settings.html).

## Make an Alarm

vCenter already has many alarms. **Look there first,** and just add your email address.

1. **Mail server:** vCenter → Configure → Settings → **General → Edit → Mail**.
2. Select the vCenter, a cluster or a folder → Configure → **Alarm Definitions → Add**.
3. Enter a name, and what it watches: hosts, machines, datastores.
4. Set the rule. For several conditions, **all** must be true. For *either one*, make two alarms.
5. Tick **Send email notifications**, and enter the address.
6. Optional: a second rule for *Critical*, and when it goes back to green.

An alarm also applies to everything below the object. Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-monitoring-and-performance/monitoring-events-and-alarms/set-an-alarm-in-the-vsphere-client/specify-alarm-rules.html).

```powershell
# Which alarms are switched off?
Get-AlarmDefinition | Where-Object { -not $_.Enabled } | Select-Object Name, Entity
```

## Back Up vCenter

Use the [backup runbook](../../../operations/runbooks/vcenter-backup.md). It shows how to start a backup, set a schedule and check it.

To start one from a script, put the settings in a file that only you can read, `backup.json`, and delete it afterwards. `seat` adds the history: statistics, events and tasks. The encryption password needs 8 to 20 characters.

```json
{
  "location_type": "SFTP",
  "location": "sftp://backup.example.com/vcenter",
  "location_user": "vcbackup",
  "location_password": "<password>",
  "backup_password": "<encryption-password>",
  "parts": ["seat"]
}
```

```bash
CA=/path/to/vcenter-ca.pem      # the CA that signed the vCenter certificate
# Asks for the password, and shows a session ID
curl -s --cacert "$CA" -X POST "https://<vcenter>/api/session" -u 'administrator@vsphere.local'
# Which optional parts are there?
curl -s --cacert "$CA" "https://<vcenter>/api/appliance/recovery/backup/parts" \
  -H "vmware-api-session-id: <session-id>"
# Start the backup
curl -s --cacert "$CA" -X POST "https://<vcenter>/api/appliance/recovery/backup/job" \
  -H "vmware-api-session-id: <session-id>" -H "Content-Type: application/json" -d @backup.json
# Look at the jobs
curl -s --cacert "$CA" "https://<vcenter>/api/appliance/recovery/backup/job" \
  -H "vmware-api-session-id: <session-id>"
```

Source: [Broadcom's API reference](https://developer.broadcom.com/xapis/vsphere-automation-api/latest/api/appliance/recovery/backup/job/post/).

## Link Several vCenters

So that you see them all in one vSphere Client.

| Version | How |
|---|---|
| 9.x | **vCenter linking** in VCF Operations, for up to 15 vCenters. Roles and tags are **not** copied between them |
| 8.0 | **Enhanced Linked Mode.** You choose it when you install a vCenter: *Join an existing SSO domain* |

**Enhanced Linked Mode is deprecated in 9.0.** It still works, but don't start with it now. You have to end it before you can use the new linking ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/fleet-management/linking-vcenter-systems-in-vmware-cloud-foundation-operations.html)).

Do linked vCenters still talk to each other? On the appliance:

```bash
# Asks for the password. Each partner should show: Host available: Yes
/usr/lib/vmware-vmdir/bin/vdcrepadmin -f showpartnerstatus -h localhost -u administrator
```

## Verify

- [ ] No new alarms, and the task shows *Completed*
- [ ] All hosts are connected
- [ ] The people who need access can sign in, and others can't
- [ ] The test email of the alarm arrived
- [ ] The newest backup is complete

## See also

- [vCenter — Health Checks](health-checks.md)
- [vCenter — Common Issues](../troubleshooting/common-issues.md)
- [vCenter — CLI Reference](cli-reference.md)
