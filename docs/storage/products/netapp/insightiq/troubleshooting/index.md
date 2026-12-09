---
description: "Dell InsightIQ troubleshooting: login, cluster connection, OVA certificate warnings, installation and upgrade logs and log collection, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
---
# Dell InsightIQ — Troubleshooting

<div class="kb-summary">
Troubleshooting Dell InsightIQ 6.4 with what Dell's installation guide says: login problems, clusters that won't connect, certificate warnings during OVA deployment, failed installs and upgrades, and collecting logs.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Before you begin

<!-- b1-iiq -->
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system. Collect logs before changing anything.

```mermaid
flowchart LR
    S["Symptom"] --> L["Collect logs<br/>(log_collection.sh)"] --> C["Check the table below"] --> E["Dell Support<br/>if unresolved"]
```

## Common Problems

| Symptom | What the guide says |
|---|---|
| Web interface doesn't load | Check the address and port 8000, and the IP or hostname given at installation |
| "Username or password is incorrect" at first login | The user is `administrator`; the password is the one given at installation |
| Can't add or connect to a cluster | The insightiq user's password on the cluster may have expired; reset it as Dell's KB describes, then add the cluster again |
| Adding a cluster by hostname fails | Set the search domain in `/etc/resolv.conf`, then run `restart.sh` |
| "The certificate is not trusted" when deploying the OVA | Add Entrust's two code-signing root certificates to vCenter's trusted roots, then redeploy |
| Installation fails | Port 5001 must be free; on Scale, IPv6 must not be disabled in GRUB and bash must not run interactively |
| Upgrade problems | `showupg --status`, and the log under `/usr/share/storagemonitoring/logs/upgrade/log/` |
| Stopped after the datastore's PowerScale cluster failed over | Not supported in 6.4: see the guide's DR failover section |

## Collect Logs

```text
/usr/share/storagemonitoring/scripts/log_collection.sh
```

Log bundles go to `/var/log`.

## Verify resolution

- The symptom has stopped, and every cluster is collecting again

---

## See also

- [Architecture](../architecture/)
- [Capacity](../capacity/)
- [Cli Reference](../cli-reference/)
- [Deploy](../deploy/)
- [Design Standards](../design-standards/)
- [Integration](../integration/)
- [Learning Path](../learning-path/)
- [Lifecycle](../lifecycle/)
- [Operations](../operations/)
- [Performance](../performance/)
- [Reports](../reports/)
- [Scripts](../scripts/)
- [Security](../security/)
- [Vendor Support](../vendor-support/)
- [Workloads](../workloads/)
- [InsightIQ — Overview](../)
