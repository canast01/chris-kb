---
tags:
  - dell
  - operations
description: "Dell VPLEX CLI (VPlexcli) reference: logging in, the context tree, read-only health commands, and the documented provisioning, consistency group and migration commands from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — CLI Reference (vplexcli)

<div class="kb-summary">
The VPLEX CLI (VPlexcli) is the main management interface for Dell VPLEX. Connect with SSH to the management server (VS2) or MMCS-A (VS6) as the service user, type vplexcli, and run commands at the VPlexcli:/> prompt. Objects live in a context tree such as /clusters/cluster-1/virtual-volumes; ls and ll list them.

*Applies to: VPLEX*
</div>

![Dell VPLEX — CLI Reference (vplexcli)](../../../../../assets/storage-dell-vplex-operations-cli-reference.svg)

## Before you begin

Every command on this page is in Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00,
April 2026). Nothing here was run on a real system. Check the guide for your own GeoSynchrony version before you
use a command, especially one that changes something.

!!! danger "Commands that change or destroy storage"
    `destroy`, `unclaim`, `detach`, `expel`, `forget`, `shutdown`, `vault go`, `ds dd declare-winner` and
    `consistency-group choose-winner` can cut hosts off or lose data. Only run them in an approved change, after
    checking which objects the command will touch. In a Metro, choosing the wrong winner can lose writes made at the
    other cluster.

## Log In

According to Dell's guide:

1. Using SSH (port 22, SSH version 2), connect to the **management server** (VS2 hardware) or **MMCS-A** (VS6
   hardware) of the cluster you want to manage.
2. Log in as **service**, with the service password.
3. At the `service@ManagementServer:~>` prompt, type `vplexcli`.

Starting VPlexcli no longer asks for a user name and password. Dell's guide says to check that no automated script
passes user names or passwords to it. The guide doesn't document running VPlexcli commands non-interactively from
the shell, so this page shows commands at the `VPlexcli:/>` prompt.

## The Context Tree

VPLEX objects are arranged in a tree of **contexts**. Use `cd` to move, `ls` to list, and `ll` (`ls -l`) for a
long listing with attributes. Common contexts in the guide:

| Context | What's in it |
|---|---|
| `/clusters/cluster-1` | One cluster: devices, exports, storage elements, consistency groups |
| `/clusters/cluster-1/storage-elements/storage-arrays` | Back-end arrays seen by the cluster |
| `/clusters/cluster-1/storage-elements/storage-volumes` | Back-end LUNs (storage volumes) |
| `/clusters/cluster-1/storage-elements/extents` | Extents carved from storage volumes |
| `/clusters/cluster-1/devices` | Local devices |
| `/clusters/cluster-1/virtual-volumes` | Virtual volumes that hosts see |
| `/clusters/cluster-1/exports/storage-views` | Storage views (hosts, ports and volumes) |
| `/clusters/cluster-1/consistency-groups` | Consistency groups |
| `/clusters/cluster-1/system-volumes` | Meta-volumes and logging volumes |
| `/distributed-storage/distributed-devices` | Distributed devices (Metro) |
| `/distributed-storage/rule-sets` | Detach rule sets |
| `/engines/engine-1-1/directors` | Directors in an engine |
| `/data-migrations/device-migrations` | Device migrations |
| `/cluster-witness` | Cluster Witness (Metro) |
| `/notifications/call-home` | Call-home settings |

```text
VPlexcli:/> ls /clusters
VPlexcli:/> cd /clusters/cluster-1/virtual-volumes
VPlexcli:/clusters/cluster-1/virtual-volumes> ll
```

## Health and Status (Read-Only)

These only show information:

| Command | What it shows |
|---|---|
| `health-check` | High-level health (the default, same as `-m`). `--full` runs every check |
| `cluster status` | Operational status and health state of each cluster |
| `cluster summary` | Cluster summary |
| `validate-system-configuration` | Checks cache mirroring, the logging volume, the meta-volume and back-end connectivity |
| `connectivity validate-be` | Back-end paths (`-d` for details) |
| `connectivity validate-wan-com` | WAN COM connectivity (Metro) |
| `ds summary` | Distributed devices |
| `consistency-group summary` | Consistency groups |
| `export storage-view summary` | Storage views |
| `storage-volume summary` | Storage volumes |
| `virtual-volume summary` | Virtual volumes |
| `rebuild status` | Active rebuilds and their progress |
| `version -a` | Software versions of the components |
| `vpn status` | VPN between the clusters (Metro) |

```text
VPlexcli:/> health-check
VPlexcli:/> cluster status
VPlexcli:/> validate-system-configuration
VPlexcli:/> rebuild status
```

`health-check` combines `version`, `cluster status`, `cluster summary`, `connectivity validate-be`,
`connectivity validate-wan-com`, `ds summary`, `export storage-view summary`, `virtual-volume summary`,
`storage-volume summary` and a listing of the system volumes. In `cluster status`, a health state other than **ok**
(degraded, minor failure, major failure, critical failure, unknown) needs a look, and `health-indications` says why.

## Provisioning a Local Volume

The documented sequence is: claim the storage volume, create an extent, create a local device, create a virtual
volume, then add it to a storage view. Each step changes the configuration.

| Step | Command (key options from the guide) |
|---|---|
| Claim back-end LUNs | `storage-volume claim -d <storage-volume> -n <name>` (or `storage-volume claimingwizard` with a hints file) |
| Create extents | `extent create -d <storage-volume>` |
| Create a local device | `local-device create -n <name> -g raid-0 -e <extent>` (`raid-1` mirrors two extents; `raid-c` concatenates) |
| Create a virtual volume | `virtual-volume create -r <device>` (the volume is named after the device) |
| Create a storage view | `export storage-view create -c cluster-1 -n <view> -p <port>,<port>` |
| Add host initiators | `export storage-view addinitiatorport -v <view> -i <initiator-port>` |
| Add the volume | `export storage-view addvirtualvolume -v <view> -o <virtual-volume>` |

Initiators must be registered first, with `export initiator-port register`.

## Distributed Devices (Metro)

| Task | Command |
|---|---|
| Create a distributed device from a device at each cluster | `ds dd create -n <name> -d <device-c1>,<device-c2>` |
| Set its logging volumes | `ds dd set-log -d <distributed-device> -l <logging-volume>` |
| List | `ds summary` and `ll /distributed-storage/distributed-devices` |
| Destroy | `ds dd destroy -d <distributed-device>` (an approved change only) |

## Consistency Groups

| Task | Command |
|---|---|
| Create | `consistency-group create -n <name> -c cluster-1` |
| Add volumes | `consistency-group add-virtual-volumes -v <vol>,<vol> -g <group>` |
| Remove volumes | `consistency-group remove-virtual-volumes -v <vol> -g <group>` |
| Set the detach rule | `consistency-group set-detach-rule winner -c <cluster> -d <seconds> -g <group>` |
| Show | `consistency-group summary` and `ll /clusters/cluster-1/consistency-groups` |
| Resume I/O at the losing cluster after a link failure | `consistency-group resume-at-loser -c <cluster> -s <group>` |

The guide has no consistency group commands to suspend, resume or list groups; use the summary and the context tree.

## Data Migration

| Task | Command |
|---|---|
| Start a device migration | `dm migration start -n <name> -f <source-device> -t <target-device>` |
| Check progress | `ll /data-migrations/device-migrations` |
| Commit | `dm migration commit -m <migration>` |
| Clean up and remove | `dm migration clean -m <migration>`, then `dm migration remove -m <migration>` |
| Many migrations | `batch-migrate create-plan`, `batch-migrate start`, `batch-migrate commit` |

The source and target must both be devices or both be extents. A larger target's extra space can't be used after
the migration.

## Expand a Virtual Volume

`virtual-volume expand -v <virtual-volume> -e <extent>` adds an extent to the volume. Check the guide for which
expansion method your volume supports.

## Users

| Task | Command |
|---|---|
| List users | `user list` |
| Add a user | `user add -u <username> -r <rolename>` (prompts for the admin password and the new password) |
| Change your password | `user passwd -u <username>` |
| Remove a user | `user remove -u <username>` |

`admin` and `service` can't be removed. In a Metro, accounts aren't copied to the other cluster's management
server. Directory services (LDAP or AD) are set up with `configuration configure-auth-service` and checked with
`authentication directory-service show`.

## Diagnostics for Dell Support

`collect-diagnostics` collects logs and diagnostic data. Run it only when Dell Support asks, and send the result
only through the case. It can take a long time and contains configuration details.

## Verify

- `health-check` shows no errors
- `cluster status` shows each cluster's health state as **ok**
- `validate-system-configuration` reports no errors
- `rebuild status` shows no unexpected rebuilds

---

## See also

- [Vplex — Procedures](../procedures/)
- [Vplex — Scripts](../scripts/)
- [Vplex — Health Checks](../health-checks/)
