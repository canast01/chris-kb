---
description: "Aria Operations commands: ops-cli, cprc-cli, sshd and password commands and the suite-api REST API, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware

---
# Aria Operations — CLI Reference

<div class="kb-summary">
Command-line tools Broadcom's Aria Operations 8.18 guide documents: ops-cli on the analytics nodes for content such as dashboards and super metrics, cprc-cli on cloud proxies, a few hardening commands, and the REST API.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page used commands from other products and API paths that
aren't in Broadcom's guide; they've been removed.

```mermaid
flowchart LR
    O["ops-cli<br/>(analytics node)"] --> N["Content: dashboards,<br/>views, super metrics"]
    C["cprc-cli<br/>(cloud proxy)"] --> P["Proxy status,<br/>bundles, certs"]
    A["REST API<br/>/suite-api"] --> X["Automation"]
```

## ops-cli

On analytics nodes, in `<VCOPS_BASE>/tools/opscli/` (`ops-cli.sh` or `ops-cli.py`). Every command takes `-h`.
Command groups: `dashboard`, `template`, `supermetric`, `attribute`, `reskind`, `report`, `view` and `file`. Example
syntax from the guide:

```text
dashboard export -h | user-name dashboard-name [output-dir]
```

## cprc-cli (cloud proxy)

| Command | Use |
|---|---|
| `cprc-cli -s` | Status, configuration, version and connection to the cluster |
| `cprc-cli -sb true` or `false` | Support bundle with or without journal logs, saved under `/storage/core/vmware-vrops-cprc/support` |
| `cprc-cli -v -d all` | Checks installation, network, services and connection; log in `/var/log/support/cprc.analysis.log` |
| `cprc-cli -cs` | Certificate status |
| `cprc-cli -rc` | Replace the cloud proxy's self-signed certificate (KB 89583) |
| `cprc-cli -u PRODUCT_PAK` | Manual upgrade if the automatic one fails (KB 80590) |
| `cprc-cli -fm` | Turn on FIPS mode |

## REST API

Get a token with `POST /suite-api/api/auth/token/acquire`, then send `Authorization: OpsToken <token>`. Release it with
`POST /suite-api/api/auth/token/release`. The API reference is installed with the product at
`https://<node>/suite-api/docs/rest/index.html`. API access is a role permission under **Administration > Control
Panel > Access Control**.

---

## See also

- [Aria Operations Procedures](../procedures/)
- [Aria Operations Scripts](../scripts/)
- [Aria Operations Health Checks](../health-checks/)
