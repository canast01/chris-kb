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

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Symptom"
n_l: "Collect logs\n(log_collection.sh)"
n_c: "Check the table below"
n_e: "Dell Support\nif unresolved"
n_s -> n_l
n_l -> n_c
n_c -> n_e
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
- [Design Standards](../architecture/design-standards.md)
- [Integration](../architecture/integrations.md)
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
