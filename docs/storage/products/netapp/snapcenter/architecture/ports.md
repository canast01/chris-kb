---
tags:
  - snapcenter
  - netapp
  - networking
  - firewall
  - ports
  - backup
description: "Default ports for SnapCenter Server, plug-ins, databases and ONTAP."
---
# NetApp SnapCenter — Ports and Network Requirements

<div class="kb-summary">
Default ports for SnapCenter Server, plug-ins, databases and ONTAP.

*Applies to: NetApp SnapCenter 6.2*
</div>
![NetApp SnapCenter — Ports and Network Requirements](../../../../../assets/storage-netapp-snapcenter-architecture-ports.svg)

## Before you begin

These are the **default** ports from NetApp's 6.2 docs. Use your own if you changed them.
Allow connections only between the computers that need them.

## Ports to allow

| Port | From | To | Use |
|---|---|---|---|
| TCP 8146 | Browsers, PowerShell, REST clients and **plug-in hosts** | SnapCenter Server | Web page, API and replies from plug-ins |
| TCP 8145 | SnapCenter Server | Plug-in hosts | SMCore or SPL service |
| TCP 135, 445 and 49152–65535 | SnapCenter Server | Windows plug-in hosts | Remote plug-in installs |
| TCP 22 | SnapCenter Server | Linux and AIX plug-in hosts | Remote plug-in installs and commands |
| TCP 443 (HTTPS), or 80 (HTTP) | SnapCenter Server and **Windows plug-in hosts** | ONTAP management LIF | Storage management. Use 443 if you can |
| TCP 389 or 636 | SnapCenter Server | Domain controllers | LDAP or LDAPS |
| TCP 9091 | SnapCenter Server | Linux plug-in hosts that also run SMCore | SPL service |
| TCP 3306 | SnapCenter Server | MySQL server | Only if MySQL is on another server |

SAP HANA and PostgreSQL use other ports, and some can be different for each database. Your
storage protocol, such as NFS or iSCSI, also needs its own ports. VMware has separate
requirements. See [NetApp's requirements](https://docs.netapp.com/us-en/snapcenter/install/requirements-to-install-snapcenter-server.html) for the full list.

## Local ports

| Port | Use |
|---|---|
| 8154 | Scheduler (on a standalone server) |
| 5672 | RabbitMQ |
| 9090 | Plug-in service |
| 8147 | Internal web service on Linux servers |
| 27216 | Oracle plug-in |
| 909 | Exchange plug-in |

These are used only on the same computer, so they **don't need a firewall rule**. The
scheduler may need different rules with high availability.

!!! warning "Check your old firewall rules"
    Our old pages opened **9090**, and used WinRM (**5985 and 5986**) for Windows installs.
    NetApp's port list doesn't include WinRM. **8043** isn't on the list either. Before you
    close any of these ports, check whether another product uses them.

## Verify

Run this on a Windows plug-in host:

```powershell
Test-NetConnection -ComputerName <snapcenter-server> -Port 8146
```

Then follow the [network checks](../../troubleshooting/diagnostics/#step-3-check-the-network).
An open port doesn't prove that sign-in or certificates work.

---

## See also

- [NetApp SnapCenter — Architecture](../how-it-works/)
- [NetApp ONTAP — Ports](../../ontap/architecture/ports.md)
- [NetApp SnapMirror — Ports](../../snapmirror/architecture/ports.md)
