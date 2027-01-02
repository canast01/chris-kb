---
tags:
  - architecture
  - dell
description: "Connect Dell InsightIQ 6.4 to PowerScale clusters, Active Directory or LDAP, e-mail, DNS and Dell Connectivity Services, with the ports."
---
# Dell InsightIQ — Integrations

<div class="kb-summary">
What InsightIQ connects to, and which ports it needs.

*Applies to: Dell PowerScale InsightIQ 6.4*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
i: "InsightIQ"
p: "PowerScale\n8080"
l: "Sign-in:\nAD or LDAP"
e: "E-mail\n25, 587"
c: "Dell\n9443"
i -> p
i -> l
i -> e
i -> c
```
## PowerScale

Add a cluster in **Settings > Manage Monitored Cluster**, or with the REST API. InsightIQ signs in as the user `insightiq`, normally on port 8080.

!!! warning "Each cluster in only one InsightIQ at a time"

## Sign-In with AD or LDAP

| Port | What for |
|---|---|
| TCP 389, 636 | LDAP, and LDAP with TLS |
| TCP 3268, 3269 | global catalog |
| TCP 88 | Kerberos |
| TCP 5985, 5986, 9389 | some Active Directory tasks |

## E-Mail

Port 25, or 587 with encryption.

## DNS

To add clusters by **name**, set the search domain in `/etc/resolv.conf`, and run `restart.sh`.

## Dell Connectivity Services

If you switch it on, InsightIQ sends data to Dell on port 9443. The file `/etc/machine-id` must exist on the server.

## Verify

- You can sign in with a directory account
- A test e-mail arrives
- Each cluster shows new data

Source: Dell *PowerScale InsightIQ 6.4.0 Installation Guide* (November 2026). Nothing was run on a real system.

## See also

- [How It Works](how-it-works.md)
- [Design Standards](design-standards.md)
- [Ports](ports.md)
