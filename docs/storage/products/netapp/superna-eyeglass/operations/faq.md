---
description: "Superna Eyeglass FAQ: product scope, OneFS support, port 443, failover types, readiness and appliance backups, from Superna's 2.15.1 documentation."
tags:
  - netapp-superna-eyeglass
  - faq
  - operations

---
# Superna Eyeglass — FAQ

<div class="kb-summary">
Answers to common Superna Eyeglass Disaster Recovery Edition questions from Superna's documentation: what it is, supported OneFS versions, the web interface port, failover types and backups.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## General

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_q: "Question"
n_f: "This FAQ"
n_s: "docs.superna.io"
n_q -> n_f
n_f -> n_s
```

### Is Superna Eyeglass a NetApp product?

No. Disaster Recovery Edition is Superna's product for Dell PowerScale (OneFS) with SyncIQ. Superna's NetApp offering is
a different product.

### Which OneFS versions does 2.15.1 support?

9.5.x and 9.7.x to 9.15.x. Not 9.6.x, or 9.4.x and older.

### Which port is the web interface on?

443 (HTTPS). Port 80 redirects to it.

## Failover

### Which failover type should I use?

DFS mode for SMB with DFS clients, access zone failover when SmartConnect names and SPNs must move, SyncIQ policy
failover for NFS with fewer than 30 hosts.

### How do I know I'm ready to fail over?

The DR Dashboard shows OK for the policy or zone. Superna also recommends a rehearsal and a planning checklist.

## Appliance

### How is the appliance backed up?

Daily at 2:00 am to `/opt/superna/var/backup`, kept for 7 days. Copy backups off the appliance.
