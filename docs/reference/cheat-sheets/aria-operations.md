---
tags:
  - reference
  - vmware
  - aria
description: "Aria Operations commands for cloud proxies and content, and the first API calls."
---
# Aria Operations Cheat Sheet

<div class="kb-summary">
Commands for cloud proxies and content, and how to sign in to the API. From Broadcom's 8.18 guide.

*Applies to: VMware Aria Operations 8.18*
</div>

## Cloud proxy

Run these on the cloud proxy.

| Command | What it does |
|---|---|
| `cprc-cli -s` | Shows state, version and connection to the cluster |
| `cprc-cli -v -d all` | Checks installation, network, services and connection |
| `cprc-cli -cs` | Shows the state of the certificate |
| `cprc-cli -sb true` | Makes a support bundle, with system logs |

## Content

On an analytics node, `ops-cli.sh` exports and imports content. It is in the folder `tools/opscli`. Add `-h` to see the options.

| Group | Content |
|---|---|
| `dashboard` | Dashboards |
| `view`, `report`, `template` | Views, reports and their templates |
| `supermetric` | Super metrics |

## API

| Step | Call |
|---|---|
| 1. Get a token | `POST /suite-api/api/auth/token/acquire` |
| 2. Send it with each call | Header `Authorization: OpsToken <token>` |
| 3. Give it back | `POST /suite-api/api/auth/token/release` |

Every node has the full list of calls at `https://<node>/suite-api/docs/rest/index.html`.

## See also

- [Command reference](../../virtualization/vmware/products/aria-operations/operations/cli-reference.md)
- [Procedures](../../virtualization/vmware/products/aria-operations/operations/procedures.md)
- [Scripts](../../virtualization/vmware/products/aria-operations/operations/scripts.md)
