---
tags:
  - dell
  - operations
description: "Install & Upgrade reference covering Software Version Matrix, Upgrade Paths, Refresh Planning, EOL Tracking."
---
# PowerMax — Install & Upgrade

<div class="kb-summary">
Install & Upgrade reference covering Software Version Matrix, Upgrade Paths, Refresh Planning, EOL Tracking.

*Applies to: PowerMax 2500 / 8500*
</div>
![PowerMax — Install & Upgrade](../../../../../assets/storage-dell-powermax-operations-install-upgrade.svg)

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Software Version Matrix

| PowerMaxOS | Released | Solutions Enabler | Unisphere for PowerMax |
|---|---|---|---|
| 10.5 | November 2026 | 10.5 | 10.5 |
| 10.4 | April 2026 | 10.4 | 10.4 |
| 10.3 | October 2025 | 10.3 | 10.3 |
| 10.2 | October 2024 | 10.2 | 10.2 |
| 10.1 | October 2023 | 10.1 | 10.1 |
| 10.0 | July 2022 | 10.0 | 10.0 |
| 5978 | — | check Dell's support matrix | check Dell's support matrix |

PowerMaxOS 10 runs on PowerMax 2500 and 8500. PowerMaxOS 5978 is the separate release line for PowerMax 2000 and 8000.
Solutions Enabler's version must match the PowerMaxOS version (for example 10.2 with 10.2), per Dell KB 000297022.
Source: [Dell PowerMax Info Hub (KB 000189115)](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos).

Always confirm the compatibility matrix in the Dell Simple Support Matrix before upgrading SE or Unisphere independently of PowerMaxOS.

## Upgrade Paths

- **Within a major release** (e.g., 5978.x → 5978.y): apply microcode patches via Unisphere → System → Upgrade. Non-disruptive rolling push across directors.
- **Major release upgrade** (for example 10.2 → 10.3): requires pre-upgrade validation report from Dell Support. Solutions Enabler and Unisphere must be upgraded to the target-compatible version **before** the array microcode upgrade.
- **Downgrade**: PowerMaxOS does not support in-place downgrades. Rolling back requires Dell Support engagement and a service restoration procedure.

```d2
direction: down

c: "Does the support matrix\nallow the versions?" {shape: diamond}
fx: "Choose versions\nthat work together" {shape: rectangle}
h: "Is the array healthy?\nSRDF, drives, paths" {shape: diamond}
fh: "Fix the problems first" {shape: rectangle}
d: "Pre-upgrade check\nreviewed by Dell Support" {shape: rectangle}
s: "Upgrade Solutions Enabler\nthen Unisphere" {shape: rectangle}
a: "Upgrade PowerMaxOS" {shape: rectangle}
p: "SRDF, SnapVX and\nhost I/O all good?" {shape: diamond}
z: "Upgrade complete" {shape: rectangle}
x: "Stop and call Dell Support" {shape: rectangle}

c -> fx: "No"
fx -> c
c -> h: "Yes"
h -> fh: "No"
fh -> h
h -> d: "Yes"
d -> s
s -> a
a -> p
p -> z: "Yes"
p -> x: "No"
```

Upgrade sequence for a major release:

1. Upgrade Solutions Enabler on all management hosts.
2. Upgrade Unisphere for PowerMax vApp.
3. Run the Dell pre-upgrade health check script and submit the output to Dell Support.
4. Apply the PowerMaxOS upgrade via Unisphere; monitor director-by-director roll.
5. Post-upgrade: validate SRDF pairs, SnapVX sessions, and host I/O on all masking views.

## Refresh Planning

| Trigger | Action |
|---|---|
| Array approaching 80% raw capacity | Evaluate drive expansion (add NVMe shelves) or add an additional engine |
| PowerMaxOS release approaching EOS | Begin upgrade project; target minimum N-1 from current GA |
| Model end-of-life announced | Initiate data migration project to next-generation platform 18–24 months in advance |
| SLO response time consistently degraded | Review FAST VP tier placement; consider capacity expansion or workload redistribution |
| SRDF replication bandwidth saturated | Evaluate ICL bandwidth upgrade or shift to SRDF/A to reduce synchronous write overhead |

Technology refresh timeline:
- PowerMax hardware typically has a 5–7 year lifecycle before end of extended support.
- Dell publishes end-of-service-life (EOSL) notices 12–18 months in advance.
- Plan data migration using SRDF migration or EMC Storage Analytics export; avoid last-minute forced migrations.

## EOL Tracking

The end-of-life dates that were here weren't from a Dell source. Check end-of-life dates for your model and software on Dell's support site, or ask your Dell account team.

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Powermax — Procedures](../procedures/)
- [Powermax — Health Checks](../health-checks/)
- [Powermax — Deploy](../../deploy/)
