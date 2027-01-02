---
tags:
  - architecture
  - netapp
description: "How ONTAP works with VMware, Active Directory, SnapCenter, Veeam, the REST API, cloud storage and monitoring tools."
---
# ONTAP — Integrations

<div class="kb-summary">
How ONTAP works with VMware, Active Directory, backup tools, scripts, cloud storage and monitoring.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

```d2
direction: right
o: "ONTAP cluster" {shape: cylinder}
vm: "VMware: datastores"
ad: "Active Directory: SMB sign-in"
bk: "SnapCenter or Veeam: backups"
api: "Scripts: REST API"
cl: "Object storage: cold data"
mon: "Monitoring: events and numbers"
vm -> o: "NFS, iSCSI, FC, NVMe"
ad <-> o: "Kerberos, DNS"
bk -> o: "makes snapshots"
api -> o: "HTTPS 443"
o -> cl: "FabricPool, HTTPS"
o -> mon: "mail, syslog, SNMP, REST"
```

Before you connect anything, check both versions in NetApp's [Interoperability Matrix](https://imt.netapp.com/matrix/). Give each tool **its own account with only the rights it needs**, not `admin`.

## VMware

- **NFS datastores:** ESXi mounts an ONTAP volume. Allow only the ESXi storage addresses in the export policy. ESXi needs root access (`-superuser sys`)
- **VMFS datastores:** ESXi uses LUNs over iSCSI or FC. Use several paths, with the settings in NetApp's [ESXi host guide](https://docs.netapp.com/us-en/ontap-sanhost/)
- **[ONTAP tools for VMware vSphere](https://docs.netapp.com/us-en/ontap-tools-vmware-vsphere-10/):** an appliance that makes datastores and protects them from vCenter. The current version is 10.6

**Faster copies on NFS (VAAI)** are off by default. Turn them on for the SVM, and also install the [NetApp NFS plug-in](https://docs.netapp.com/us-en/nfs-plugin-vmware-vaai/) on every ESXi host. For LUNs, you don't need this:

```bash
vserver nfs show -vserver svm_vmware -fields vstorage
vserver nfs modify -vserver svm_vmware -vstorage enabled
```

Official help: [NetApp, enable disable vmware vstorage over nfs](https://docs.netapp.com/us-en/ontap/nfs-admin/enable-disable-vmware-vstorage-over-nfs-task.html).

!!! warning "Don't start with vVols"
    Broadcom says that vVols are [deprecated from VCF 9.0](https://knowledge.broadcom.com/external/article/401070/deprecation-of-vmware-vsphere-virtual-vo.html), and a later version will remove them. On vSphere 8, only critical bugs still get a fix. Use NFS or VMFS for new storage, and plan to move old vVols.

## SnapCenter

SnapCenter makes backups that a database can use straight away. For virtual machines, the [SnapCenter plug-in for VMware](https://docs.netapp.com/us-en/sc-plugin-vmware-vsphere/) is a separate appliance. See [SnapCenter](../../snapcenter/index.md).

## Active Directory and SMB

Set up DNS and time first. Most failed joins come from those two:

```bash
vserver services name-service dns check -vserver svm1
cluster date show
vserver cifs create -vserver svm1 -cifs-server FILES01 -domain corp.example.com -ou "OU=Storage,DC=corp,DC=example,DC=com"
vserver cifs domain discovered-servers show -vserver svm1
vserver cifs check -vserver svm1
```

Official help: [NetApp, create server active directory domain](https://docs.netapp.com/us-en/ontap/smb-config/create-server-active-directory-domain-task.html).

`vserver cifs create` asks for a domain account that may add computers to that OU. Type the password only when ONTAP asks.

## Veeam

Veeam can back up from ONTAP snapshots, so a virtual machine is held for a shorter time. Add the cluster or one SVM, with the [rights that Veeam lists](https://helpcenter.veeam.com/docs/vbr/userguide/netapp_ontap_permissions.html?ver=13).

- The **built-in** connection still [needs the old ONTAPI (ZAPI) interface](https://helpcenter.veeam.com/docs/vbr/userguide/storage_limitations_netapp.html?ver=13). Check this before you upgrade ONTAP
- There's also a separate [NetApp ONTAP plug-in](https://www.veeam.com/kb4904). **Don't use both for the same system and role**
- Volumes with SnapLock don't work with the built-in connection
- For SnapMirror active sync, add only **one** of the two SVMs

## REST API

Scripts talk to `https://` and the cluster management address, with `/api`. Your cluster has its own manual at `/docs/api`. NetApp also has a Python library (`netapp-ontap`) and an Ansible collection (`netapp.ontap`).

```bash
CA=/path/to/cluster-ca.pem
CLUSTER=cluster1.example.com
curl -s --cacert "$CA" -u api_reader "https://$CLUSTER/api/cluster?fields=version"
curl -s --cacert "$CA" -u api_reader "https://$CLUSTER/api/storage/volumes?fields=svm.name,space.used,space.size"
```

Official help: [NetApp, ontap automation](https://docs.netapp.com/us-en/ontap-automation/).

`curl` asks for the password, so it doesn't end up in your command history. **Never use `-k`.** It skips the certificate check. If the certificate fails, get the right CA certificate from the cluster's owner.

For programs, use certificates or [OAuth 2.0](https://docs.netapp.com/us-en/ontap/authentication/overview-oauth2.html), and a read-only role if they only read.

## Cloud and object storage

- **[FabricPool](https://docs.netapp.com/us-en/ontap/fabricpool/index.html)** moves cold data from a local tier to object storage. The data in the bucket is **part of your volumes, not a backup**. Never delete or change the bucket by hand
- **SnapMirror** copies volumes to Cloud Volumes ONTAP or another cluster. See [SnapMirror integrations](../../snapmirror/architecture/integrations.md)
- **[NetApp Console](https://docs.netapp.com/us-en/console-family/)** manages both your own and cloud systems. Until October 2025, it was called BlueXP

## Monitoring

| Tool | How it gets data |
|---|---|
| Mail or syslog | ONTAP sends events. See [Alerts](../../operations/alerts/index.md) |
| Prometheus and Grafana | [NetApp Harvest](https://netapp.github.io/harvest/) reads the numbers from ONTAP |
| Zabbix, Nagios and similar | SNMP. Use **version 3**, with a password and encryption |
| [Unified Manager](https://docs.netapp.com/us-en/active-iq-unified-manager/) | NetApp's own tool for alerts, space and speed |
| [Digital Advisor](https://docs.netapp.com/us-en/active-iq/) | AutoSupport messages. It shows known risks for your systems |

## See also

- [ONTAP — How It Works](how-it-works.md)
- [ONTAP — Design Standards](design-standards.md)
- [ONTAP — Ports](ports.md)
- [ONTAP — Access Control](../security/access-control.md)
