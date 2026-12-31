---
tags:
  - dell
  - faq
  - operations
description: "Short answers about the Dell gateway: web page, ports, access key, adding systems, high availability, backup and remote access."
---
# Dell Secure Connect Gateway — Frequently Asked Questions

<div class="kb-summary">
Short answers about the gateway: its web page, ports, access key, adding systems, high availability and remote access.

*Applies to: Secure Connect Gateway 5.x (virtual edition)*
</div>

```d2
direction: right
q: "What do you need?"
use: "Sign in: port 5700"
add: "Add a system: often from the system itself"
fix: "Not reporting: check your list, then ports"
rem: "Limit remote access: Policy Manager"
q -> use
q -> add
q -> fix
q -> rem
```

## General

**Q: What does the gateway replace?**
A: Secure Remote Services (ESRS) and SupportAssist Enterprise.

**Q: How do I open the web page?**
A: Go to `https://<gateway>:5700`. Port 9443 is for systems that send alerts and heartbeats, not for people.

**Q: Is there a default admin password?**
A: Not on the gateway. You set the root password when you deploy it, and create the admin account the first time you sign in. **Policy Manager is different:** it comes with a default password, so change it straight away.

**Q: Which version should I use?**
A: Use a version that Dell still supports, and check the release notes. We don't list a version here because it goes out of date.

## Configuration

**Q: What is the access key for?**
A: It links the gateway to your Dell account. You create it, with a PIN, on Dell's support site. It lasts **7 days**, so create it just before you register.

**Q: Can the gateway go through a proxy?**
A: Yes. The proxy or firewall **must not decrypt** the traffic to Dell.

**Q: How do I add a storage system?**
A: It depends on the type. PowerStore, PowerScale, Unity and PowerMax 2500/8500 are set up **on the system itself**, and then appear in the gateway. PowerMax 2000/8000, VMAX3, RecoverPoint and vCenter are added in the gateway. Check the table in Dell's User's Guide.

**Q: Do I need two gateways?**
A: Dell prefers two or more for high availability. With only one, a fault stops alerts and remote support for every system behind it.

## Operations

**Q: How big should the virtual machine be?**
A: The version 5.x support matrix lists 4 processor cores for up to 50 systems, and 8 for 51 to 4,250. Both need 16 GB of memory and 140 GB of disk. Check the matrix for your version.

**Q: How do I control remote access by Dell?**
A: Use Policy Manager. It can ask for your approval before each session, and it keeps an audit log. It must run on a **different server** from the gateway.

**Q: Does adding a system here also add it to CloudIQ (Dell AIOps)?**
A: Not always. You may also have to turn on the cloud monitoring option **on the storage system**. See [Deploy](../../dell-aiops/deploy/index.md).

## Troubleshooting

**Q: A system shows Disconnected. What should I check?**
A: Check the storage system directly first, because Dell may not get its alerts. Then check the network, port 9443 and the support settings. See [Operations](index.md#a-system-stopped-reporting).

**Q: Why were the old commands removed?**
A: We couldn't find them in Dell's guides. See [CLI Reference](../cli-reference/index.md).

## Backup and Recovery

**Q: How do I back up the gateway?**
A: Follow Dell's guide for your version. Keep your own list of systems, proxy settings and email settings too, so you could build a new gateway if you had to.

**Q: What happens to my storage if the gateway fails?**
A: Your storage keeps working. But **alerts, remote support and cloud data stop**, so watch the systems directly until it's fixed.

!!! note "Where these facts come from"
    Dell's *Secure Connect Gateway 5.x* guides (excerpts and a copy of the support matrix) and Dell's CloudIQ white paper (H15691). Screens change between versions, so check Dell's guide for yours. Nothing here was run on a real gateway.

## See also

- [Operations](index.md)
- [Overview](../index.md)
- [Dell AIOps — FAQ](../../dell-aiops/operations/faq.md)
