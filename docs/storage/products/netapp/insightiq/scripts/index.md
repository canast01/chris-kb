---
description: "Dell InsightIQ scripts: log collection, restart, shutdown, startup, uninstall, IP conflict and network scripts, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - dell
---
# Dell InsightIQ — Scripts

<div class="kb-summary">
The maintenance scripts Dell ships with InsightIQ 6.4 in /usr/share/storagemonitoring/scripts, what each does according to Dell's installation guide, and cautions for using them.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Dell's Scripts

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_l: "log_collection.sh"
n_s: "Dell Support"
n_r: "restart.sh"
n_i: "InsightIQ containers"
n_l -> n_s
n_r -> n_i
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system.

| Script | What it does | Caution |
|---|---|---|
| `log_collection.sh` | Bundles logs into a tar file | Safe to run |
| `restart.sh` | Restarts one or all containers | Interrupts collection briefly |
| `system_shutdown.sh` | Shuts down InsightIQ and the OS | Stops monitoring |
| `system_startup.sh` | Starts InsightIQ | |
| `uninstall-iiq.sh` | Uninstalls InsightIQ | **Deletes all collected data** |
| `check_ip_conflict.sh` / `check_ip_conflict_ova.sh` | Check for IP conflicts | |
| `update_iiq_network.sh` / `update_iiq_network_ova.sh` | Apply new network settings | Can cut off access if wrong |

Usage details are in the Maintenance chapter of Dell's InsightIQ Administration Guide.

## If You Write Your Own Checks

Treat a failed command, timeout or empty result as UNKNOWN, not healthy. Never put passwords in scripts.

## See also

- [CLI Reference](../cli-reference/index.md)
