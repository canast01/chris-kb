---
tags:
  - dell
  - deployment
search:
  boost: 1.5
---

```d2
direction: right

plan: "Plan" {shape: oval}
prerequisites: "Prerequisites" {shape: rectangle}
rack_and_cable: "Rack and Cable" {shape: rectangle}
run_unisphere_initial_configuration_: "Run Unisphere Initial Configuration Wizard" {shape: rectangle}
configure_network_interfaces: "Configure Network Interfaces" {shape: rectangle}
create_storage_pools: "Create Storage Pools" {shape: rectangle}
configure_iscsi_or_fc_host_access: "Configure iSCSI or FC Host Access" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> prerequisites
prerequisites -> rack_and_cable
rack_and_cable -> run_unisphere_initial_configuration_
run_unisphere_initial_configuration_ -> configure_network_interfaces
configure_network_interfaces -> create_storage_pools
create_storage_pools -> configure_iscsi_or_fc_host_access
configure_iscsi_or_fc_host_access -> validate
```

## Before you begin

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: Dell Unity: Storage Provisioning and Initial Setup](https://www.youtube.com/watch?v=UeUVvuu1vfE){ .md-button }
<!-- /video-link -->


- **Access:** admin credentials for the target system and any upstream dependencies (DNS, NTP, vCenter, directory services)
- **Timing:** safe to run during a scheduled maintenance window; allow 1-2 hours for initial deployment
- **Dependencies:** network connectivity verified; DNS resolvable; NTP configured; any licence keys available
- **Logging:** record every IP address, hostname, and credential set assigned during this deployment

---

# Dell Unity XT — Initial Deployment

!!! warning "Only the Unity commands on this page were checked"
    The `uemcli` commands were checked against Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19,
    September 2026). The rest of this page, including sample output, version numbers and other vendors' steps,
    hasn't been checked yet. Check those details in Dell's documentation for your version.

This guide covers the initial deployment of a Dell Unity XT array from physical installation through validated host access. Applies to Unity XT 380, 480, 680, and 880 models running OE 5.x.

---

## Prerequisites

**Hardware checklist:**

- Rack space confirmed (2U for base chassis; additional DAEs if capacity expansion is included)
- Dual AC power circuits available — Unity XT uses N+1 redundant PSUs
- 10GbE or 25GbE switches for iSCSI/NFS management and data paths
- FC switches (Brocade or Cisco) if FC connectivity is planned
- Management workstation on same subnet or routed access to array management IP

**Software and licensing:**

- Dell EMC Unisphere for Unity (HTML5 interface, embedded on the array)
- License key files provided by Dell — Unity uses a capacity-based license model
- NTP server details for time synchronization
- LDAP/AD server details if directory-based authentication is required

**IP address plan:**

| Component          | IP            |
|--------------------|---------------|
| SP-A management    | 192.168.1.50  |
| SP-B management    | 192.168.1.51  |
| iSCSI port 0 SP-A  | 10.0.10.10    |
| iSCSI port 0 SP-B  | 10.0.10.11    |
| NAS pool NFS VIP   | 10.0.10.20    |

Adjust for your environment before proceeding.

---

## Rack and Cable

1. Mount the Unity XT chassis into the rack using the supplied rail kit. Tighten all four rack post screws before applying weight.
2. If DAE (Disk Array Enclosure) expansion shelves are included, rack them directly below the main chassis and cable the SAS expansion ports using the factory-labeled cables (SAS-A to SP-A, SAS-B to SP-B).
3. Connect PSU cables from each PSU to separate PDU circuits.
4. Connect SP-A and SP-B management Ethernet ports to your OOB management switch.
5. Connect iSCSI or FC data ports:
   - For iSCSI: connect 10/25GbE ports to data switches
   - For FC: connect 16/32Gb FC ports to SAN switches (cable at least two ports per SP to separate fabrics)
6. Power on the array. Initial boot takes 10–15 minutes. The SP-A and SP-B fault LEDs will be amber during boot and turn off (no fault) when the array is ready.

---

## Run Unisphere Initial Configuration Wizard

Unity XT embeds Unisphere directly on the array. No external server is needed for the initial setup wizard.

1. Connect a laptop directly to the array's service port Ethernet or to the same management VLAN and browse to `https://192.168.0.1` (factory default IP for SP-A management port).
2. Log in with default credentials: `admin` / `Password123#` — these are printed on the array's service tag. Change them immediately.
3. The **Initial Configuration Wizard** launches automatically on first login. Work through each page:
   - **DNS:** Enter your DNS server IP addresses.
   - **NTP:** Enter the NTP server address. Unity XT requires accurate time for replication and LDAP.
   - **SMTP:** Enter email relay server for alert notifications.
   - **Licenses:** Upload the `.lic` file provided by Dell. Without a valid license, capacity is limited to evaluation mode.
4. Accept the EULA and click **Finish**. Unisphere will reinitialize and redirect to the dashboard.
5. Change the admin password under **Settings > Users and Groups > admin > Change Password**.

---

## Configure Network Interfaces

After the wizard completes, configure data-path network interfaces.

**iSCSI interfaces:**

1. Navigate to **Settings > Network > iSCSI Interfaces**.
2. Click **Create** and fill in:
   - SP: SP-A
   - Port: ethernet port (e.g., `eth0`)
   - IP address / subnet mask / gateway
   - VLAN tag (if applicable)
3. Repeat for SP-B on the corresponding port. Ensure SP-A and SP-B iSCSI IPs are on the same subnet but different ports for multipath.

**FC interfaces:**

1. Navigate to **Settings > FC Initiators**.
2. FC ports appear automatically after cabling. Confirm all ports show **Link Up** status.
3. Note the WWPNs for each SP — these will be used in SAN zoning.

**NFS/SMB management interface (NAS):**

1. Navigate to **Settings > Network > File Interfaces**.
2. Create a NAS server interface with the NFS/SMB VIP and associate it with the NAS pool (created in the next step).

---

## Create Storage Pools

Unity XT uses storage pools that contain tiers (SSD, SAS, NL-SAS). All LUNs and file systems are provisioned from pools.

1. Navigate to **Storage > Pools > Create**.
2. Enter a pool name (e.g., `Pool_SSD`).
3. Choose pool type:
   - **All Flash** — all drives are SSD/NVMe
   - **Hybrid** — mix of SSD and spinning disk with auto-tiering
4. Add disk groups to the pool. Select the drives detected from the chassis and expansion shelves.
5. Set RAID type per disk group:
   - RAID-5 (4+1) or RAID-6 (6+2) for flash
   - RAID-6 (6+2) recommended for NL-SAS
6. Set pool alert threshold (e.g., alert when pool reaches 80% used).
7. Click **Create**. Pool initialization runs in the background and takes a few minutes.

Verify pool status:

```text
uemcli <switches> /stor/config/pool show -detail
```

Example from Dell's guide (selected lines):

```text
1:    ID                    = pool_13
      Total space           = 3815810007040 (3.4T)
      Remaining space       = 2777770098688 (2.5T)
      Subscription percent  = 31%
      Alert threshold       = 70%
      Health state          = OK (5)
```

---

## Configure iSCSI or FC Host Access

**iSCSI initiator registration:**

1. On the host, note the iSCSI initiator IQN:

```bash
cat /etc/iscsi/initiatorname.iscsi
```

2. In Unisphere, navigate to **Hosts > Create Host**.
3. Enter the host name and select **iSCSI** as the initiator type.
4. Add the host's IQN to the host object.
5. Set the host operating system type (Linux, Windows, VMware ESXi, etc.) — this sets the correct host I/O profile.

**FC initiator registration:**

1. Zone the host HBA ports to the Unity FC ports in the SAN fabric (single-initiator/single-target zones).
2. In Unisphere, navigate to **Hosts > Create Host**.
3. Select **Fibre Channel** as initiator type.
4. The host's logged-in WWPNs should appear in the discovery list — add them.

---

## Create First LUN or File System

**Block LUN:**

1. Navigate to **Storage > Block Storage > LUNs > Create**.
2. Enter a LUN name, select the pool, and set the size.
3. Set **Host access**: click **Add** and select the host created above.
4. Set the **LUN type** (thin is default). Click **Create**.
5. The LUN is immediately presented to the host. On a Linux host, rescan:

```bash
rescan-scsi-bus.sh
multipath -ll
```

**NFS File System:**

1. Navigate to **Storage > File Storage > File Systems > Create**.
2. Enter a name, select a NAS server, and set the size.
3. Create an NFS export under the file system with appropriate host access controls.
4. Mount from the host:

```bash
mount -t nfs <NAS_VIP>:/export/fs01 /mnt/unity_nfs
```

---

## Validate

**Check array health:**

1. Unisphere dashboard should show all components green. Navigate to **System > Hardware** and verify all SP, disk, and PSU LEDs match physical status.
2. Run the built-in health check:

```text
uemcli <switches> /sys/time show
uemcli <switches> /sys/general healthcheck      # Dell's full system health check
uemcli <switches> /sys/general show -detail     # Health state should be OK (5)
```

Replace `<switches>` with your approved connection options, **including `-d <array>`**, and never put a password on
the command line; see [CLI Reference](../operations/cli-reference.md#connect-safely). If a check fails or shows
nothing, stop and check in Unisphere.

**Verify LUN path count from host:**

```bash
multipath -ll
# Each LUN should show 4 active paths (2 per SP) for dual-fabric iSCSI or FC
```

**Confirm pool statistics:**

1. Navigate to **Performance > Storage Pools** and verify I/O latency is normal (sub-1ms for SSD pools under light load).
2. Confirm no alerts are active in **System > Alerts**.

---

## Verify

- **Cluster health:** all nodes show online in the management UI
- **Volume access:** mount a test LUN/NFS export from a host and confirm read/write
- **Replication:** confirm replication partner shows last-sync within RPO window

---

## See also

- [Unity — Procedures](../operations/procedures/)
- [Unity — Common Issues](../troubleshooting/common-issues/)
- [Unity — How It Works](../architecture/how-it-works/)
