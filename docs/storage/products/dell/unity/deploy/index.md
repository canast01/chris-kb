---
tags:
  - dell
  - deployment
search:
  boost: 1.5
description: "Set up a new Dell Unity XT: cable it, set the management address, run the setup wizard, then create a pool, host access and a test LUN."
---
# Dell Unity XT — Initial Deployment

<div class="kb-summary">
Set up a new Unity XT: cable it, give it an address, run the wizard, then create a pool and test one LUN.

*Applies to: Unity XT, OE 5.x*
</div>

!!! note "What was checked"
    The `uemcli` commands come from Dell's *Unity Unisphere CLI User Guide* (version 5.5.5). Other facts come from Dell's guides and articles, some read as copies or excerpts. Nothing here was run on a real array.

```d2
direction: down
plan: "Plan addresses, power and switches"
cab: "Rack, cable and power on"
ip: "Set the management address"
wiz: "Run the setup wizard"
net: "Set up data ports"
pool: "Create a pool"
host: "Add one test host and LUN"
chk: "Check health and test a path failure"
plan -> cab -> ip -> wiz -> net -> pool -> host -> chk
```

## Before you begin

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: Dell Unity: Storage Provisioning and Initial Setup](https://www.youtube.com/watch?v=UeUVvuu1vfE){ .md-button }
<!-- /video-link -->

- **Guide:** have Dell's installation guide for your exact model
- **Access:** a laptop on the management network, and the license file from Dell
- **People:** Dell or a partner may do the first install. Check your contract
- **Records:** write down every address, port and serial number

## Plan

| Item | Notes |
|---|---|
| **Management address** | **One address for the whole system**, not one for each storage processor (SP) |
| **DNS, time, email** | Have at least two DNS and time servers |
| **iSCSI addresses** | At least one on each SP |
| **NAS server addresses** | One or more for each NAS server |
| **Fibre Channel** | Two separate fabrics |
| **Remote support** | Decide how it connects to Dell. See [CloudIQ — Deploy](../../cloudiq/deploy/index.md) |

## Rack, Cable and Power On

1. Follow the installation guide for lifting, rails and cable order. **The system is heavy**
2. Connect the management port of **both** SPs to the management network
3. Connect the data ports of both SPs, spread over two switches
4. Connect each power supply to a separate power circuit
5. Power it on, and wait. The LEDs in Dell's guide show when each SP is ready

## Set the Management Address

There's **no fixed address to browse to**. The system gets its address in one of two ways:

- **DHCP:** it takes an address from your network. Find it on your DHCP server
- **Connection Utility:** a Windows tool from Dell. It finds the new system on the same network, and lets you set a fixed address

In Dell's guide for the XT 380, the SP fault LED turns solid blue when the address is set.

## Run the Setup Wizard

1. Go to `https://<management-address>`
2. Sign in with the first-use account in Dell's installation guide
3. The **Initial Configuration Wizard** starts. Accept the license agreement
4. **Change the admin and service passwords.** The wizard makes you do it. Store them in your password vault
5. Add the license file, DNS servers and time servers
6. Add email alerts and remote support now, or straight after
7. You can skip pools, iSCSI and NAS here and do them below

## Set Up Data Ports

- **iSCSI:** in Unisphere, go to **Storage > Block > iSCSI Interfaces**. Add at least one on each SP
- **Fibre Channel:** check that each port has a link, and give the port names (WWNs) to the SAN team for zoning
- **NAS:** go to **Storage > File > NAS Servers**. See [Procedures](../operations/procedures.md#create-a-nas-server)

## Create a Pool

1. Go to **Storage > Pools**, and start the wizard
2. Choose the drives, and the protection Dell recommends for that drive type
3. Set the alert threshold, so you hear about it **before** the pool is full
4. Read the summary, and create it

In each command, `<switches>` means your approved connection options, **including `-d <array>`**. See [CLI Reference](../operations/cli-reference.md#connect-safely).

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

## Test One Host and One LUN

1. Zone the host, or sign it in to iSCSI
2. In Unisphere, go to **Access > Hosts** and add the host with its initiators
3. Create a **small test LUN**, and give only that host access. See [Procedures](../operations/procedures.md#create-a-lun)
4. Rescan on the host, and check the paths:

```bash
sudo multipath -ll
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

You should see paths to **both** SPs. How many depends on your ports and zoning, so compare with your design.

5. Write some test data
6. In a planned test, take away one path. **The host must keep working**
7. Put the path back, and check that it returns

## Check the System

```text
uemcli <switches> /sys/general healthcheck      # Dell's full system health check
uemcli <switches> /sys/general show -detail     # Health state should be OK (5)
uemcli <switches> /env/sp show                  # both SPs should be Normal and OK
```

A blank or failed result isn't a pass. Stop and check in Unisphere.

## Verify

- Both SPs, all drives and the power supplies are OK
- The host kept working when one path was removed
- A test alert reached your team and Dell
- The built-in passwords have been changed
- Addresses, serial numbers and the license are in your records

## See also

- [Procedures](../operations/procedures.md)
- [Ports](../architecture/ports.md)
- [Health Checks](../operations/health-checks.md)
- [Common Issues](../troubleshooting/common-issues.md)
