---
tags:
  - netbackup
  - networking
  - ports
description: "Network ports for NetBackup 11.3: PBX 1556, web UI 443, deduplication 10082 and 10102, VMware 443 and 902, and how to test them."
---
# NetBackup — Ports and Network Requirements

<div class="kb-summary">
Which ports NetBackup needs, and how to test them.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: down
a: "Browser"
p: "Primary server"
m: "Media server\nand MSDP"
c: "Client"
v: "vCenter\nand ESXi"
a -> p: "443"
p -> m: "1556, both ways"
p -> c: "1556, both ways"
c -> m: "1556, 10082, 10102"
m -> v: "443, 902"
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a shell on one NetBackup host for the tests
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

## The Short Version

**Open TCP 1556 in both directions between all NetBackup hosts.** Add 443 for the web UI and API. Add 10082 and 10102 for deduplication.

## All Ports

| From | To | Port (TCP) | What for |
|---|---|---|---|
| Browser, scripts | Primary | 443 | Web UI and REST API |
| Browser | Primary | 13731 | Only for sign-in with a smart card |
| Primary | Media, clients | 1556 | Start and watch jobs |
| Media, clients | Primary | 1556 | Results, requests, restores |
| Media | Clients and other media servers | 1556 | Backup data and control |
| Clients | Media | 1556 | Backup data |
| Media, clients with their own deduplication | MSDP server | 10082, 10102 | Deduplication (`spoold`, `spad`) |
| MSDP server | MSDP server at the other site | 10082, 10102 | Copies |
| Primary and MSDP server | Other NetBackup domain | 1556, 10082, 10102 | Auto Image Replication |
| MSDP server | Cloud storage | 443 | Copies in the cloud |
| Backup host | vCenter | 443 | Machines and snapshots |
| Backup host | ESXi | 902 | HotAdd, NBD, NBDSSL, and restores straight to ESXi |

Port **13724** (`vnetd`) is needed only for the Resilient Network feature and for very old hosts.

Sources: [media server](https://docs.cohesity.com/docs/netbackup/11.3/80731497-174078359-0/v124789605-174078359), [client](https://docs.cohesity.com/docs/netbackup/11.3/80731497-174078359-0/v124789636-174078359), [deduplication](https://docs.cohesity.com/docs/netbackup/11.3/80731497-174078359-0/v124789758-174078359), [web UI](https://docs.cohesity.com/docs/netbackup/11.3/80731497-174078359-0/v145994452-174078359) and [VMware](https://docs.cohesity.com/docs/netbackup/11.3/80731497-174078359-0/v124789778-174078359) ports.

An isolated recovery environment opens 1556, 10082 and 10102 **only on the side of the source domain**.

## Universal Shares

If machines mount a universal share from the MSDP server, they also need NFS (2049, 111, 20048) or SMB (445) to it.

## Your Network's Own Services

These are normal services, not NetBackup ports. Check the numbers in your network:

| Service | Usual port |
|---|---|
| DNS | 53 |
| Time (NTP) | UDP 123 |
| Active Directory over TLS | 636 |
| Mail server | 25 or 587 |
| Dell Data Domain with DD Boost | See [Data Domain ports](../../../../storage/products/dell/data-domain/architecture/ports.md) |

## Fixed Source Ports

Since 11.3 you can also limit the **source** ports: **Hosts > Host properties > Port ranges > Client port window**. Restart NetBackup and PBX after it. Pick a wide range, or jobs run out of ports. See [the steps](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v174152007-173916263).

## Test the Connection

```bash
# From a client or media server
nc -zv primary.example.com 1556
# From a client to the media server
nc -zv <media_server> 1556
# The web service answers without a sign-in
curl -sS -o /dev/null -w '%{http_code}\n' https://primary.example.com/netbackup/ping
```

**You should see** `succeeded` or `Connected` for each port, and `200` for the last command.

Then test NetBackup itself, from the primary or a media server:

```bash
/usr/openv/netbackup/bin/admincmd/bptestbpcd -client <client> -verbose
/usr/openv/netbackup/bin/bpclntcmd -hn <client>
```

The first command connects to the client's service. The second shows how this host resolves the name.

!!! warning "If curl shows a certificate error"
    Don't skip the check with `-k`. Test that the name is right, then get the CA certificate from the backup team and use `--cacert <ca_file>`.

## See also

- [How It Works](how-it-works/index.md)
- [Common Issues](../troubleshooting/common-issues/index.md)
- [Veeam — Ports](../../veeam/architecture/ports.md)
