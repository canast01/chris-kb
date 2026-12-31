---
tags:
  - dell
description: "What Dell Secure Connect Gateway does, how systems connect through it, and where to find checks, ports and answers."
---
# Dell Secure Connect Gateway

<div class="kb-summary">
What the gateway does, how systems connect through it, and where to go next.

*Applies to: Secure Connect Gateway 5.x (virtual edition)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="operations/"><strong>Operations</strong><span>Daily checks, updates, and what to do when a system stops reporting.</span></a>
<a class="kb-card" href="cli-reference/"><strong>CLI Reference</strong><span>Safe checks from an admin computer, and why the old commands were removed.</span></a>
<a class="kb-card" href="scripts/"><strong>Scripts</strong><span>A small, tested script that checks the gateway's certificate.</span></a>
</div>

## Overview

The gateway is a virtual machine that sits between your Dell systems and Dell. Your systems send it alerts and health data, and it passes them on. Dell Support can also use it to reach a system remotely, **if you allow it**. It replaced Secure Remote Services (ESRS) and SupportAssist Enterprise.

```d2
direction: right
sys: "Your Dell systems"
gw: "Secure Connect Gateway"
pm: "Policy Manager (optional)"
dell: "Dell"
adm: "Admin's browser"
sys -> gw: "9443: alerts, health"
gw -> dell: "443 and 8443 out"
gw -> pm: "8443 or 8888"
adm -> gw: "5700: web page"
```

## Good to know

| Fact | Why it matters |
|---|---|
| **The web page is on port 5700** | Port 9443 is for systems, not for people |
| **The gateway starts the connections to Dell** | You don't need to open a port from the internet |
| **You need Dell's core and global servers, on 443 and 8443** | See [Ports](../dell-aiops/architecture/ports.md) for the list |
| **A web filter must not decrypt this traffic** | The gateway then can't trust the connection to Dell |
| **One gateway is a single point of failure** | Dell prefers two or more for high availability |
| **Policy Manager controls remote access** | It can ask you to approve each session, and it keeps an audit log |

!!! note "Where these facts come from"
    Dell's *Secure Connect Gateway 5.x* guides (excerpts and a copy of the support matrix) and Dell's CloudIQ white paper (H15691). Screens change between versions, so check Dell's guide for yours. Nothing here was run on a real gateway.

## See also

- [Operations](operations/index.md)
- [FAQ](operations/faq.md)
- [Ports](../dell-aiops/architecture/ports.md)
- [Deploy the gateway](../dell-aiops/deploy/index.md)
