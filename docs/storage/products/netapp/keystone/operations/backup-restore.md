---
tags:
  - netapp
  - operations
description: "How to protect data on Keystone storage, and what to record before you rebuild a Collector."
---
# NetApp Keystone — Operations: Backup & Restore

<div class="kb-summary">
How to protect data on Keystone storage, and what to record before you rebuild a Collector.

*Applies to: NetApp ONTAP 9.x*
</div>
![NetApp Keystone — Operations: Backup & Restore](../../../../../assets/storage-netapp-keystone-operations-backup-restore.svg)

## Before you begin

- **Agreement:** your Keystone agreement and who runs the service decide what applies to you
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check with your KSM (Keystone Success Manager) or partner
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real Keystone system**

---

## Protect your data

**Collector settings aren't a backup of your data.** Protect the data itself, and make
sure your plan covers deletion, ransomware and the loss of a site. Check your agreement to
see who does this.

- [ONTAP — Backup & Restore](../../../ontap/operations/backup-restore/)
- [SnapMirror — Backup & Restore](../../../snapmirror/operations/backup-restore/)
- [SnapCenter — Backup & Restore](../../../snapcenter/operations/backup-restore/)

Test restores regularly, and ask the data owner to check the results. A snapshot on the
same system isn't enough on its own.

## Rebuild a Collector

The old `keystone-config export` and `import` commands **aren't in the NetApp guides used
here**, so they were removed. These guides don't describe how to back up or restore the
Collector's settings. **Ask NetApp for the right steps before you rebuild or replace
one.** Don't run two copies unless NetApp tells you to.

Record these settings, but **keep passwords and private keys in your vault**:

- The host name, IP address, gateway, DNS, NTP and proxy
- The storage systems, Unified Manager servers and account **names**
- The usage type, which data is collected and whether **Remove Private Data** is on
- The custom root CA and the health check allow list
- For private mode, the encryption key steps NetApp gave you

A VM snapshot doesn't replace these records. It may also contain private details.

After you rebuild it, check the Collector and look for missing usage with NetApp:

```bash
# On the Collector
curl -sS -w '\nHTTP %{http_code}\n' http://127.0.0.1:7777/uber/health
sudo journalctl -u ks-collector --since "1 hour ago"
sudo journalctl -u ks-health --since "1 hour ago"
sudo journalctl -u ks-autoupdate --since "1 day ago"
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html
```

| Result | Meaning |
|---|---|
| `200` | Every monitored part is healthy |
| `503` | At least one part isn't healthy. Check `component_details` |
| `403` | The computer isn't on the allow list. **This says nothing about the Collector's health** |
| No reply | The check failed. Don't treat this as healthy |

Source: [health and logs](https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html)

## Verify

- The Collector returns `200`, and its log shows successful uploads
- The dashboard shows usage dated after the change
- Subscriptions, service levels and committed capacity match your agreement

---

## See also

- [Keystone — Procedures](../procedures/)
- [Keystone — Health Checks](../health-checks/)
