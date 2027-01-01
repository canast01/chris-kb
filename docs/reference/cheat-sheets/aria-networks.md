---
tags:
  - reference
  - vmware
  - aria
description: "consoleuser commands and API calls for Aria Operations for Networks."
---
# Aria Operations for Networks Cheat Sheet

<div class="kb-summary">
Commands on the platform and collector VMs, and the first API calls.

*Applies to: VMware Aria Operations for Networks 6.14 (VCF Operations for networks in VCF 9)*
</div>

## On a platform or collector VM

Sign in as `consoleuser`. Press Tab to complete a command, or add `-h` for help.

| Command | What it shows |
|---|---|
| `show-service-status` | State of the services |
| `show-connectivity-status` | Connection to the platform and to support |
| `show-version` | Version |
| `show-config` | Settings of this VM |
| `disk-usage` | Disk space |
| `ping <host>`, `nslookup <name>` | Network and DNS |
| `support-bundle list` | Support bundles on this VM |

`support-bundle create` makes a new bundle. `services restart all` restarts all services: the web interface is away for a while.

## API

A token is valid for 5 hours. The [scripts page](../../virtualization/vmware/products/aria-operations-for-networks/operations/scripts.md) shows how to get one without typing the password in the command.

| Call | What it does |
|---|---|
| `GET /api/ni/info/version` | Shows the version |
| `GET /api/ni/infra/nodes` | Lists platform and collector nodes |
| `GET /api/ni/data-sources/vcenters` | Lists the connected vCenters |
| `GET /api/ni/groups/applications` | Lists applications |
| `POST /api/ni/search` | Searches, like the search bar |
| `POST /api/ni/micro-seg/recommended-rules` | Suggests firewall rules from real traffic |
| `DELETE /api/ni/auth/token` | Signs out |

## See also

- [Command reference](../../virtualization/vmware/products/aria-operations-for-networks/operations/cli-reference.md)
- [Procedures](../../virtualization/vmware/products/aria-operations-for-networks/operations/procedures.md)
- [Health checks](../../virtualization/vmware/products/aria-operations-for-networks/operations/health-checks.md)
