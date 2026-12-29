---
tags:
  - operations
  - san
description: "The sannavcc menu for a Brocade SANnav 3.0.x server: status, start, stop, restore, certificates and tests, plus the main REST API calls."
---
# Brocade SANnav — CLI Reference

<div class="kb-summary">
The `sannavcc` menu for a SANnav 3.0.x server, plus server checks and the main REST API calls.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: down
q: "What do you need to do?" {shape: diamond}
m: "Log in as sannavmgr"
r: "Log in as root"
a: "Use the REST API"
m1: "Start, stop, restore, test"
r1: "Check ports and prerequisites"
a1: "Read fabrics, switches and ports"
q -> m: "Run SANnav"
q -> r: "Prepare the server"
q -> a: "Automate"
m -> m1
r -> r1
a -> a1
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** the `sannavmgr` account on the server. Log in to it **directly**, because switching to it with `su` isn't supported
- **Storage traffic:** SANnav manages the switches. If it's down, storage traffic normally keeps going
- **Changes:** get approval, and agree on a time, before you change anything

!!! warning "Old commands and menus were removed"
    Older versions of this page had folders, commands and menu names that we couldn't find in Broadcom's guides. **Don't use saved copies.**

## Open the SANnav Menu

Almost everything on the server is done from one menu:

```bash
cd <install_home>/bin
./sannavcc
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`<install_home>` is the folder where SANnav was installed. Its name looks like `Portal_<version>_bld<number>`. In 3.0.0, the command also needs an option, so follow the guide for your version.

| Choice | What it does | Risk |
|---|---|---|
| **1** | Install SANnav | Changes the server |
| **2** | Uninstall SANnav | **Removes SANnav** |
| **3** | Start SANnav | Low |
| **4** | Stop SANnav | You lose its alerts and charts |
| **5** | Restart SANnav | The same, until it's back |
| **6** | System settings. **Restore** is choice 8 inside it | Can replace all your data |
| **7** | Security settings: certificates, ciphers and allowed addresses | Can lock people out |
| **8** | Monitor and troubleshoot | Mostly reads |
| **9** | Disaster recovery | Read the guide first |

Press **?** after a choice to see help for it. Press **Esc**, then Enter, to go back.

## Check the Status

Open choice **8**. These choices only read information:

| Choice | What it shows |
|---|---|
| **1** | Whether the server still meets the requirements |
| **2** | Which services are running |
| **3** | The current settings |
| **4** | Disk use |
| **5** | The license |

If a service is down, SANnav tries to start it again **within 20 minutes**. Choices **7** and **8** test alerts and charts. See [Diagnostics](../troubleshooting/diagnostics.md).

## Let Other People Check It

Root can add a Linux user to the `sannavmgr` group. That person then gets a smaller menu that can only start, stop, restart and show the status:

```bash
cd <user_home>/sannavmgr_group_bin
./sannavcc
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## Check the Server

```bash
df -h
free -h
uptime
timedatectl
nc -zv <switch-ip> 443
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

**Don't delete SANnav's files to free up space.** Its database is there too.

After an installation or upgrade problem, look for the `install*.log` files in the `logs` folder, inside the installation folder.

## Use the REST API

Use `sannav_api.py` from the [Scripts](scripts.md) page. It logs in, checks certificates and logs out. The addresses start with `/external-api/v1/`. See Broadcom's [API list](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-rest-api/3-0-1x/Resources-REST-API.html).

| Information | SANnav 3.0.1 API call |
|---|---|
| Fabrics | `GET /external-api/v1/discovery/fabrics/` |
| Switches | `GET /external-api/v1/inventory/switches/` |
| Ports | `GET /external-api/v1/inventory/switchports/` |
| Create a zoning snapshot (SANnav 2.4.0+, Fabric OS 9.0.0+) | `POST /external-api/v1/zoning/snapshots` |
| List a fabric's snapshots (SANnav 3.0.1+) | `GET /external-api/v1/zoning/snapshots?fabricName=<name>` |

- Lists can come in pages. Keep going while `numOfEntitiesNotReturned` is above 0
- The API returns JSON. To make a CSV, or to find ports that aren't online, start from `sannav-offline-ports.py` on the [Scripts](scripts.md) page
- SANnav allows **25 open sessions**, shared by people and scripts. Always log out at the end of a script
- People who log in with SAML can't use the API. Use a local account

Snapshots stay in SANnav. To see the zoning on a switch, use `cfgshow` and `cfgactvshow`.

## Verify

- Choice **8**, then **2**, shows every service running
- You can log in to the web page
- Charts have new data

## See also

- [Brocade SANnav — Health Checks](health-checks.md)
- [Brocade SANnav — Scripts](scripts.md)
- [Fabric OS — CLI Reference](../../fabric-os/operations/cli-reference.md)
