---
tags:
  - data-domain
  - dell
  - networking
  - firewall
  - ports
  - backup
  - deduplication
description: "Network ports for Dell PowerProtect Data Domain: which ones a vendor confirms and which ones you must check with Dell."
---
# Dell Data Domain — Ports and Network Requirements

<div class="kb-summary">
Network ports for Data Domain. The first table comes from a vendor document. Check the rest with Dell before you open them.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Dell Data Domain — Ports and Network Requirements](../../../../../assets/storage-dell-data-domain-architecture-ports.svg)

## Before you begin

- Get the full port list from Dell's security guide for your DD OS version. We don't have that guide yet
- Open only the ports you use, and only between the systems that need them

---

## DD Boost and NFS

These are the ports Veeam lists from its backup and gateway servers to Data Domain.

| Port | Used for |
|---|---|
| TCP 111 | Finds the port of the mount service, for NFS and DD Boost |
| TCP 2049 | Main NFS port |
| TCP 2052 | NFS mount service |

Source: [Veeam: ports](https://helpcenter.veeam.com/docs/vbr/userguide/used_ports.html).

!!! warning "The old DD Boost ports were wrong"
    This page used to list only TCP 2052 for DD Boost. Other pages said 2052 for HTTP and 2053 for HTTPS. If your firewall rules came from here, **check that TCP 111 and 2049 are open too**. Ask Dell before you close anything that's in use.

---

## Not confirmed yet

These were on the old page. They may be right, but we have no vendor document for them. **Check each one in Dell's guide.**

| Port | Said to be for |
|---|---|
| TCP 22 | Command line (SSH) |
| TCP 443 and 3009 | DD System Manager and the REST API |
| TCP 2051 | Replication between Data Domain systems |
| TCP 445 | SMB (CIFS) shares |
| TCP 10000 | NDMP |
| UDP 161 and 162 | SNMP |
| UDP 123, TCP 25, port 514 | Time, email and syslog |

The old page also listed iSCSI (TCP 3260) for the virtual tape library. Our other pages say the library uses Fibre Channel, so that row was removed.

---

## Verify

Run these from a backup server. They only test whether the port answers.

```bash
nc -zv <data-domain-address> 111
nc -zv <data-domain-address> 2049
nc -zv <data-domain-address> 2052
```

An open port doesn't prove that backups work. Run a test backup and a test restore too.

---

## See also

- [Dell Data Domain — Architecture](how-it-works.md)
- [Dell Data Domain — Operations](../operations/index.md)
