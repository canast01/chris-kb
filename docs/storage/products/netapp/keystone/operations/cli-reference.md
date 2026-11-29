---
tags:
  - netapp
  - operations
description: "Keystone Collector commands from NetApp guides."
---
# NetApp Keystone — Operations: CLI Reference

<div class="kb-summary">
Keystone Collector commands from NetApp guides.

*Applies to: NetApp ONTAP 9.x*
</div>
![NetApp Keystone — Operations: CLI Reference](../../../../../assets/storage-netapp-keystone-operations-cli-reference.svg)

## Before you begin

- **Agreement:** your Keystone agreement and who runs the service decide what applies to you
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check with your KSM (Keystone Success Manager) or partner
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real Keystone system**

---

## Check the Collector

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

## Check the version

```bash
# RPM-based systems
rpm -q keystone-collector

# Debian
dpkg -l | grep keystone-collector
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/keystone-staas/installation/upgrade.html
```

NetApp uses a different package name, `keystone-collector-rhel9`, to install the Collector
on RHEL 9. On RHEL 9, run `rpm -q keystone-collector-rhel9` instead.

## Change settings

`keystone-collector-tui` opens a menu that **can change settings**. Get approval first:

```bash
keystone-collector-tui
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/keystone-staas/installation/configuration.html
```

| Task | Menu |
|---|---|
| Set up usage collection | **Configure > KS-Collector** |
| Edit the health check allow list | **Configure > Health Monitoring** |
| Create a support bundle | **Troubleshooting > Generate Support Bundle** |

The old `keystone-config` commands, and the `status`, `collect`, `list-arrays` and
`upgrade` options for `keystone-collector`, **aren't in the NetApp guides used here**. For
API and ONTAP commands, see the
[main CLI Reference](../../cli-reference/).

## Verify

- The Collector returns `200`, and its log shows successful uploads
- The dashboard shows usage dated after the change
- Subscriptions, service levels and committed capacity match your agreement

---

## See also

- [Keystone — Procedures](../procedures/)
- [Keystone — Scripts](../scripts/)
- [Keystone — Health Checks](../health-checks/)
