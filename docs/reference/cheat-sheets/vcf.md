---
tags:
  - reference
  - vmware
  - vcf
description: "VMware Cloud Foundation commands: the sos tool for health and logs, and read-only SDDC Manager API calls."
---
# VCF Cheat Sheet

<div class="kb-summary">
Check the health of VMware Cloud Foundation, collect logs, and read the inventory of SDDC Manager.

*Applies to: VMware Cloud Foundation 9.0 (the API calls also exist in 5.2)*
</div>

## sos: health and logs

Sign in to SDDC Manager over SSH, change to root with `su`, and go to the folder of the tool.

```bash
cd /opt/vmware/sddc-support
./sos --health-check --short
```

| Option | What it does |
|---|---|
| `--health-check` | Runs all health checks |
| `--short` | Shows only failures and warnings |
| `--certificate-health` | Checks certificates |
| `--ntp-health` | Checks time |
| `--connectivity-health` | Checks connections |
| `--services-health` | Checks services |
| `--sddc-manager-logs` | Collects the logs of SDDC Manager |
| `--vc-logs`, `--nsx-logs`, `--esx-logs` | Collects logs of one product |
| `--zip --log-dir <folder>` | Makes a zip file in this folder |

## SDDC Manager API

First ask for a token with `POST /v1/tokens`. Then send it in the header `Authorization: Bearer <token>`. The [scripts page](../../virtualization/vmware/products/vmware-cloud-foundation/operations/scripts.md) has more.

| Call | What it shows |
|---|---|
| `GET /v1/domains` | Workload domains |
| `GET /v1/clusters` | Clusters |
| `GET /v1/hosts?status=ASSIGNED` | Hosts in use |
| `GET /v1/hosts?status=UNASSIGNED_USEABLE` | Hosts that are free to use |
| `GET /v1/hosts?status=UNASSIGNED_UNUSEABLE` | Hosts that need a cleanup first |
| `GET /v1/tasks` | Tasks and their state |
| `GET /v1/bundles` | Update bundles |
| `GET /v1/upgrades` | Upgrades |

In a shell, put the address in quotes. Otherwise the shell reads the `?` as its own sign.

!!! danger "Passwords in clear text"
    `lookup_passwords` and `GET /v1/credentials` show real passwords. Don't run them while you share your screen, and don't save the output.

All calls are in Broadcom's [SDDC Manager API reference](https://developer.broadcom.com/xapis/sddc-manager-api/latest/).

## See also

- [Command reference](../../virtualization/vmware/products/vmware-cloud-foundation/operations/cli-reference.md)
- [Procedures](../../virtualization/vmware/products/vmware-cloud-foundation/operations/procedures.md)
- [Health checks](../../virtualization/vmware/products/vmware-cloud-foundation/operations/health-checks.md)
