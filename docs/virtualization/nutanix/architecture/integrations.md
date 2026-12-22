---
tags:
  - nutanix
  - architecture
  - integrations
description: "Connect a Nutanix cluster to Prism Central, Active Directory, vCenter, backup products, mail, SNMP and syslog, and automate it with the v4 API."
---
# Nutanix — Integrations

<div class="kb-summary">
How to connect a cluster to Prism Central, directory services, vCenter, backup, monitoring and automation, with the limits to know before you start.

*Applies to: AOS 7.x · Prism Central pc.7.x*
</div>

```d2
direction: right

ad: "Active Directory\nor SAML provider"
pc: "Prism Central"
pe: "Cluster\n(Prism Element)"
vc: "vCenter Server\nESXi clusters only"
bk: "Backup product"
mon: "Mail, SNMP, syslog"
auto: "Scripts and tools"

ad -> pc: "sign-in"
ad -> pe: "sign-in"
pc <-> pe: "9440"
pe <-> vc: "443"
bk -> pe: "snapshots, changed blocks"
pe -> mon: "alerts and logs"
auto -> pc: "v4 API"
```

---

## Prism Central

!!! warning "Choose the right Prism Central the first time"
    A cluster can belong to only one Prism Central. Nutanix advises against unregistering, because you lose policies, roles and features. From AOS 7.3, a cluster that you unregister **can't go back** to the same Prism Central.

**Before you start:** sign in once to Prism Central as `admin` and change the password. Open port 9440 in both directions between Prism Central and all CVMs, plus the cluster's virtual IP.

1. In Prism Element, run **Health → Actions → Run Checks** and fix what fails.
2. Go to **Settings → Prism Central Registration → Register or deploy new Prism Central**.
3. Choose **Connect**, then **Next**.
4. Enter the Prism Central address, the port and the `admin` account, and choose **Connect**.

The password is used once. Changing it later doesn't break the connection.

**Check it:**

```bash
ncli multicluster get-cluster-state
```

---

## Active Directory

Set up the directory in both places, because Prism Element and Prism Central keep separate settings.

| | Prism Element | Prism Central |
|---|---|---|
| Add the directory | Settings → Authentication → Directory List → New Directory | Admin Center → IAM → IdP Configuration → Add Identity Provider |
| Give access | Settings → Role Mapping | Admin Center → IAM → Authorization Policies |

Use `ldaps://`. The full steps are in [Authentication](../../security/authentication/) and [Access Control](../../security/access-control/).

---

## vCenter Server (ESXi clusters only)

1. In Prism Element, go to **Settings → vCenter Registration → vCenter Integration**.
2. Prism finds the vCenter Server that manages the hosts. Choose **Connect**.
3. Choose **Extension** or **SSO** as the authentication method, and sign in with a vCenter administrator account.

You can then create and manage ESXi VMs from Prism. Don't change the port number that Prism fills in.

---

## Backup products

Nutanix lists these vendors with backup support for AHV: Arcserve, Cohesity, Commvault, Druva, HYCU, Rubrik, Veeam and Veritas NetBackup. On ESXi, products that use VMware's backup API work as usual.

| Product | How it reads the data |
|---|---|
| Veeam | Takes a snapshot through the Nutanix API, attaches the disks to a **worker** VM on the cluster, and reads them there |
| NetBackup | Agentless. An **AHV access host** moves the data |
| Commvault | Streaming through a proxy on the cluster, or snapshots with IntelliSnap |
| HYCU | Agentless, runs as a VM on the cluster |

- Check the vendor's compatibility list **before every AOS upgrade**. New AOS releases often need a newer backup version. For example, Veeam lists the exact plug-in version for each release.
- For databases, use application-consistent backups. A plain VM snapshot is only crash-consistent.
- Snapshots on the cluster aren't a backup. Keep a copy on other storage. See [Backup & Restore](../../operations/backup-restore/).

---

## Monitoring

### Alert mail

**Settings → SMTP Server** for the mail server, then **Settings → Alert Email Configuration** for the recipients. Send a test:

```bash
ncli cluster get-smtp-server
ncli cluster send-test-email recipient=<you@example.com> subject="Nutanix test"
```

### SNMP

Use SNMP v3. Version 2c can only send traps, so your monitoring tool can't query the cluster with it.

1. **Settings → SNMP → Enable SNMP**.
2. Download the MIB there and load it in your monitoring tool.
3. Add a user with SHA and AES. MD5 isn't supported.
4. Add your monitoring server as a trap receiver, with that user.

```bash
ncli snmp get-status
ncli snmp list-users
ncli snmp list-traps
```

### Syslog

```bash
ncli rsyslog-config add-server name=<name> host=<syslog-server> port=<port> network-protocol=tcp
ncli rsyslog-config add-module server-name=<name> module-name=AUDIT level=INFO
ncli rsyslog-config set-status enable=true
ncli rsyslog-config list-servers
```

Check in your log server that messages arrive. Don't assume it works because the commands gave no error.

### Metrics

Prism keeps performance history and has its own analysis pages and reports. For other tools, read the metrics through the v4 API. Nutanix Objects also has a built-in Prometheus exporter. There is no general Nutanix exporter that Nutanix supports for AOS clusters, so test community exporters carefully and give them a view-only account.

---

## Automation with the v4 API

The v4 API runs on **Prism Central** only. It's the version to use for anything new. The older versions (v0.8, v1, v2, v3) appear for the last time in the releases planned for the second quarter of 2027.

```bash
# List VMs. curl asks for the password, so it doesn't end up in your shell history
curl -sS -u <user> "https://<prism-central-name>:9440/api/vmm/v4.0/ahv/config/vms?\$limit=10" \
  -H "Accept: application/json"
```

- Use a service account with only the rights it needs, not `admin`.
- Keep certificate checks on. Install a certificate from your own authority on Prism Central.
- Nutanix has SDKs for Python, Java, JavaScript and Go, plus Terraform and Ansible support. Start at [developers.nutanix.com](https://developers.nutanix.com/).

---

## Services that run on Nutanix

| Service | What it is | Older name |
|---|---|---|
| Files | SMB and NFS file shares | AFS |
| Objects | S3-compatible object storage | Buckets |
| Volumes | iSCSI and NVMe/TCP block storage for servers outside the cluster | ABS |
| Flow Network Security | Firewall rules between VMs | — |
| Self-Service | Application blueprints and automation | Calm |
| Nutanix Kubernetes products | Kubernetes clusters | Karbon |

Each has its own guide, version and support dates. Files, for example, deploys at least three file server VMs for high availability.

---

## Sources

- [Register a cluster with Prism Central](https://portal.nutanix.com/page/documents/details?targetId=Web-Console-Guide-Prism:mul-register-wc-t.html)
- [Unregister a cluster](https://portal.nutanix.com/page/documents/details?targetId=Prism-Central-Guide-vpc_7_5:mul-unregister-wc-t.html)
- [Register with vCenter](https://portal.nutanix.com/page/documents/details?targetId=Web-Console-Guide-Prism-v7_6:wc-vcenter-server-register-t.html)
- [Third-party backup products](https://portal.nutanix.com/page/documents/solutions/details?targetId=BP-2005-Data-Protection:third-party-backup-products.html)
- [SNMP on Nutanix](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA0600000008bAECAY)
- [API versions](https://www.nutanix.dev/api-reference-v4)

## See also

- [Nutanix — Ports](../ports/)
- [Nutanix — How It Works](../how-it-works/)
