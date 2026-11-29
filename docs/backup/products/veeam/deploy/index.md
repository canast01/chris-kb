---
tags:
  - deployment
  - veeam
search:
  boost: 1.5
---

```d2
direction: right

plan: "Plan" {shape: oval}
prerequisites: "Prerequisites" {shape: rectangle}
install_veeam_backup_replication_ser: "Install Veeam Backup & Replication Server" {shape: rectangle}
add_vcenter_hypervisor: "Add vCenter / Hypervisor" {shape: rectangle}
add_backup_proxies: "Add Backup Proxies" {shape: rectangle}
add_backup_repositories: "Add Backup Repositories" {shape: rectangle}
create_first_backup_job: "Create First Backup Job" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> prerequisites
prerequisites -> install_veeam_backup_replication_ser
install_veeam_backup_replication_ser -> add_vcenter_hypervisor
add_vcenter_hypervisor -> add_backup_proxies
add_backup_proxies -> add_backup_repositories
add_backup_repositories -> create_first_backup_job
create_first_backup_job -> validate
```

## Before you begin

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: Veeam Software Appliance v13: Install, Configure & Conquer! (Full Walkthrough)](https://www.youtube.com/watch?v=SEWrFKeIbCQ){ .md-button }
<!-- /video-link -->

- **Access:** admin credentials for the target system and any upstream dependencies (DNS, NTP, vCenter, directory services)
- **Timing:** safe to run during a scheduled maintenance window; allow 1-2 hours for initial deployment
- **Dependencies:** network connectivity verified; DNS resolvable; NTP configured; any licence keys available
- **Logging:** record every IP address, hostname, and credential set assigned during this deployment

---

# Veeam — Initial Deployment

This guide walks through deploying Veeam Backup & Replication from bare metal to a
fully operational backup environment. Steps cover server installation, infrastructure
onboarding, proxy and repository configuration, and first-job validation.

---

## Prerequisites

### Hardware and OS

- v13 ships as the Linux-based Veeam Software Appliance (ISO/OVA) or as a Windows installer
- Windows-based backup server: 64-bit Windows Server 2016, 2019, 2022 or 2025
- Minimum 8 cores (vCPUs) and 16 GB RAM plus 500 MB RAM per concurrent job (both appliance and Windows)
- Windows disk space: 5 GB for the product, 10 GB per 100 VMs for the guest file system catalog, at least 100 GB recommended for the Instant VM Recovery cache, at least 10 GB for logs
- Source: <https://helpcenter.veeam.com/docs/vbr/userguide/system_requirements_backup_server.html>

### SQL Server

- v13 setup includes PostgreSQL 17 (the installer can create a new instance with a `VeeamBackup` database); PostgreSQL 14.x/15.x are also supported
- Microsoft SQL Server 2016–2025 (existing instance only) is supported for Windows-based backup servers; Express editions are size-limited (50 GB for SQL Server 2025 Express, 10 GB for earlier Express versions)
- Case-sensitive SQL collations are not supported

### Network Ports

| Port | Protocol | Purpose |
|------|----------|---------|
| 443 | TCP | v13: console, Web UI and REST API to the backup server (v12: 9392 + 9420 console, 9419 REST) |
| 6162, 2500–3300 | TCP | Veeam Data Mover between proxy, repository, and backup server (2500–3300 is failover) |
| 443 | TCP | vCenter and ESXi API access |
| 902 | TCP | ESXi host data transfer |
| 6160 | TCP | Veeam Installer Service on managed Windows and Linux servers |

See [Veeam — Ports](../architecture/ports.md) for the full list.

### Domain and Service Accounts

- VBR server must be domain-joined (or workgroup with consistent local accounts)
- The Veeam Backup Service runs as LOCAL SYSTEM by default; if you use a custom account, it needs the permissions in Veeam's "Permissions for Veeam Backup & Replication Services" topic
- Use a dedicated vCenter account that holds the vSphere privileges required by Veeam (see the Veeam permissions reference for your version) — a read-only role is not sufficient for backup
- DNS resolution for all target hosts must be forward and reverse resolvable

---

## Install Veeam Backup & Replication Server

### Step 1 — Obtain the ISO

1. Download the latest Veeam Backup & Replication installation image from the
   Download Veeam Products page (my.veeam.com or `veeam.com/downloads`).
2. Mount the ISO on the Windows Server target (double-click or use
   `Mount-DiskImage` in PowerShell).

### Step 2 — Launch the Installer

1. Autorun opens a splash screen; if Autorun is disabled, run `Setup.exe` from the image.
2. In the splash screen, click **Install**.

### Step 3 — Select Components

At the **Select Veeam Backup & Replication Component** step, select
**Install Veeam Backup & Replication**
(<https://helpcenter.veeam.com/docs/vbr/userguide/install_vbr_select_component.html>).

### Step 4 — License

- Enter your license file (`.lic`) or select *Free* for the Community Edition.
- Socket-based and instance-based licenses are supported; instance-based is common
  for virtual environments.

### Step 5 — SQL Configuration

- Choose the database engine: **PostgreSQL** (install a new instance or use an existing one, `HOSTNAME:PORT`) or **Microsoft SQL Server** (existing instance only, `HOSTNAME\INSTANCE`).
- Select Windows or native database authentication.
- A new PostgreSQL instance is created with a database named `VeeamBackup`
  (<https://helpcenter.veeam.com/docs/vbr/userguide/install_vbr_sql.html>).

### Step 6 — Service Account

- The Veeam Backup Service runs as **LOCAL SYSTEM** by default (recommended), or as a custom `DOMAIN\USERNAME` account; gMSA is not supported
  (<https://helpcenter.veeam.com/docs/vbr/userguide/install_vbr_account.html>).

### Step 7 — Complete Installation

- Review the summary, click **Install**, and wait 10–15 minutes.
- After completion, the VBR Console opens automatically.
- Verify the VBR services are running in `services.msc`:
  - `Veeam Backup Service`
  - `Veeam Broker Service`
  - `Veeam Mount Service`

---

## Add vCenter / Hypervisor

### Step 1 — Open Managed Servers

In the VBR Console, navigate to **Backup Infrastructure** → **Managed Servers**.

### Step 2 — Add VMware vCenter

1. Click **Add Server** → **VMware vSphere** → **vCenter Server**.
2. Enter the vCenter FQDN or IP address.
3. Enter credentials for the dedicated vCenter account that holds the privileges
   Veeam requires for backup and restore.
4. Click **Next** → accept the certificate fingerprint.

### Step 3 — Scan Inventory

- VBR connects to vCenter and enumerates all datacenters, clusters, hosts, and VMs.
- Verify the inventory tree appears under **Backup Infrastructure** →
  **Virtual Infrastructure**.
- For standalone ESXi hosts (no vCenter), choose **ESXi host** instead and enter
  the host address and root credentials.

---

## Add Backup Proxies

Backup proxies offload data movement from the VBR server.

### Step 1 — Add the Proxy Server

1. In VBR Console, go to **Backup Infrastructure** → **Backup Proxies**.
2. Click **Add VMware Backup Proxy**.
3. Select an existing managed server or add a new Windows/Linux server.

### Step 2 — Configure Transport Mode

| Mode | When to Use |
|------|-------------|
| Direct SAN Access | Proxy has direct FC/iSCSI access to production datastores |
| Virtual Appliance (HotAdd) | Proxy is a VM on the same ESXi host or cluster |
| Network (NBD/NBDSSL) | Fallback; uses ESXi management network — lower throughput |
| Backup from Storage Snapshots | Array integration (NetApp, HPE, etc.) |

- Choose the appropriate mode or set to **Automatic** to let VBR decide.
- Set **Max concurrent tasks** — the recommended value is calculated automatically; Veeam's example is up to 8 tasks for a 4-core CPU and 16 for an 8-core CPU (one task per VM disk).

### Step 3 — Linux Proxy (Optional)

For Linux-based proxies (higher throughput, lower cost):

1. Add the Linux server under **Managed Servers** first.
2. Under **Backup Proxies**, add **Linux backup proxy**, select the managed Linux host.
3. VBR deploys the Veeam Data Mover service over SSH automatically.

---

## Add Backup Repositories

Repositories are where backup files are stored.

### Step 1 — Add a Repository

1. Go to **Backup Infrastructure** → **Backup Repositories**.
2. Click **Add Repository**.
3. Select the repository type:
   - **Direct attached storage** — Windows or Linux path
   - **SMB share** — network path (CIFS/NFS)
   - **Object storage** (S3-compatible) — AWS S3, MinIO, Wasabi, etc.
   - **Deduplication appliance** — DataDomain, StoreOnce, ExaGrid

### Step 2 — Windows / Linux Path

- Enter server and path (e.g. `E:\VeeamBackups`).
- Set **Concurrent tasks** (controls how many backup jobs write simultaneously).
- Enable **Per-VM backup chains** for faster synthetic fulls and parallel restores.
- Set **Max backup file size** if splitting large chains across volumes.

### Step 3 — Object Storage Repository

- Choose **Amazon S3** or **S3 Compatible**.
- Enter endpoint URL, access key, secret key, and bucket name.
- Select a storage class (Standard, Infrequent Access, Glacier — note restore latency
  for archive tiers).
- Object storage is typically used as a **capacity tier** in a Scale-Out Backup
  Repository (SOBR), not as a standalone repository for primary backups.

---

## Create First Backup Job

### Step 1 — New Backup Job

In VBR Console, go to **Home** → **Jobs** → **Backup** → **Virtual Machine**.

### Step 2 — Select VMs

- Browse the vCenter inventory or search by name.
- Add individual VMs, folders, resource pools, or entire clusters.
- Exclusions can be set by tag or datastore.

### Step 3 — Assign Storage

- **Backup proxy**: set to **Automatic** or pin to a specific proxy.
- **Backup repository**: select the repository created above.
- **Restore points to keep**: typically 7–14 (daily) or 28 (with weekly/monthly GFS).

### Step 4 — Configure Guest Processing

Enable **Application-aware processing** for:

- VSS-consistent backups of Windows applications (SQL, Exchange, Active Directory)
- Transaction log truncation (SQL Server, Exchange)
- Pre/post freeze scripts

Enter guest OS credentials (domain admin or local admin on each VM).

### Step 5 — Schedule

- Set the job to run daily (e.g. 22:00) or on a specific interval.
- Enable **Retry failed items** (3 retries is common).
- Set **Backup window** to terminate the job if it runs past a defined time.

### Step 6 — Notifications

- Under **Advanced** → **Notifications**, configure SMTP settings and send
  a summary email to backup administrators on success and failure.

### Step 7 — Finish and Run

- Click **Finish**.
- Right-click the new job → **Start** to trigger the first run immediately.
- Monitor progress in the **Home** → **Last 24 Hours** view.

---

## Add Veeam ONE (Optional)

Veeam ONE provides monitoring, reporting, and capacity planning for VBR.

### Step 1 — Install Veeam ONE Server

- Run the Veeam ONE installer (from the same ISO or a separate download).
- Select components: **Veeam ONE Server**, **Veeam ONE Web UI**, **Veeam ONE Agent**.
- Point to an SQL instance for the Veeam ONE database.

### Step 2 — Connect to VBR

1. Open the Veeam ONE Web UI (`https://<server>:1239`).
2. Go to **Settings** → **Data Sources** → **Add** → **Veeam Backup & Replication**.
3. Enter the VBR server address and credentials.
4. Veeam ONE imports all jobs, repositories, and infrastructure objects.

### Step 3 — Configure Scope and Alarms

- Assign monitoring scope (specific VMs, jobs, or repositories).
- Review default alarm thresholds (repository free space, job failure count, RPO breach).
- Adjust thresholds to match your environment's baseline.
- Configure alarm notification recipients under **Settings** → **Notifications**.

---

## Validate the Deployment

### Step 1 — Run a SureBackup Job (Recommended)

SureBackup boots VMs from backup in an isolated virtual lab and tests recoverability.

1. Create a **Virtual Lab** under **Backup Infrastructure** → **Virtual Labs**.
2. Create an **Application Group** with the VMs to test.
3. Create a **SureBackup Job** → point to the backup job → assign the Virtual Lab.
4. Run the SureBackup job and verify each VM passes heartbeat and application tests.

### Step 2 — Instant VM Recovery Test

If SureBackup is not licensed:

1. Right-click a backup restore point → **Instant Recovery** → **VMware vSphere VM**.
2. Power on the recovered VM in an isolated network.
3. Confirm the VM boots and the guest OS is accessible.
4. Use **Migrate to Production** or **Stop Publishing** to clean up.

### Step 3 — Repository Health Check

- In the backup job settings, **Storage → Advanced → Maintenance**, enable the periodic
  health check for the latest restore point
  (<https://helpcenter.veeam.com/docs/vbr/userguide/backup_job_advanced_maintenance_vm.html>).
- Verify repository free space against your capacity threshold (for example, above 20%).

### Step 4 — Confirm Notifications

- Send a test email from the SMTP settings to confirm alerting is working.
- Verify Veeam ONE (if deployed) shows no critical alarms.

### Step 5 — Document the Deployment

Record the following for the operations runbook:

- VBR server hostname, IP, and SQL instance
- Service account names
- Repository paths and free capacity
- Backup job names and schedules
- Proxy server hostnames and transport modes
- Contact for backup alerts

---

## Verify

- Confirm the service or component is running and reachable
- Check management UI for any errors or warnings
- Run a basic functional test (login, read, write) to confirm end-to-end operation

---

## See also

- [Veeam — Procedures](../operations/procedures/)
- [Veeam — Common Issues](../troubleshooting/common-issues/)
- [Veeam — How It Works](../architecture/how-it-works/)
