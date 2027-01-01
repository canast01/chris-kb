---
tags:
  - dell
  - deployment
search:
  boost: 1.5
description: "Deploying Dell VPLEX: EZ-Setup (configuration system-setup), claiming back-end storage, creating devices and virtual volumes, storage views, and validation, using commands from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — Initial Deployment

<div class="kb-summary">
How a Dell VPLEX Local or Metro goes from installed hardware to hosts using virtual volumes: initial setup with the EZ-Setup wizard (configuration system-setup), then claiming back-end storage, building devices and virtual volumes, and exporting them through storage views, using commands from Dell's GeoSynchrony 6.2 SP2 CLI guide.

*Applies to: VPLEX 6.x*
</div>

## Before you begin

Commands come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). They
weren't run on a real system. Hardware installation, cabling and the first setup are normally done by Dell or a
Dell partner, following Dell's installation documents for your hardware (VS2 or VS6). Check those documents and
Dell's support matrix (supported arrays, switches, hosts and WAN limits) for your version.

- **Access:** the service account on the management server (VS2) or MMCS-A (VS6); see
  [CLI Reference](../operations/cli-reference.md#log-in)
- **Plan first:** cluster IDs and IP addresses, NTP servers, Fibre Channel zoning (back-end and front-end ports in
  separate zones), the back-end LUNs for VPLEX, and for a Metro the WAN links and Cluster Witness

## Initial Setup (EZ-Setup)

`configuration system-setup` starts the **EZ-Setup** wizard. According to Dell's guide it:

- connects to the local directors and sets the cluster ID, the cluster IP seed and the director count
- commissions the directors and forces a service password change
- configures NTP and the Fibre Channel switch, and enables the COM and back-end ports
- creates the web server and VPN certificates and configures the VPN
- configures call-home and System Reporting (SYR)

It can only run when **no meta-volume is configured and no storage is exposed to hosts**. Typing `exit` leaves the
wizard; running the command again restarts it from the first step, with the earlier values as defaults. After the
service password changes, give the new password to Dell service and the VPLEX administrator.

The guide's other setup commands include `configuration show-meta-volume-candidates`,
`configuration continue-system-setup`, `configuration complete-system-setup`, `configuration join-clusters`
(Metro), and `configuration enable-front-end-ports`. Follow Dell's installation procedure for the order.

## Claim Back-End Storage

After zoning the array's ports to the VPLEX back-end ports and presenting LUNs:

```text
VPlexcli:/> ll /clusters/cluster-1/storage-elements/storage-arrays
VPlexcli:/> array re-discover -a <storage-array> -c cluster-1
VPlexcli:/> array claim -s <storage-array>
VPlexcli:/> connectivity validate-be -d
```

`array claim` claims and names the array's unclaimed storage volumes. Some arrays support auto-naming; others need a
mapping file (`-m`). You can also claim single volumes with `storage-volume claim -d <storage-volume> -n <name>`, or
use `storage-volume claimingwizard`.

## Create Extents, Devices and Virtual Volumes

How the objects build on each other (from Dell's CLI guide):

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Back-end LUN"
n_a2: "Claimed storage volume"
n_b: "Extent"
n_c: "Local device"
n_d: "Distributed device"
n_e: "Virtual volume"
n_f: "Host sees the volume"
n_a -> n_a2: "storage-volume claim"
n_a2 -> n_b: "extent create"
n_b -> n_c: "local-device create"
n_c -> n_d: "ds dd create (Metro)"
n_c -> n_e: "virtual-volume create"
n_d -> n_e: "virtual-volume create"
n_e -> n_f: "export storage-view addvirtualvolume"
```

```text
VPlexcli:/> extent create -d <storage-volume>
VPlexcli:/> local-device create -n <device> -g raid-0 -e <extent>
VPlexcli:/> virtual-volume create -r <device>
```

`raid-1` mirrors two extents, and `raid-c` concatenates them. For a Metro volume, create a local device at each
cluster, then `ds dd create -n <name> -d <device-c1>,<device-c2>` before creating the virtual volume.

## Expose to Hosts

```text
VPlexcli:/> export initiator-port discovery
VPlexcli:/> export initiator-port register -c cluster-1 -i <initiator-name> -p <port-wwn>
VPlexcli:/> export storage-view create -c cluster-1 -n <view> -p <fe-port>,<fe-port>
VPlexcli:/> export storage-view addinitiatorport -v <view> -i <initiator-name>
VPlexcli:/> export storage-view addvirtualvolume -v <view> -o <virtual-volume>
VPlexcli:/> export storage-view checkconfig
```

Use at least two front-end ports per view; `checkconfig` warns about views with only one port. Then rescan storage
on the host and check multipathing.

## Validate

```text
VPlexcli:/> health-check
VPlexcli:/> cluster status
VPlexcli:/> validate-system-configuration
VPlexcli:/> connectivity validate-wan-com
```

Skip `connectivity validate-wan-com` on a VPLEX Local.

## Verify

- `health-check` shows no errors and `cluster status` shows **ok** at every cluster
- `validate-system-configuration` reports no errors
- Every host sees its volumes on all expected paths
- Call-home works (`notifications call-home test`), and Dell has the new service password

---

## See also

- [Vplex — Procedures](../operations/procedures/)
- [Vplex — Common Issues](../troubleshooting/common-issues/)
- [Vplex — How It Works](../architecture/how-it-works/)
