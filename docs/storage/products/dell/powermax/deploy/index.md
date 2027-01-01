---
description: "Dell PowerMax deployment: what Dell installs, then Solutions Enabler discovery and provisioning with storage groups, initiator groups, port groups and masking views, from Dell's SE 10.5 guide."
tags:
  - dell
  - deployment
search:
  boost: 1.5
---
# Dell PowerMax — Initial Deployment

<div class="kb-summary">
Deploying Dell PowerMax storage to hosts with SYMCLI: Dell installs and configures the array; you install Solutions Enabler, discover the array, and build storage groups, initiator and port groups, and masking views with commands from Dell's Solutions Enabler 10.5 guide.

*Applies to: Dell PowerMax with Solutions Enabler 10.x*
</div>

## Before you begin

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: SRDF — Dell PowerMax Unisphere Configuration Guide](https://www.youtube.com/watch?v=G379BOJe2sI){ .md-button }
<!-- /video-link -->

<!-- b1-pm2 -->
Commands come from Dell's **Solutions Enabler 10.5 Array Controls and Management CLI User Guide**. Nothing was run on
a real array. Creating groups and views **changes** the array: do it in an approved change, following
[Procedures](../operations/procedures.md#before-any-powermax-change).

- Dell installs, powers on and does the initial configuration of the array; earlier versions of this page described
  console commands for that, which weren't in any Dell document we could check, so they've been removed
- A management host with Solutions Enabler installed and access to the array
- Host HBAs zoned to the PowerMax front-end ports you'll use

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Discover the array\nsymcfg discover"
n_b: "Storage group\nsymsg create"
n_c: "Initiator group\nhost WWNs"
n_d: "Port group\nfront-end ports"
n_e: "Masking view\nSG + IG + PG"
n_f: "Host rescans\nand sees devices"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
n_e -> n_f
```

## Step 1: Discover the Array

```text
symcfg discover
symcfg list
symcfg -sid <SymmID> list -srp -detail
symcfg -sid <SymmID> list -sl -detail -all
```

`symcfg discover` builds the host's SYMAPI database; the guide says to run it before using SYMCLI commands.

## Step 2: Create a Storage Group

The guide's syntax for an empty storage group, with a service level and storage resource pool:

```text
symsg -sid <SymmID> create <SgName> -sl <SLName> -srp <SRPName>
```

Add devices to it as described in the guide (for example `symsg -sid <SymmID> -sg <SgName> add dev <dev>`).

## Step 3: Create the Initiator and Port Groups

```text
symaccess -sid <SymmID> create -name <IgName> -type initiator -wwn <wwn>
symaccess -sid <SymmID> -name <IgName> add -type initiator -wwn <second-wwn>
symaccess -sid <SymmID> -name <PgName> -type port create -dirport <Dir>:<Port>,<Dir>:<Port>
```

On PowerMaxOS 10 the port-group syntax also takes `-protocol <NVME_FC | SCSI_FC>`. Use ports on more than one
director.

## Step 4: Create the Masking View

```text
symaccess -sid <SymmID> create view -name <MvName> -sg <SgName> -pg <PgName> -ig <IgName>
```

## Step 5: Check the Result

```text
symaccess -sid <SymmID> show view <MvName> -detail
symaccess list logins -sid <SymmID>
symsg show <SgName> -sid <SymmID>
```

Then rescan on the host, and check every path with the host's multipathing tool.

## Replication

To set up SRDF or SnapVX, see the [SRDF/S](../../srdf-s/index.md), [SRDF/A](../../srdf-a/index.md) and
[Backup and Restore](../operations/backup-restore.md) pages.

## Verify

- The masking view shows the expected storage group, initiators and ports
- `symaccess list logins` shows the host's initiators logged in
- The host sees the devices on all expected paths

---

## See also

- [Powermax — Procedures](../operations/procedures/)
- [Powermax — Common Issues](../troubleshooting/common-issues/)
- [Powermax — How It Works](../architecture/how-it-works/)
