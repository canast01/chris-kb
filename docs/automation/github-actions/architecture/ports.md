---
tags:
  - github-actions
  - automation
  - networking
  - firewall
  - ports
  - cicd
description: "Firewall rules for self-hosted GitHub Actions runners: outbound HTTPS to GitHub, proxies, and the ports to your own servers."
---
# GitHub Actions — Ports and Network Requirements

<div class="kb-summary">
What your own runner must reach. It only makes connections **out**. GitHub never connects to it.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
r: "Your runner"
g: "GitHub\nHTTPS 443"
t: "Your servers\nSSH, HTTPS, WinRM"
r -> g: "asks for jobs"
r -> t: "deploys"
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- This page is only for **your own** runners. GitHub's runners need no rules in your firewall
- You don't need any rule for connections that come **in**
- **Allow names, not IP addresses.** GitHub says that only the names stay the same

## To GitHub

All of these are **TCP 443, outbound**.

| For | Names |
|---|---|
| **Always needed**, also for OIDC | `github.com`, `api.github.com`, `*.actions.githubusercontent.com` |
| Download actions | `codeload.github.com` |
| Logs, artifacts, caches | `results-receiver.actions.githubusercontent.com`, `*.blob.core.windows.net` |
| Update the runner | `objects.githubusercontent.com`, `objects-origin.githubusercontent.com`, `github-releases.githubusercontent.com`, `github-registry-files.githubusercontent.com` |
| Download files of a release | `release-assets.githubusercontent.com` |
| GitHub Packages and containers | `ghcr.io`, `*.pkg.github.com`, `pkg-containers.githubusercontent.com` |
| Git LFS | `github-cloud.githubusercontent.com`, `github-cloud.s3.amazonaws.com` |
| Dependabot jobs | `dependabot-actions.githubapp.com` |

The list can change. Look at [GitHub's list](https://docs.github.com/en/actions/reference/runners/self-hosted-runners#accessible-domains-by-function) before you ask for a rule.

!!! warning "`*.blob.core.windows.net` is wide"
    Every customer of Azure Storage has a name that ends like this. If your security team doesn't allow it, logs and artifacts won't work.

## To Your Own Servers

Open only what your jobs use, and only from the runner.

| Port | Target | For |
|---|---|---|
| 22 TCP | Linux servers | SSH, Ansible |
| 5986 TCP | Windows servers | WinRM over HTTPS |
| 443 TCP | vCenter, cloud APIs, registries | Terraform, containers |
| 6443 TCP | Kubernetes API | `kubectl`, Helm. Your cluster can use another port |

## Proxy

Put the settings in a file called `.env` in the folder of the runner, then restart the runner:

```text
https_proxy=http://proxy.example.com:8080
http_proxy=http://proxy.example.com:8080
no_proxy=localhost,127.0.0.1,.example.com
```

- Use **small letters** on Linux
- `no_proxy` works with names, not with IP ranges
- If the proxy opens HTTPS traffic, the runner must trust the CA of your company. **Don't turn off the certificate check**

See [GitHub's page about proxies](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/use-proxy-servers).

## Verify

On the runner:

```bash
curl -sS -o /dev/null -w '%{http_code}\n' https://api.github.com/
curl -sS -o /dev/null -w '%{http_code}\n' https://codeload.github.com/
nc -zv <server> 22
```

Any number from `curl` means that the network works. An error message instead of a number means that it doesn't.

The runner can also test itself. It needs a personal access token with the `workflow` scope. Type it in, so that it isn't in the history of your shell:

```bash
cd <runner-folder>
read -rs PAT
./config.sh --check --url https://github.com/OWNER/REPO --pat "$PAT"
unset PAT
```

Each test shows `PASS` or `FAIL`. The details are in the folder `_diag`. Other users of the machine can see the token while the test runs, so delete the token afterwards.

## If It Fails

| You see | Do this |
|---|---|
| `Could not resolve host` | Fix DNS on the runner |
| `Connection timed out` | The firewall blocks it, or you need the proxy |
| `SSL certificate problem` | Something opens the traffic. Ask your security team for the CA certificate, and install it on the runner |
| `FAIL` for one service only | Compare the rule with the table above |

## See also

- [Diagnostics](../troubleshooting/diagnostics/index.md)
- [Ansible — Ports](../../ansible/architecture/ports.md)
- [Terraform — Ports](../../terraform/architecture/ports.md)
