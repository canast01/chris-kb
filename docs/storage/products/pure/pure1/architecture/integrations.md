---
tags:
  - architecture
  - pure
description: "Connect tools to Pure1: the REST API with a key pair, the Python client, Postman, VM Analytics for vCenter, OpenTelemetry and Workflow Orchestration."
---
# Pure1 — Integrations

<div class="kb-summary">
Connect other tools to Pure1.

*Applies to: Everpure (formerly Pure Storage) Pure1 Manage, REST API 1.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "Pure1"
a: "REST API: scripts,\nPostman"
o: "OpenTelemetry:\nlog systems"
w: "Workflow\nOrchestration"
v: "VM Analytics\ncollector"
v -> p: "data in"
p -> a
p -> o
p -> w
```
## What You Can Connect

| What | Good for |
|---|---|
| REST API 1.x | reports and dashboards. You sign in with a key, not a password |
| Python | the package `py-pure-client`, module `pypureclient.pure1` |
| Postman | try calls. [Setup guide](https://support.everpuredata.com/r/pure1-manage-rest-api/pure1-rest-api-postman-collection-setup-guide) |
| VM Analytics | see which VM uses an array |
| OpenTelemetry | send data to monitoring and log systems |
| Workflow Orchestration | automate tasks that come back |

## Connect with the REST API

1. Make a key pair. Register the **public** key in Pure1 under *API Registration*: [Setup](../deploy/index.md)
2. Install the client: `pip3 install py-pure-client`
3. Test it with a call that only reads: [Scripts](../scripts/index.md)

Each tool gets its **own** application. Then you can switch off one without the others.

## VM Analytics Collector

It runs on the Everpure VMware appliance, and needs:

- phone home switched on
- the address of vCenter, and a **read-only** account
- VMware Tools in the VMs, to see their capacity

It works with VMFS, vVols, vSAN and NFS datastores. [Everpure's list](https://support.everpuredata.com/r/release-notes-for-vmware-solutions/pure1-vm-analytics-collector-version-300)

## Verify

- Each tool signs in with its own key, and shows new data

Sources: [Everpure documentation](https://support.everpuredata.com), [Pure1 REST API 1.7](https://github.com/PureStorage-OpenConnect/swagger), [Python client](https://github.com/PureStorage-OpenConnect/py-pure-client).

## See also

- [How It Works](how-it-works.md)
- [Design Standards](design-standards.md)
