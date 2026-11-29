---
tags:
  - commvault
  - deployment
search:
  boost: 1.5
---

```d2
direction: right

plan: "Plan" {shape: oval}
prerequisites: "Prerequisites" {shape: rectangle}
install_commserve_primary_server: "Install CommServe (Primary Server)" {shape: rectangle}
install_mediaagent: "Install MediaAgent" {shape: rectangle}
configure_a_storage_library: "Configure a Storage Library" {shape: rectangle}
install_client_agents: "Install Client Agents" {shape: rectangle}
create_a_storage_policy: "Create a Storage Policy" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> prerequisites
prerequisites -> install_commserve_primary_server
install_commserve_primary_server -> install_mediaagent
install_mediaagent -> configure_a_storage_library
configure_a_storage_library -> install_client_agents
install_client_agents -> create_a_storage_policy
create_a_storage_policy -> validate
```

## Before you begin

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: How to Install Commvault Software](https://www.youtube.com/watch?v=sip-YLCcgeg){ .md-button }
<!-- /video-link -->

- **Access:** admin credentials for the target system and any upstream dependencies (DNS, NTP, vCenter, directory services)
- **Timing:** safe to run during a scheduled maintenance window; allow 1-2 hours for initial deployment
- **Dependencies:** network connectivity verified; DNS resolvable; NTP configured; any licence keys available
- **Logging:** record every IP address, hostname, and credential set assigned during this deployment

---

# CommVault — Initial Deployment

This guide covers deploying a CommVault CommCell environment from scratch — from
CommServe installation through MediaAgent configuration, client onboarding, policy
creation, and first-backup validation.

---

## Prerequisites

### Hardware and OS

- Windows Server 2016, 2019, 2022 or 2025 ([CommServe system requirements](https://documentation.commvault.com/11.46/commcell-console/commserve_server_system_requirements_windows.html)); a Linux CommServe is also supported ([Installing the CommServe Server in a Linux Environment](https://documentation.commvault.com/11.44/commcell-console/installing_commserve_server_in_linux_environment.html))
- Minimum 8 vCPU, 16 GB RAM for CommServe; 32 GB recommended in production
- 200 GB+ free disk for CommServe DB and working space (SSD strongly recommended)
- MediaAgent servers: Windows or Linux, sized by throughput requirements

### SQL Server

- Microsoft SQL Server 2022 Standard is installed during a fresh CommServe installation; upgrades to 11.36 and later move existing instances to SQL Server 2022
- The SQL Server instance must be dedicated to Commvault and cannot be shared with other applications
- CommVault creates its own database (`CommServ`); the installer handles schema
- The CommServe service account needs `sysadmin` on the SQL instance during install,
  `db_owner` ongoing

### Java Runtime

- Java JRE 11+ is bundled with the CommVault installer; no separate install required
  on modern releases
- Legacy environments may require a manual JRE installation if the bundled version
  fails a compatibility check

### Service Account

- Create a dedicated domain account (e.g. `SVC-CommVault`)
- Grant it **Local Administrator** on the CommServe server
- Grant it **Local Administrator** on all MediaAgent and client servers
- The account is used for the CommVault services and push installation

### Network Ports

| Port | Protocol | Purpose |
|------|----------|---------|
| 8400 | TCP | Commvault Communications Service (GxCVD), default CVD port on all machines |
| 8401 | TCP | Server Event Manager (GxEvMgrS) on the CommServe — CommCell Console access |
| 8403 | TCP | Commvault firewall/tunnel port (GxFWD, CVD port + 3) — all data and control traffic through firewalls |
| 80, 443 | TCP | Command Center (browser access) |
| 1433 (TCP), 1434 (UDP) | TCP/UDP | Direct SQL Server access to the CommServe from Web Server / Workflow Engine |

Source: [Required Ports and Use Case-Specific Ports](https://documentation.commvault.com/v11/commcell-console/port_requirements_for_commvault.html),
[TCP Ports Used for Services](https://documentation.commvault.com/11.44/commcell-console/tcp_ports_used_for_services.html).
Jobs also use dynamic ports from the OS range unless a firewall configuration restricts them.

Ensure all firewall rules are in place before starting installation.

### Storage Planning

- CommServe DB size scales with the number of clients and jobs; allow 50–100 GB
  initially, growing over time
- MediaAgent index cache: 128 GB+ per MediaAgent (SSD preferred)
- Deduplicated store (DDB) requires fast I/O; use SSD or NVMe for DDB volumes

---

## Install CommServe (Primary Server)

### Step 1 — Download the Installer

1. Log in to the Commvault Support Portal (`support.commvault.com`) and open **Downloads & Packages**.
2. Download the installation package for the current LTS release (11.44) or the release you have chosen.
3. Copy to the CommServe target server.

### Step 2 — Launch Setup

1. Run `Setup.exe` as a local administrator.
2. Select **Install packages on this computer**.
3. Choose **CommServe** from the component list.

### Step 3 — CommCell Configuration

- **CommCell name**: enter a unique name (e.g. `COMMCELL-PROD`). This cannot be
  changed after installation.
- **CommServe host**: the FQDN of this server. Must be DNS-resolvable from all
  clients.
- **SQL instance**: enter `SERVER\INSTANCE` or use the default local instance.
- The installer creates the `CommServ` database and runs schema migrations.

### Step 4 — Service Account

- Enter the `DOMAIN\SVC-CommVault` account and password.
- The installer grants the account required SQL and local rights automatically.

### Step 5 — Firewall Exceptions

- Open the Commvault ports 8400, 8401 and 8403 in Windows Firewall (or your
  third-party firewall) on the CommServe.
- Accept, or configure manually if a third-party firewall is in use.

### Step 6 — Complete Installation

- Click **Finish** and wait 20–30 minutes for the CommServe to initialize.
- After completion, open the **CommCell Console** (Java-based) or browse to
  `https://<webserver>/commandcenter` for the **Command Center** (web UI, ports 80/443).
- Verify the CommServe services are running (for example **Commvault Communications
  Service (GxCVD)**) in **Commvault > Process Manager**.

---

## Install MediaAgent

MediaAgents manage data movement between clients and storage libraries.

### Step 1 — Push Install from CommCell Console

1. In the CommCell Console, go to **Client Computers** → right-click →
   **Install Software**.
2. Choose **Install on a new client**.
3. Enter the target hostname and credentials (local admin account).

### Step 2 — Component Selection

- Select **MediaAgent** as the package to install.
- Optionally add **File System Agent** if this server will also be backed up.

### Step 3 — Point to CommServe

- The installer pre-fills the CommServe hostname from the console session.
- Confirm the hostname is the FQDN.

### Step 4 — Registration

- The MediaAgent registers with the CommCell automatically after install.
- Verify it appears under **Storage Resources** → **MediaAgents** in the console.
- Status should show **Ready**.

### Step 5 — Index Cache Location

- Right-click the MediaAgent → **Properties** → **Index Cache**.
- Set the index cache path to a fast local volume (128 GB+ SSD).
- Restart the MediaAgent services after changing the path.

---

## Configure a Storage Library

Libraries define the physical or cloud storage attached to a MediaAgent.

### Step 1 — Open Library Configuration

In CommCell Console → **Storage Resources** → **Libraries** → right-click →
**Add Library**.

### Step 2 — Library Types

| Type | When to Use |
|------|-------------|
| Disk Library | NAS share, SAN LUN, or local path on MediaAgent |
| Cloud Library | AWS S3, Azure Blob, Google Cloud Storage, etc. |
| Tape Library | Physical or virtual tape (VTL) |

### Step 3 — Disk Library (Most Common)

1. Select **Disk Library**.
2. Enter the MediaAgent that owns this library.
3. Enter the mount path (e.g. `E:\CommVaultData` or UNC `\\NAS\CVBackups`).
4. For NAS paths, enter credentials with write access.
5. Set the **Low water mark** (minimum free space before jobs are held).

### Step 4 — Cloud Library

1. Select **Cloud Library** → choose the provider.
2. Enter cloud credentials (access key, secret, or storage account key).
3. Enter bucket/container name and region.
4. Set a **Served by MediaAgent** — all data flows through this server.

### Step 5 — Enable Deduplication (Optional but Recommended)

- On a Disk Library, enable **Software Deduplication** under the mount path
  properties.
- Set the Deduplication Database (DDB) location to a fast SSD volume.
- DDB location should not be on the same volume as backup data.

---

## Install Client Agents

Clients are the servers, VMs, or workstations being protected.

### Step 1 — Push Installation

1. CommCell Console → right-click **Client Computers** →
   **Install Software** → **Install on a new client**.
2. Enter the target hostname and admin credentials.
3. Select the agent package:
   - **Windows File System Agent** — for Windows servers
   - **Linux File System Agent** — for Linux servers
   - **Virtual Server Agent (VSA)** — for VMware/Hyper-V protection
   - **SQL Server Agent** — for application-consistent SQL backups
   - **Exchange Agent**, **Oracle Agent**, etc. as needed

### Step 2 — VMware Virtual Server Agent

For VMware backups, install VSA on a proxy server (Windows or Linux):

1. Select **Virtual Server Agent** and enter the proxy hostname.
2. After install, configure the vCenter under
   **Virtualization** → **VMware** → **Add vCenter**.
3. Enter vCenter credentials (read + snapshot permissions minimum).

### Step 3 — Verify Client Registration

After installation, the client appears under **Client Computers** in the console
with status **Ready**.

---

## Create a Storage Policy

Storage policies define how data is moved to and between storage targets.

### Step 1 — New Storage Policy

CommCell Console → **Policies** → **Storage Policies** → right-click →
**New Storage Policy**.

### Step 2 — Policy Configuration

- **Policy name**: e.g. `SP-Daily-Disk-Tape`
- **Primary copy** (required): select the disk library for initial backup landing
  target. Set retention (e.g. 30 days / 2 cycles).
- **Secondary copy** (optional): select a tape library or cloud library for
  long-term retention. Set retention independently (e.g. 1 year).

### Step 3 — Deduplication and Compression

- Enable **Software Compression** on the primary copy unless the library has
  hardware compression.
- Enable **Client-side Deduplication** if clients have sufficient CPU and the
  network is a bottleneck.

### Step 4 — Copy Precedence

- Set secondary copy jobs to run at a defined time (e.g. 02:00 daily) to prevent
  tape/cloud operations from competing with backup windows.

---

## Create a Subclient and Backup Schedule

Subclients define what data is protected and when.

### Step 1 — Locate the Client

CommCell Console → **Client Computers** → expand the client →
**File System** (or the relevant agent) → **defaultBackupSet** →
right-click **default** (subclient) → **Properties**.

### Step 2 — Configure Content

- Go to the **Content** tab.
- Add the paths to protect (e.g. `C:\`, `D:\Data`, or specific folders).
- Add exclusions as needed (temp files, log directories, OS folders already
  covered by system state).

### Step 3 — Assign Storage Policy

- Under the **Storage Device** tab, select the storage policy created above.
- Select the appropriate copy (usually the primary disk copy).

### Step 4 — Set the Schedule

- Under the **Schedules** tab, click **Add**.
- Create a **Full** schedule (e.g. weekly on Sunday at 21:00).
- Create an **Incremental** schedule (e.g. daily Monday–Saturday at 22:00).
- Enable **Automatic Schedule** to let CommVault manage catch-up runs.

### Step 5 — Additional Subclients

For complex clients, create multiple subclients with different content paths,
storage policies, or schedules. For example, separate a database volume from
a general file system volume to assign different retention.

---

## Validate the Deployment

### Step 1 — Run a Full Backup

1. Right-click the subclient → **Backup** → **Full**.
2. Monitor progress in **Job Controller** (CommCell Console) or **Job History**
   in Command Center.
3. A successful job ends in **Completed** state. Other terminal states
   (Completed w/ one or more errors, Failed, Killed) indicate a problem to investigate
   ([job statuses](https://documentation.commvault.com/11.46/commcell-console/qlist_job.html)).

### Step 2 — Review Job Details

- Open the completed job → **View Logs** to inspect the detail log.
- Check data protected (GB), transfer rate, and deduplication ratio.
- Confirm the storage policy copy shows the data in **Storage Policy Copy Details**.

### Step 3 — Test Restore

1. Right-click the client → **Browse and Restore** → browse to a known file.
2. Restore to an alternate path (e.g. `C:\RestoreTest\`) to avoid overwriting
   live data.
3. Verify the file is intact and accessible after restore.

### Step 4 — Confirm Alerts

- Go to **Alerts** → **Add Alert** in CommCell Console.
- Create alerts for: job failure, disk library low space, MediaAgent offline.
- Set the delivery method to email (SMTP settings under
  **Control Panel** → **Email Server**).
- Trigger a test alert to verify email delivery.

### Step 5 — Document the Deployment

Record the following for the operations runbook:

- CommServe hostname, IP, SQL instance, CommCell name
- MediaAgent hostnames and storage library paths
- Storage policy names and retention settings
- Client list with agent types and subclient content paths
- Backup schedule summary
- Alert recipients and SMTP server

---

## Verify

- Confirm the service or component is running and reachable
- Check management UI for any errors or warnings
- Run a basic functional test (login, read, write) to confirm end-to-end operation

---

## See also

- [Commvault — Procedures](../operations/procedures/)
- [Commvault — Common Issues](../troubleshooting/common-issues/)
- [Commvault — How It Works](../architecture/how-it-works/)
