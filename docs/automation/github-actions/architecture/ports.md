---
tags:
  - github-actions
  - automation
  - networking
  - firewall
  - ports
  - cicd
description: "Firewall port reference for GitHub Actions with self-hosted runners. GitHub-hosted runners run in GitHub's cloud — no on-premise firewall rules needed for..."
---
# GitHub Actions — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for GitHub Actions with self-hosted runners. GitHub-hosted runners run in GitHub's cloud — no on-premise firewall rules needed for those. Self-hosted runners require outbound 443 to github.com and any deployment target ports.

*Applies to: GitHub Actions with self-hosted runners*
</div>
![GitHub Actions — Ports and Network Requirements](../../../assets/automation-github-actions-architecture-ports.svg)

## Self-Hosted Runner — Outbound to GitHub

Self-hosted runners connect **outbound** to GitHub — no inbound from GitHub to the runner is required.

Domain list per [Self-hosted runners reference — Communication](https://docs.github.com/en/actions/reference/runners/self-hosted-runners).

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 443 | TCP | github.com, api.github.com, *.actions.githubusercontent.com | Essential operations (job assignment); OIDC tokens |
| 443 | TCP | codeload.github.com | Downloading actions |
| 443 | TCP | results-receiver.actions.githubusercontent.com, *.blob.core.windows.net | Job summaries, logs, artifacts and caches |
| 443 | TCP | objects.githubusercontent.com, objects-origin.githubusercontent.com, github-releases.githubusercontent.com, github-registry-files.githubusercontent.com | Runner version updates |
| 443 | TCP | ghcr.io, *.pkg.github.com, pkg-containers.githubusercontent.com | GitHub Packages / Container Registry |

## Self-Hosted Runner — Deployment Targets (Job-Specific)

Runners connect to deployment targets during jobs. Open from the runner's IP to each target type:

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 22 | TCP | Linux deployment targets | SSH deployments, Ansible from runner |
| 443 | TCP | vCenter, AWS, Azure, GCP APIs | IaC and cloud deployment |
| 5986 | TCP | Windows deployment targets | WinRM HTTPS — Windows deployment |
| 443 | TCP | Self-hosted GitLab / package registries | Cross-platform integration |
| 443 | TCP | Docker Hub, GHCR, private registry | Container image pull/push |

## Inbound — Webhook Receiver (if repo is self-hosted GitHub Enterprise)

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 443 | TCP | GitHub.com or GitHub Enterprise | Webhook delivery to GitHub Enterprise server |
| 22 | TCP | GitHub Enterprise admin | GitHub Enterprise SSH access |

## Firewall Zone Summary

| From | To | Ports | Notes |
|---|---|---|---|
| Self-hosted runner | github.com | 443 | Job polling — must be open |
| Self-hosted runner | Deployment targets | 22, 443, 5986 | Job-specific — open per deployment type |
| GitHub (cloud) | GitHub Enterprise | 443 | Webhook delivery (if GHE) |

## Verify

```bash
# These reachability checks use the system's trusted CAs. For a server with an internal CA, add --cacert <ca-file>. Never skip the check with -k
# From self-hosted runner host — test GitHub connectivity
curl -s -o /dev/null -w "%{http_code}" https://api.github.com/

# Test runner network access to GitHub services (PAT needs the workflow scope)
./config.sh --check --url https://github.com/<org>/<repo> --pat <personal-access-token>

# From runner — test deployment target
nc -zv <linux-deploy-target> 22
```


```text title="Expected output"
Output varies: curl prints the HTTP status code; `config.sh --check` prints PASS or FAIL for each service (details in `_diag/`); see https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/monitor-and-troubleshoot
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `FAIL` in `config.sh --check` output | Read the check's log file in the runner's `_diag/` directory; verify the `--url` path and that the PAT has the `workflow` scope (classic) or workflows read/write (fine-grained). |
    | `nc: connect to 192.168.1.45 port 22 (tcp) failed: Connection refused` | Confirm the SSH service is running on the target host with `systemctl status ssh` and that firewall rules allow inbound port 22. |
## See also

- [GitHub Actions — Architecture](../how-it-works/)
- [Ansible — Ports](../../ansible/architecture/ports.md)
- [Terraform — Ports](../../terraform/architecture/ports.md)
- [Git — Ports](../../../itsm/git/architecture/ports.md)
