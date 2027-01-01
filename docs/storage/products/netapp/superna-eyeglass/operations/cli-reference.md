---
description: "Superna Eyeglass igls CLI reference: admin health, version, schedules, auth, appliance report, app restore and pull-config, from Superna's CLI guide."
tags:
  - dell
  - operations

---
# Superna Eyeglass — CLI Reference

<div class="kb-summary">
The igls commands from Superna's Eyeglass CLI guide that most admins need: health, version, schedules, AD auth settings, the appliance report, backup restore and a few settings. Earlier versions of this page listed igls commands that don't exist.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system. Full list: Superna's [CLI guide](https://docs.superna.io/dellcyber/disasterrecovery/reference/cli_guide/).
The status, readiness and failback commands that earlier versions of this page showed aren't in Superna's guide.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_r: "Read-only:\nadmin health, version,\nschedules, auth"
n_d: "Diagnostics:\nappliance report"
n_c: "Changes:\nschedules set, app restore"
n_r -> n_d
n_d -> n_c
```

## Read-only

```text
igls admin health
igls admin version
igls admin appid
igls admin schedules
igls admin auth
igls auth 2fa --command status
```

## Diagnostics

```text
igls appliance report
```

`igls appliance rediscover` rebuilds the database. Run it only when Superna Support asks.

## Changes

```text
igls admin schedules set --id Replication --enabled false
igls adv failovermode set --parallel=true
igls app restore /full_path_to_your_file.extension/
igls app pull-config --ip=<ip> --user=<user>
```

---

## See also

- [Superna Eyeglass — Procedures](../procedures/)
- [Superna Eyeglass — Scripts](../scripts/)
- [Superna Eyeglass — Health Checks](../health-checks/)
