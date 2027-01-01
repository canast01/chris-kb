---
description: "Pure1 integration guide: API registration, clients, VM Analytics and OpenTelemetry."
tags:
  - pure
---
# Pure1 — Integration Guide

<div class="kb-summary">
Connecting tools to Pure1: register an application and key pair for the REST API, use Everpure's Python client or Postman collection, add the VM Analytics collector for vCenter, and use OpenTelemetry or Workflow Orchestration for monitoring and automation.

*Applies to: Everpure (formerly Pure Storage) Pure1 Manage, SaaS (public REST API 1.x, documented through 1.7)*
</div>

## Steps

<!-- b1-p1 -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com), the Everpure Certified Pure1 Professional exam objectives, the official Pure1 REST API 1.7 specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)) and Everpure's Python client ([py-pure-client](https://github.com/PureStorage-OpenConnect/py-pure-client)). Pure1 Manage screens change often; check the in-product help for your view. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_k: "Key pair"
n_r: "API Registration"
n_c: "Python client,\nPostman"
n_k -> n_r
n_r -> n_c
```

## Steps

1. Create a key pair and register the public key in Pure1 Manage (API Registration) ([Initial Setup](../deploy/index.md)).
2. Install the client: `pip3 install py-pure-client`.
3. Test with a read call ([Scripts](../scripts/index.md)).

## VM Analytics Collector

| Requirement ([Everpure](https://support.everpuredata.com/r/release-notes-for-vmware-solutions/pure1-vm-analytics-collector-version-300)) |
|---|
| Runs on the Everpure VMware appliance; phone home enabled |
| vCenter address and a read-only account |
| VMFS, vVols, vSAN and NFS datastores; VMware Tools in VMs for VM capacity |
