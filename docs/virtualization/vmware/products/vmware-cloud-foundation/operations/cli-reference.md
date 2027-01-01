---
description: "VCF 9.0 commands: sos path and options, log locations and SDDC Manager API authentication, from Broadcom's documentation."
tags:
  - operations
  - vcf
  - vmware

---
# VCF — CLI Reference

<div class="kb-summary">
Command-line tools Broadcom documents for VCF 9.0: the sos (Supportability and Serviceability) tool in /opt/vmware/sddc-support on SDDC Manager or the VCF Installer, its health-check and log options, and the SDDC Manager API with bearer tokens.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Earlier versions of this page used an invented sos path, service names and API calls; they've been
removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "SSH to the\nappliance"
n_r: "su to root"
n_c: "cd /opt/vmware/sddc-support"
n_o: "./sos options"
n_s -> n_r
n_r -> n_c
n_c -> n_o
```

## sos

SSH to the appliance (on the VCF Installer, Broadcom uses the `admin` account), `su` to root and run `./sos` from
`/opt/vmware/sddc-support`. Use it on the VCF Installer during deployment, and only on SDDC Manager afterwards.

| Option | Use |
|---|---|
| `--health-check` | All health checks |
| `--short` | Show only failures and warnings |
| `--certificate-health`, `--ntp-health`, `--services-health`, `--connectivity-health`, `--compute-health` | Single checks |
| `--collect-all-logs` | Logs for all components |
| `--sddc-manager-logs`, `--vc-logs`, `--nsx-logs`, `--esx-logs` | Logs for one component |
| `--operations-logs`, `--operations-fleet-logs`, `--automation-logs` | VCF Operations, fleet management or Automation logs |
| `--zip`, `--log-dir <dir>` | Zip the output; choose where it goes |
| `--force` | Run while workflows are running |
| `--history` | Last twenty sos operations |

## Logs

| Log | Path |
|---|---|
| VCF Installer domain manager | `/var/log/vmware/vcf/domainmanager/domainmanager.log` |
| Fleet management (VCF Operations, Automation) | `/var/log/vrlcm/vmware_vrlcm.log` |

## SDDC Manager API

Broadcom's SDDC Manager API reference uses an access token: request one with `POST /v1/tokens`, then send it as a
Bearer token in the `Authorization` header. Credentials are managed with `PATCH /v1/credentials`. Password
expiry data is real-time in the API, but refreshed once a day in VCF Operations.

---

## See also

- [VCF — Procedures](../procedures/)
- [VMware Cloud Foundation — Operational Scripts](../scripts/)
- [VCF — Health Checks](../health-checks/)
