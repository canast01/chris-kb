---
title: SRM (VMware Platform)
tags:
  - srm
  - vmware
description: "Site Recovery Manager knowledge base — architecture, operations, deploy, CLI references, security, and troubleshooting."
---

# SRM (VMware Platform)

<div class="kb-summary">
Site Recovery Manager (SRM) starts your virtual machines at a second site, in the right order, after a disaster.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

![SRM Capabilities Overview](../../../../assets/srm-capabilities-overview.svg)

![SRM Stack Position](../../../../assets/srm-stack-overview.svg)

## Set Up SRM Safely

This is a summary. Use the [deploy page](deploy/index.md) and Broadcom's guide for your
version for the full steps.

1. Check that your versions work together, and check replication at both sites. Get the
   ports from the [ports page](architecture/ports.md).
2. Deploy and register SRM at each site, then pair the sites. **Check the certificate
   before you accept it.**
3. Set up inventory mappings and placeholder datastores. Use a test network that can't
   reach production.
4. Create the protection groups, and check that replication is healthy.
5. Create the recovery plans, and review **every custom step**.
6. Follow the [safe test steps](operations/procedures.md#safe-recovery-test). **A test can
   still change production** through custom steps.


<div class="kb-grid kb-grid-3">

<a class="kb-card" href="architecture/">
  <strong>Architecture</strong>
  <span>How it works, integrations, and design standards.</span>
</a>

<a class="kb-card" href="deploy/">
  <strong>Deploy</strong>
  <span>Phase-by-phase deployment from SRM appliance install through site pairing, protection groups, and recovery plan testing.</span>
</a>

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>CLI reference, health checks, procedures, lifecycle, backup, and scripts.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Security</strong>
  <span>Authentication, access control, encryption, and hardening.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>Common issues, diagnostics, and escalation.</span>
</a>

</div>
