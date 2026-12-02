---
tags:
  - terraform
  - automation
  - networking
  - firewall
  - ports
  - iac
description: "Firewall port reference for Terraform and Terraform Enterprise (TFE). Terraform CLI is a client tool with no listening ports. The relevant rules are..."
---
# Terraform — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for Terraform and Terraform Enterprise (TFE). Terraform CLI is a client tool with no listening ports. The relevant rules are outbound from the execution environment to provider APIs, and inbound to TFE when self-hosted.

*Applies to: Terraform CLI 1.x (checked against 1.17.2) / Terraform Enterprise / HCP Terraform*
</div>
![Terraform — Ports and Network Requirements](../../../assets/automation-terraform-architecture-ports.svg)

## Before you begin

- Standalone Terraform CLI has no listening ports — open only outbound rules from where `terraform apply` runs
- Terraform Enterprise (TFE) is a self-hosted server that needs inbound 443 from operators and CI/CD systems
- Provisioner connections (for `remote-exec`, `file` provisioner) use SSH (22) or WinRM (5986) from TFE or the runner
- All provider plugins connect outbound from the execution host to the provider's API endpoint on 443

---

## Inbound — Admin to Terraform Enterprise (Self-Hosted)

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 443 | TCP | Operators, CI/CD pipelines (GitHub, GitLab, Jenkins) | TFE web UI and REST API; VCS webhook receiver |
| 80 | TCP | Clients | HTTP — redirects to 443 |
| 22 | TCP | Jump hosts | TFE OS management (SSH) |

---

## TFE Cluster Internal (Active/Active)

| Port | Protocol | Between | Purpose |
|---|---|---|---|
| 443 | TCP | TFE nodes | Inter-node API |
| 8201 | TCP | TFE nodes | Vault HA cluster (if bundled Vault) |
| 5432 | TCP | TFE → PostgreSQL | TFE database (external PostgreSQL) |

---

## Terraform (CLI or TFE) to Provider APIs

All Terraform provider calls are HTTPS outbound to the provider's API endpoint.

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 443 | TCP | *.amazonaws.com | AWS provider |
| 443 | TCP | management.azure.com | Azure provider |
| 443 | TCP | *.googleapis.com | GCP provider |
| 443 | TCP | vCenter FQDN | vSphere provider (vCenter API) |
| 443 | TCP | NSX Manager | NSX provider |
| 443 | TCP | NetApp ONTAP cluster mgmt | NetApp ONTAP provider |
| 443 | TCP | Pure FlashArray mgmt | Pure Storage provider |
| 443 | TCP | Vault/HCP Vault | Vault provider for secrets |
| 443 | TCP | GitHub/GitLab | GitHub/GitLab provider |

---

## Terraform Provisioners (remote-exec, file)

When using `remote-exec` or `file` provisioners to configure resources after creation:

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 22 | TCP | TFE / Terraform runner | Newly provisioned Linux VMs | SSH — post-creation configuration |
| 5986 | TCP | TFE / Terraform runner | Newly provisioned Windows VMs | WinRM HTTPS — post-creation configuration |

---

## Outbound — TFE to External Services

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 443 | TCP | releases.hashicorp.com, registry.terraform.io | Provider plugin downloads, Terraform CLI updates |
| 443 | TCP | HCP API (app.terraform.io) | HCP Terraform remote state, remote operations |
| 443 | TCP | VCS providers (github.com, gitlab.com) | Webhook delivery, repository access for runs |
| 25 | TCP | SMTP relay | Email notifications |

---

## Firewall Zone Summary

| From | To | Ports | Notes |
|---|---|---|---|
| Operators / CI/CD | TFE | 443 | UI, API, and VCS webhook receiver |
| TFE / Terraform runner | vCenter, AWS, Azure, GCP, etc. | 443 | All provider API calls |
| TFE / runner | Linux provisioned VMs | 22 | remote-exec provisioner |
| TFE / runner | Windows provisioned VMs | 5986 | WinRM provisioner |
| TFE | releases.hashicorp.com | 443 | Provider downloads |
| TFE | VCS (GitHub, GitLab) | 443 | Run triggers, repo access |

---

## Verify

```bash
# These reachability checks use the system's trusted CAs. For a server with an internal CA, add --cacert <ca-file>. Never skip the check with -k
# From Terraform runner — test vCenter provider endpoint
curl -s -o /dev/null -w "%{http_code}" https://<vcenter-fqdn>/rest/com/vmware/cis/session

# From Terraform runner — test AWS API endpoint
curl -s -o /dev/null -w "%{http_code}" https://sts.amazonaws.com/

# From Terraform runner — test TFE API (if using remote backend)
curl -s -o /dev/null -w "%{http_code}" https://<tfe-hostname>/api/v2/ping

# From Terraform runner — test SSH to a VM that was just created
nc -zv <new-vm-ip> 22

# Simple connectivity test for any provider
terraform plan -var 'test=true' 2>&1 | grep -i "error\|warning\|failed\|timeout" || echo "Plan succeeded"
```


```text title="Expected output"
Output varies; see https://curl.se/docs/manpage.html (-w "%{http_code}")
The status code depends on the endpoint and on authentication (an unauthenticated vCenter session call does not return 200); any HTTP code, rather than a timeout, shows the port is reachable.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `nc: connect to 10.42.18.55 port 22 (tcp) failed: Connection refused` | Verify the VM has finished booting and SSH is listening; check security group rules and network ACLs allow port 22 from the Terraform runner's IP. |
    | `Error: error reading provider config: missing required argument "token"` | Ensure all required provider credentials (vCenter username/password, AWS access keys, TFE token) are set as environment variables or in the Terraform variables file before running plan. |
---

## See also

- [Terraform — Architecture](../how-it-works/)
- [Terraform — Deploy](../../deploy/)
- [Terraform — Operations](../../operations/)
- [Ansible — Ports](../../ansible/architecture/ports.md)
