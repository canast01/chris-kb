---
tags:
  - architecture
  - commvault
  - networking
description: "Network ports for Commvault 11.44: CommServe, MediaAgents, clients, Command Center, VMware, and firewalls. With a test for each."
---
# Commvault — Ports

<div class="kb-summary">
Which ports to open, from where to where, and how to test them.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: down
b: "Browser"
cs: "CommServe and\nCommand Center"
c: "Server"
a: "Access node"
m: "MediaAgent"
v: "vCenter\nand ESXi"
b -> cs: "443"
cs -> c: "8400, 8403"
cs -> m: "8400, 8403"
c -> m: "8400, 8403"
a -> m: "8400, 8403"
a -> v: "443, 902"
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** the right to ask for firewall rules. A shell on one server of each kind, for the tests
- **Changes:** the tests change nothing
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

## Main Ports

| Port (TCP) | Where it listens | What it's for |
|---|---|---|
| 8400 | Every Commvault computer | The base service (CVD) |
| 8403 | Every Commvault computer | The tunnel for firewalls. Open it in **both directions** |
| 443 | Command Center | Web interface and REST API |
| 80 | Command Center | Sends the browser to 443 |
| 8401 | CommServe | The old CommCell Console |

New clients send all traffic through the tunnel on 8403, [encrypted by default](https://documentation.commvault.com/11.44/software/enabling_and_encrypting_automatic_tunneling.html). Clients that were once on 11.21 or older can also use 8400 and random high ports for the data. **Through a firewall, use only the tunnel.** For one-way firewalls, set up a [network topology](https://documentation.commvault.com/11.44/software/network_topologies.html).

## Behind the Scenes

You need these only if the parts are on **different** servers:

| Port | From | To | What it's for |
|---|---|---|---|
| 1433 TCP, 1434 UDP | Web Server, workflow engine | CommServe | SQL database |
| 27017 TCP | Web Server | CommServe, Web Server | MongoDB |
| 8052 to 8057 TCP | Web Server | CommServe | Message queue |

Never open these to users.

## VMware

| Port (TCP) | From | To |
|---|---|---|
| 443 | Access node | vCenter and ESXi |
| 902 | Access node | ESXi |
| 8400 and the data ports | Access node | Other access nodes |
| 111, 2049, 2050 | ESXi | MediaAgent, for live mount and live recovery |

## Storage and Installation

| Port (TCP) | From | To | What it's for |
|---|---|---|---|
| 443 | MediaAgent | Cloud storage | Backups in the cloud |
| 445 | MediaAgent | SMB share | Disk storage on a share |
| 2049 | MediaAgent | NFS server | Disk storage on NFS |
| 135, 445 | CommServe | New Windows server | Installation from the CommServe |
| 22 | CommServe | New Linux server | The same. It's [off by default](https://documentation.commvault.com/11.44/software/enable_push_install_feature_for_linux_and_unix_servers.html) |

Close the last two again after the installation.

LiveSync for the CommServe uses more ports: see [Commvault's list](https://documentation.commvault.com/11.44/software/port_requirements_for_commvault.html) and [the ports of each service](https://documentation.commvault.com/11.44/commcell-console/tcp_ports_used_for_services.html).

## Test

From a server that is protected:

```bash
nc -zv <commserve> 8400
nc -zv <commserve> 8403
nc -zv <mediaagent> 8400
nc -zv <mediaagent> 8403
```

From the access node:

```bash
nc -zv <vcenter> 443
nc -zv <esxi_host> 902
```

From your own computer. It shows the web interface's answer, without a login:

```bash
curl -sS -o /dev/null -w '%{http_code}\n' https://commandcenter.example.com/commandcenter/
```

An answer such as `200` or `302` is good. For a certificate error, don't use `-k`. Give the file of your own CA with `--cacert`.

On Windows:

```powershell
Test-NetConnection <commserve> -Port 8403
```

**The port is open, but Commvault still can't connect?** Use **Check readiness** in Command Center. It tests the services too. See [Common Issues](../troubleshooting/common-issues/index.md#a-server-cant-be-reached).

## See also

- [How It Works](how-it-works/index.md)
- [Deploy](../deploy/index.md)
- [Diagnostics](../troubleshooting/diagnostics/index.md)
