---
tags:
  - powerscale
  - isilon
  - dell
  - networking
  - firewall
  - ports
  - nas
description: "Dell PowerScale OneFS ports from Dell's 9.13 guide: web interface 8080, NFS 2049, SMB 445, S3, NDMP 10000 and SmartSync 7722; other ports to confirm in the Security Configuration Guide."
---
# Dell PowerScale (Isilon) — Ports and Network Requirements

<div class="kb-summary">
Network ports for Dell PowerScale (OneFS 9.13), limited to what Dell's OneFS CLI Administration Guide shows: the web interface on 8080, NFS, SMB, S3, NDMP and SmartSync. Confirm everything else, including SyncIQ, in Dell's PowerScale Security Configuration Guide.

*Applies to: OneFS 9.x / PowerScale F-series and H-series*
</div>

![Dell PowerScale (Isilon) — Ports and Network Requirements](../../../../../assets/storage-dell-powerscale-architecture-ports.svg)

## Before you begin

<!-- b1-ps -->
Ports below are the ones Dell's **PowerScale OneFS 9.13 CLI Administration Guide** shows. Earlier versions of this page
listed other ports we couldn't check, and got the web interface port wrong, so they've been removed. Get the full list
for your version from Dell's **PowerScale OneFS Security Configuration Guide** before you write firewall rules.

## Ports Shown in Dell's Guide

| Port | Service | Notes from the guide |
|---|---|---|
| TCP 8080 | OneFS web administration interface (HTTPS) | Default port |
| TCP 2049 | NFS | Listed under the cluster's client TCP ports |
| TCP 445 | SMB | Listed under the cluster's client TCP ports |
| TCP 20, 21, 80 | FTP and HTTP | Also listed under the client TCP ports |
| TCP 9020 | S3 over HTTP | Example output. Check yours with `isi s3 settings global view` |
| S3 HTTPS | S3 over HTTPS | From OneFS 9.13, 443 or 1024 to 65535. Check with `isi s3 settings global view` |
| TCP 10000 | NDMP | Shown by `isi ndmp settings global view` |
| TCP 7722 | SmartSync (inbound) | Must be open in firewalls |

## Check Your Cluster's Settings

```text
isi network external view
isi s3 settings global view
isi ndmp settings global view
isi http settings view
```

## Confirm in Dell's Documents

SSH, SyncIQ replication, SNMP, syslog, NTP, DNS, authentication providers and Dell support connectivity all need
firewall rules too. Take their ports from the Security Configuration Guide for your version.

## Verify

- Every firewall rule for the cluster traces back to Dell's documentation or your cluster's own settings
- Clients and the replication partner connect after the rules are in place

---

## See also

- [Dell PowerScale — Architecture](../how-it-works/)
- [Dell PowerScale — Operations](../../operations/)
- [NetApp ONTAP — Ports](../../../netapp/ontap/architecture/ports.md)
