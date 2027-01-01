---
description: "Dell InsightIQ FAQ: Simple or Scale, port 8000, the insightiq account, supported OneFS versions, upgrade paths and log collection, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - netapp-insightiq
  - faq
  - operations

---
# Dell InsightIQ — FAQ

<div class="kb-summary">
Answers to common Dell InsightIQ 6.4 questions from Dell's installation guide: Simple or Scale, the web interface port, the cluster account, supported OneFS versions, upgrades and log collection.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## General

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_q: "Question"
n_g: "This FAQ"
n_d: "Dell guide for\nyour version"
n_q -> n_g
n_g -> n_d
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system.

### Should I use InsightIQ Simple or Scale?

Simple is one VM from an OVA and monitors up to 10 clusters or 252 nodes. Scale runs on a Linux VM or server and monitors
up to 20 clusters or 504 nodes.

### What address do I use to sign in?

`https://<address>:8000/insightiqui/login`, as the **administrator** user created during installation.

## Clusters

### Which account does InsightIQ use on PowerScale?

The **insightiq** user, predefined in OneFS. You set its password on the cluster.

### Which OneFS versions are supported?

Dell's table shows InsightIQ 6.4.x supported with some limitations on OneFS 9.5 and 9.7 to 9.15, and not on 9.6.
Clusters with FIPS or STIG hardening aren't supported.

## Maintenance

### How do I upgrade to 6.4.0?

Directly from 6.2.0 or 6.3.0, with 40 GB free. Older versions go through 6.1.0 first. See
[Lifecycle](../lifecycle/index.md).

### How do I collect logs for Dell Support?

Run `log_collection.sh` from `/usr/share/storagemonitoring/scripts`.

## See also

- [Operations](index.md)
- [Troubleshooting](../troubleshooting/index.md)
