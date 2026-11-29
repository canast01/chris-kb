---
tags:
  - nexus-dashboard
  - faq
  - operations
description: "Common questions about Cisco Nexus Dashboard operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations section."
---
# Cisco Nexus Dashboard — Frequently Asked Questions

*Applies to: Cisco MDS / NX-OS*

<div class="kb-summary">
Common questions about Cisco Nexus Dashboard operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>
![Cisco Nexus Dashboard — Frequently Asked Questions](../../../../assets/san-cisco-nexus-dashboard-operations-faq.svg)

## General

**Q: What Nexus Dashboard version is recommended?**
A: Check Cisco's recommended releases and which versions support your hardware. As of 2026-11-29, the newest release notes on Cisco's list were for [4.3.1](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/release-notes/cisco-nexus-dashboard-release-notes-431.html). **From 4.1.1, Nexus Dashboard and its services are one product**, so you don't install or upgrade them separately.

**Q: How do I check the current Cisco Nexus Dashboard version?**
A: `acs version  # on ND CLI`

## Configuration

**Q: What is the default cluster size and when should it be changed?**
A: 3-node cluster is the minimum for production (provides HA). Scale to 5 nodes for large deployments with multiple services (NDFC + NDI + NDO) co-hosted. Single-node is for lab/evaluation only.

**Q: How do I enable Nexus Dashboard Insights (NDI) on an existing cluster?**
A: Go to Admin → Services → install NDI from Cisco App Store or upload the service image. NDI requires minimum 3 nodes and specific memory (128 GB per node recommended). Enable after NDI install under the Services hub.

## Operations

**Q: How do I upgrade the Nexus Dashboard cluster without downtime?**
A: ND supports rolling upgrades: Admin → Software Management → Upgrade. One node upgrades at a time; the cluster remains operational during the process. The upgrade completes when all nodes are on the new version.

**Q: What is the correct procedure to add a new site to Nexus Dashboard?**
A: Go to Sites → Add Site. For ACI: provide APIC IP and credentials. For DCNM/NDFC: provide NDFC IP. ND discovers the site inventory. Associate the site with NDO/NDFC/NDI services as needed.

## Troubleshooting

**Q: Nexus Dashboard shows 'Cluster Health Degraded'. What does it mean?**
A: Something in the cluster isn't healthy. Run `acs health` and `acs show nodes` as `rescue-user`, and collect support data before you restart anything. **Don't reset a node or the cluster to fix this.** Contact Cisco TAC. See the [troubleshooting guide](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html).

**Q: Nexus Dashboard UI is slow or services are unresponsive — where do I start?**
A: Check the system status in the web interface and run `acs health`. `kubectl get pods -A` lists the pods, but `kubectl` is read-only. Don't restart pods or delete data yourself: collect support data and contact Cisco TAC.

## Backup and Recovery

**Q: How often should I back up Nexus Dashboard?**
A: Weekly via Admin → System Settings → Backup & Restore. Backup includes ND cluster configuration and all service data. Store externally (remote SCP/SFTP). Back up before every upgrade.

**Q: Can I restore a single service's data without a full ND restore?**
A: Not independently for all services. NDFC allows individual fabric backup/restore. NDI data is re-synced from the fabric after restore. For full ND failure, restore from the cluster backup.

## See Also

- [Cisco Nexus Dashboard Operations](index.md)
- [Cisco Nexus Dashboard Troubleshooting](../troubleshooting/index.md)
