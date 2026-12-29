---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "Check the Cisco DCNM server, find its logs and collect a support file, using only the commands in Cisco's 11.x guides."
---
# Cisco DCNM — Diagnostics

<div class="kb-summary">
Check a DCNM server, find its logs and collect a support file.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
q: "How is DCNM installed?" {shape: diamond}
app: "Appliance (OVA or ISO)"
os: "Windows or Linux"
a1: "appmgr status all"
o1: "Check the services in the OS"
log: "Collect the logs from the web page"
sw: "Check the switch itself"
q -> app
q -> os
app -> a1
os -> o1
a1 -> log
o1 -> log
log -> sw
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **Cisco won't fix DCNM problems or release security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md).

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.5 guides and its end-of-life notice. Nothing here was run on a real DCNM server.

## Before you begin

- **Access:** a login that can only read is enough for the checks
- **Gather first:** when it started, what's affected, and what changed just before
- **Changes:** get approval before you change anything

!!! warning "Old commands were removed"
    Older versions of this page had health scripts, log folders and database queries that we couldn't find in Cisco's guides. **Don't use saved copies.** Changing DCNM's database can destroy it, and Cisco can no longer help you recover it.

## Check the Server

On the appliance:

```bash
appmgr status all
appmgr show vmware-info
df -h
free -h
date
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

You can also see the status in the web page, under **Administration > DCNM Server**.

If you have two servers for high availability:

```bash
appmgr show ha-role
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

**Don't restart both servers at once.** Check which one is active first.

## Collect the Logs

In the web page:

1. Go to **Administration > DCNM Server > Logs**
2. Choose a log to read it, or double-click a server to download all its logs
3. Choose **Generate Techsupport** for the full file

If the web page doesn't work:

| Where DCNM runs | What to run |
|---|---|
| Appliance | `appmgr tech_support` |
| Linux | `/usr/local/cisco/dcm/fm/bin/techsupport.sh` |
| Windows | `dcm\fm\bin\techsupport.bat`, in the install folder |

The Linux and Windows paths are for a standard install. Yours may be different.

## Where the Logs Are

| Log | Folder on Linux |
|---|---|
| SAN logs and support files | `/usr/local/cisco/dcm/fm/logs` |
| Server logs | `/usr/local/cisco/dcm/wildfly/server/dcnm/logs` |

Start with the time that the problem began, and look for errors that name a switch, a login or the database.

## Check the Switch Itself

If DCNM and a switch disagree, **trust the switch**. Log in to it with SSH:

```bash
show version
show snmp user
show logging last 100
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```


## Verify resolution

- Every service is running
- New data arrives from every switch
- The disk has free space, and isn't filling up again

## See also

- [Cisco DCNM — Common Issues](common-issues.md)
- [Cisco DCNM — Escalation](escalation.md)
- [Cisco MDS — Diagnostics](../../mds/troubleshooting/diagnostics.md)
