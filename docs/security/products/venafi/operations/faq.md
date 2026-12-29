---
tags:
  - venafi
  - faq
  - operations
description: "Short answers about Venafi: versions, renewal, network scans, upgrades, adding a CA, backups and private keys."
---
# Venafi Trust Protection Platform — Frequently Asked Questions

<div class="kb-summary">
Short answers to common questions about Venafi.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
q: "Question"
f: "This page"
p: "Steps in\nProcedures"
s: "Vendor support"
q -> f -> p -> s
```

## General

**Q: Which version should I use?**
A: The newest one that you have tested. In December 2026, that's 26.2 or 26.1. Version 24.3 and older get no more fixes. See [supported versions](install-upgrade/index.md#supported-versions).

**Q: Why does everything have a new name?**
A: Venafi went to CyberArk, and then to Palo Alto Networks. *Trust Protection Platform* is now *Trust Protection Foundation*. *TLS Protect* is now *Certificate Manager, Self-Hosted*.

**Q: How do I see my version?**
A: Open the *System Status* dashboard, or ask the [API](cli-reference/index.md#check-the-servers-with-the-api).

## Configuration

**Q: How often does Venafi look for new certificates?**
A: Only when you start a job, until you set a schedule. Once a week is a good start. See [the steps](procedures/index.md#find-certificates-on-the-network).

**Q: Does Venafi renew certificates automatically?**
A: Yes, if the type is *Enrollment* or *Provisioning*. The default is 30 days before the end. Only *Provisioning* also installs it. See [the types](procedures/index.md#choose-the-management-type).

## Operations

**Q: Can I upgrade without an outage?**
A: Yes, with two or more servers behind a load balancer. See [the steps](install-upgrade/index.md#upgrade-one-server-after-another).

**Q: How do I add a CA?**
A: Add a *CA Template* in the Policy Tree. See [the steps for a Microsoft CA](procedures/index.md#add-a-microsoft-ca).

## Troubleshooting

**Q: A certificate ends soon, and nothing happens. Why?**
A: Look at the type, at *Processing Disabled*, at the red error banner, and for a missing approval. See [Common issues](../troubleshooting/common-issues/index.md#a-certificate-isnt-renewed).

**Q: A network scan takes too long. What can I do?**
A: Make several small jobs, and only scan the ports that you need. Run them at quiet times. Servers near the network can do the work, with *discovery zones*.

## Backup and Recovery

**Q: What must I back up?**
A: The database every day, its log every 15 to 30 minutes, and the **encryption key** each time it changes. See [Backup](backup-restore/index.md).

**Q: Can I get one certificate with its key, without a restore?**
A: Yes, if Venafi has the key and you have *Private Key Read*. Use **Download**. If the key was made elsewhere, Venafi doesn't have it. Then make a new certificate.

## See also

- [Operations](index.md)
- [Troubleshooting](../troubleshooting/index.md)
