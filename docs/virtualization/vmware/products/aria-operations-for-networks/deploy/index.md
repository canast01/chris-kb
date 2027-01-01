---
description: "Deploying Aria Operations for Networks 6.14: platform OVA, setup command, licence activation, shared secret and collector OVA, from Broadcom's documentation."
tags:
  - aria-networks
  - deployment
  - vmware
search:
  boost: 1.5

---
# Aria Operations for Networks — Deploy

<div class="kb-summary">
Deploying Aria Operations for Networks 6.14 following Broadcom's guide: deploy the platform OVA, run setup on its console, activate the licence and set the admin@local password in the web UI, then generate a shared secret and deploy a collector OVA with it.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

- Pick brick sizes ([Design Standards](../architecture/design-standards.md)); reserve 100% CPU and RAM.
- Static IPs, DNS, NTP (or secure NTP) and, if needed, a web proxy for each VM.
- A licence key from the Broadcom Support portal.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Platform OVA"
n_b: "setup on console"
n_c: "Activate licence,\nadmin@local password"
n_d: "Shared secret"
n_e: "Collector OVA"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Platform

1. In the vSphere Client, **Deploy OVF Template**, choose the deployment configuration (brick size) and thin
   provisioning.
2. Start the VM, open its console, log in with the credentials shown and run `setup`.
3. Set the support user password and change the `consoleuser` password, then enter network, NTP and optional web
   proxy settings. Setup verifies the services.
4. Open `https://<platform-ip>`, enter and validate the licence key, set the `admin@local` password and click
   **Activate**.

## Collector

1. In the UI, **Settings > Infrastructure and Support > Overview and Updates > Add Collector VM**, and copy the
   shared secret.
2. Deploy the collector OVA and paste the shared secret during its setup.
3. Add data sources and assign them to the collector.

## Verify

- `show-service-status` on each VM reports services running, and the collector shows as paired

---

## See also

- [Aria Operations for Networks — How It Works](../architecture/how-it-works/)
- [vRNI Health Checks](../operations/health-checks/)
- [vRNI Common Issues](../troubleshooting/common-issues/)
