---
tags:
  - keystone
  - netapp
  - networking
  - firewall
  - ports
  - storage-as-a-service
description: "Firewall ports for Keystone Collector, based on NetApp guides."
---
# NetApp Keystone — Ports and Network Requirements

<div class="kb-summary">
Firewall ports for Keystone Collector, based on NetApp guides.

*Applies to: NetApp Keystone STaaS*
</div>

```d2
direction: down

admin_computers: "Admin computers" {shape: rectangle}
keystone_collector: "Keystone Collector" {shape: rectangle}
firewall_or_proxy: "Firewall or proxy" {shape: rectangle}
netapp_services: "NetApp services" {shape: rectangle}

admin_computers -> keystone_collector
keystone_collector -> firewall_or_proxy
firewall_or_proxy -> netapp_services
```

## Before you change a rule

The Collector can get ONTAP usage
[directly or through Unified Manager](how-it-works.md#how-usage-is-collected). Check which
one your site uses, and **ask NetApp before you remove a rule**. Some connections **to** the Collector are
needed, such as SSH from admin computers.

## Keystone Collector

| From | To | Port | When it's needed |
|---|---|---|---|
| Collector | Unified Manager | TCP 443 | Collecting ONTAP usage through Unified Manager |
| Collector | ONTAP management address | Not in NetApp's port list. **Ask NetApp** | Collecting usage directly from ONTAP |
| Collector | StorageGRID admin nodes | TCP 443 | Required for StorageGRID |
| Collector | Internet addresses below | TCP 443 | Direct internet access |
| Collector | Your HTTP proxy | Your proxy port | Internet access through a proxy |
| Collector | DNS servers | TCP and UDP 53 | Always |
| Collector | NTP servers | UDP 123 | Always |
| Collector | Unified Manager | TCP 3306 | Optional: performance data |
| Admin computers | Collector | TCP 22 | Managing the Collector |
| ONTAP cluster and node management addresses | Collector | TCP 8000 and ICMP | Optional: ONTAP firmware updates |

**Health checks (optional):** these use TCP 7777. NetApp's port list shows the
**Collector connecting to your monitoring system**, but its health guide says the
**Collector listens on this port**. If your monitoring system checks the Collector, it
must be able to reach it and be on its allow list. Confirm the rule with NetApp.

The Collector needs `https://keystone.netapp.com` for updates and usage reporting, and
`https://support.netapp.com` for billing information and AutoSupport. Sources:
[vSphere requirements](https://docs.netapp.com/us-en/keystone-staas/installation/vapp-prereqs.html),
[ONTAP requirements](https://docs.netapp.com/us-en/keystone-staas/installation/addl-req.html),
[health checks](https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html)

These rules are for standard mode on vSphere. For Linux, see
[NetApp's Linux requirements](https://docs.netapp.com/us-en/keystone-staas/installation/linux-prereqs.html). For private mode, see
[NetApp's private mode guide](https://docs.netapp.com/us-en/keystone-staas/dark-sites/overview.html).

!!! warning "10.88.0.0/16 addresses"
    While `ks-collector` is running, the Collector can't reach devices in this range.
    Source: [known limitations](https://docs.netapp.com/us-en/keystone-staas/release-notes/known-limitations.html)

## Data Access Protocols (Same as Underlying Storage)

Open only the ports for the protocols you use:

- **ONTAP:** see [NetApp ONTAP — Ports](../../../ontap/architecture/ports/)
- **StorageGRID:** use NetApp's guide for your version, and your own endpoint settings

## Verify

```bash
# On the Collector, if it has direct internet access
curl -sS -o /dev/null -w '%{http_code}\n' --max-time 20 https://keystone.netapp.com/
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/keystone-staas/installation/vapp-prereqs.html
```

Any HTTP code, including 401, 403 or 404, only shows that a web server replied. It could
be a proxy, and **it doesn't prove that usage is being uploaded**. If you get a
certificate error, find out why. **Don't use `-k`.** If your firewall inspects TLS, follow
[NetApp's steps for a custom root CA](https://docs.netapp.com/us-en/keystone-staas/installation/configuration.html).

Next, check the Collector:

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

---

## See also

- [NetApp Keystone — Architecture](../how-it-works/)
- [NetApp ONTAP — Ports](../../ontap/architecture/ports.md)
- [NetApp SnapCenter — Ports](../../snapcenter/architecture/ports.md)
