---
description: "Dell InsightIQ command-line tools: maintenance scripts, showupg and ovftool, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - dell
---
# Dell InsightIQ — CLI Reference

<div class="kb-summary">
Command-line tools for Dell InsightIQ 6.4 that Dell's installation guide documents: the maintenance scripts in /usr/share/storagemonitoring/scripts, showupg for upgrade status, and ovftool for verifying the OVA.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Scripts

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "SSH to InsightIQ host"
n_b: "scripts in\n/usr/share/storagemonitoring/scripts"
n_c: "showupg"
n_a -> n_b
n_a -> n_c
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system. Earlier versions of this page showed service commands and API calls we couldn't check; they've been removed.

```text
/usr/share/storagemonitoring/scripts/log_collection.sh
/usr/share/storagemonitoring/scripts/restart.sh
/usr/share/storagemonitoring/scripts/system_shutdown.sh
/usr/share/storagemonitoring/scripts/system_startup.sh
```

`uninstall-iiq.sh` removes InsightIQ **and all its data**. Export the data first if you need it.

## Upgrade Status

```text
showupg --status
showupg --log
```

## Verify the OVA

```text
ovftool InsightIQ_x.x.x.ova
```

## REST API

Dell's guide says clusters can be added through the InsightIQ REST API as well as the web interface. Use Dell's API
documentation for your version.

## See also

- [Operations](../operations/index.md)
- [Scripts](../scripts/index.md)
