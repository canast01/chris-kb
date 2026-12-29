---
tags:
  - git
  - itsm
  - version-control
  - networking
  - firewall
  - ports
description: "Network ports for GitLab Self-Managed and GitHub Enterprise Server: users, runners, admins, Gitaly, replicas, and how to test them."
---
# Git (Self-Hosted) — Ports and Network Requirements

<div class="kb-summary">
Which ports to open for GitLab and GitHub Enterprise Server, and how to test them.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
u: "Users and runners"
g: "Git server"
a: "Admins"
x: "LDAP, email, webhooks"
u -> g: "443 and 22"
a -> g: "admin ports"
g -> x: "636, 465, 443"
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** to change a firewall, the network team
- **Changes:** open only what you use, and only from the networks that need it
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## Users and Runners

| Port | For |
|---|---|
| **443** | Website, API, Git over HTTPS, runners |
| **22** | Git over SSH |
| 80 | Sends people on to 443 |

A runner connects **to** the server. The server doesn't connect to the runner.

## GitLab, Between Its Own Servers

On one server, most parts talk over local sockets, so you don't open these ports. You need them if you put the parts on different servers.

| Port | Part |
|---|---|
| 8075, or **9999 with TLS** | Gitaly |
| 2305, or **3305 with TLS** | Praefect (Gitaly Cluster) |
| 5432 | PostgreSQL |
| 6432 | PgBouncer |
| 6379 | Redis |
| 26379 | Redis Sentinel |
| 8300, 8301 (TCP and UDP), 8500, 8600 | Consul |
| 8008 | Patroni |
| 5050 | Container registry, if it has its own port |
| 9090, 9100, 9168 | Monitoring. Never open these to users |

The [GitLab list](https://docs.gitlab.com/administration/package_information/defaults/) has all of them.

## GitHub Enterprise Server

| Port | For | Open to |
|---|---|---|
| 443, 80, 22 | Users | Users |
| **8443** | Management Console | Admins only |
| **122** | Admin SSH | Admins, and the other nodes |
| **1194/UDP** | Replica (VPN) | The other nodes |
| 123/UDP | Time | |
| 161/UDP | SNMP | Monitoring |
| 25 | Email replies | Mail server |
| 9418 | Unencrypted Git | **Leave closed** |

Source: [GitHub Enterprise Server ports](https://docs.github.com/en/enterprise-server@3.23/admin/configuring-settings/configuring-network-settings/network-ports).

## From the Server to Others

| Port | To |
|---|---|
| 636 | LDAP with TLS |
| 465 or 587 | Mail server |
| 443 | Webhooks, Jira, SAML, updates |

## Verify

```bash
# Website and API
curl -sS -o /dev/null -w '%{http_code}\n' https://gitlab.example.com/users/sign_in

# Git over SSH. It should greet you by name
ssh -T git@gitlab.example.com

# From the GitLab server to Gitaly on another server
nc -zv <gitaly_server> 9999
```

`200` means that the website answers. A certificate error is a real problem: ask the owner of the server, and don't switch the check off.

## See also

- [Integrations](integrations/index.md)
- [Diagnostics](../troubleshooting/diagnostics/index.md)
- [GitHub Actions — Ports](../../../automation/github-actions/architecture/ports.md)
