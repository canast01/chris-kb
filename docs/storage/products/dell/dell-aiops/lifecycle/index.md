---
tags:
  - dell
description: "Dell AIOps lifecycle: what Dell updates, what you update (Collector, API credentials), and decommissioning a system."
---
# Dell AIOps Lifecycle

<div class="kb-summary">
Dell AIOps lifecycle: what Dell updates, what you update (Collector, API credentials), and decommissioning a system.

*Applies to: Dell AIOps*
</div>

```d2
direction: right

platform_update_model: "Platform update model" {shape: rectangle}
customer_responsibilities: "Customer responsibilities" {shape: rectangle}
api_lifecycle: "API lifecycle" {shape: rectangle}
decommissioning_a_system: "Decommissioning a system" {shape: rectangle}

platform_update_model -> customer_responsibilities
customer_responsibilities -> api_lifecycle
api_lifecycle -> decommissioning_a_system
```

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691) and the Dell AIOps Collector
Security Configuration Guide.

## Platform update model

Dell AIOps is SaaS on Dell Private Cloud. Dell rolls out new features; there is no version for you to upgrade. To see
what's new, click the new-features icon on the top menu bar. You can also try features in the Dell AIOps Simulator
(`https://aiops.dell.com/simulator`).

## Customer responsibilities

| Activity | Who | When |
|---|---|---|
| Platform features | Dell | Dell's schedule |
| Secure connect gateway on each system | You | Keep connectivity working; follow Dell's guidance for the gateway |
| Dell AIOps Collector updates | You | When **Manage > System Updates > Collector** lists a newer version |
| New system connectivity | You | When systems are added |
| API client credentials | You | Replace before they expire (one year) |
| Roles and site access review | You | At least yearly |

## API lifecycle

The REST API is read-only and versioned; this site's checked calls use version 1.1.0 of Dell's AIOps REST API guide.
When Dell changes or retires an endpoint:

1. Find every script and integration that uses it.
2. Move them to the replacement from Dell's API reference.
3. Test against a non-production tenant or with read-only checks first.

## Decommissioning a system

1. Close or hand over any open work for the system (health issues, tickets).
2. Turn off its connection to Dell (secure connect gateway or Collector) as described in the system's own guide.
3. Dell's paper doesn't describe removing a system in the Dell AIOps UI. If it stays listed, ask Dell support.
4. Update any webhook receivers, reports and Sites and Systems filters that named it.
