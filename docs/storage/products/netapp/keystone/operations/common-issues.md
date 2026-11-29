---
tags:
  - netapp
  - operations
description: "Safe first checks for Collector, usage, replication and billing problems."
---
# NetApp Keystone — Common Issues

<div class="kb-summary">
Safe first checks for Collector, usage, replication and billing problems.

*Applies to: Keystone STaaS*
</div>
![NetApp Keystone — Common Issues](../../../../../assets/storage-netapp-keystone-operations-common-issues.svg)

## Before you begin

- **Agreement:** your Keystone agreement and who runs the service decide what applies to you
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check with your KSM (Keystone Success Manager) or partner
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real Keystone system**

---

## Keystone Collector Not Reporting

Run these checks before you restart or change anything:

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

1. Look for errors, or for uploads without `201 Created`, in the `ks-collector` log.
2. Check DNS, time, the proxy, certificates and the [required ports](../../architecture/ports/).
3. Check whether any of NetApp's [known limitations](https://docs.netapp.com/us-en/keystone-staas/release-notes/known-limitations.html)
   apply, such as StorageGRID SSO, the 10.88.0.0/16 range or TLS inspection.
4. Check whether the service account's password has expired or changed.
5. If you can't find the cause, create a support bundle and open a case. Tell NetApp
   **when uploads stopped**, so they can check for missing usage.

**Don't turn off certificate checks.** Source: [health and logs](https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html)

## Subscription Consumption Shows Unexpected Spike

```bash
# On the ONTAP cluster
volume show -fields size,used,percent-used,size-used-by-snapshots
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/volume-show.html
```

Check for new volumes, clones, replicas, large data loads or extra snapshots. Find the
owner, and **don't delete anything just to reduce the bill**. See
[Usage Reporting](../../usage-reporting/).

## SnapMirror Lag Alert

!!! danger "Don't run a resync to fix lag"
    The old steps used `snapmirror resync`, which **can delete newer data on the
    destination**. Lag alone doesn't mean you need a resync.

Follow the read-only checks in
[SnapMirror — Diagnostics](../../../snapmirror/troubleshooting/diagnostics/).

## The Collector can't reach ONTAP or Unified Manager

1. Find out [how your site collects usage](../architecture/how-it-works.md#how-usage-is-collected).
2. Check DNS, the firewall, certificates and the service account from the Collector.
3. If you use Unified Manager, check its version and API Gateway, and that it can reach
   the cluster.
4. In ONTAP, ask an administrator to check the management network.

Don't put passwords in commands or use `-k`. Source:
[ONTAP requirements](https://docs.netapp.com/us-en/keystone-staas/installation/addl-req.html)

## Committed capacity is wrong

Compare the dashboard with your signed order and recent changes. If they don't match, send
both to your KSM or open a case. NetApp says changing committed capacity in NetApp Console
is currently unavailable. Source: [known issues](https://docs.netapp.com/us-en/keystone-staas/release-notes/known-issues.html)

## Quick reference

| Problem | First check |
|---|---|
| Old or missing usage | Collector health and upload logs |
| Unexpected increase | New volumes, clones, replicas and snapshots |
| SnapMirror lag | SnapMirror diagnostics. **Don't run a resync** |
| A storage system can't be reached | How usage is collected, then the network and account |
| Wrong committed capacity | Your signed order, then your KSM |

## Verify

- The Collector returns `200`, and its log shows successful uploads
- The dashboard shows usage dated after the change
- Subscriptions, service levels and committed capacity match your agreement

---

## See also

- [NetApp Keystone — Operations: Backup & Restore](backup-restore.md)
- [NetApp Keystone — Operations: CLI Reference](cli-reference.md)
- [Keystone — Health Checks](health-checks.md)
- [NetApp Keystone — Operations](index.md)
- [Keystone — Architecture](../../architecture/)
- [NetApp Keystone Security](../../security/)
- [NetApp Keystone Troubleshooting](../../troubleshooting/)
