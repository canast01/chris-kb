---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Diagnosing Dell VPLEX problems with read-only VPlexcli commands: triage, distributed devices, directors, WAN, storage views, back-end paths, logs and collect-diagnostics, from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — Diagnostics

<div class="kb-summary">
How to diagnose Dell VPLEX problems with read-only commands from Dell's GeoSynchrony 6.2 SP2 CLI guide: start with health-check and cluster status, then look at distributed devices, directors, the WAN link, storage views and back-end paths, and collect diagnostics only when Dell Support asks.

*Applies to: VPLEX VS2 / VS6*
</div>

![Dell VPLEX — Diagnostics](../../../../../assets/storage-dell-vplex-troubleshooting-diagnostics.svg)

## Before you begin

Commands come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). They
weren't run on a real system. Everything in Steps 1 to 6 only shows information. Run commands at the `VPlexcli:/>`
prompt; see [CLI Reference](../operations/cli-reference.md).

- **Scope first:** is it one host, one volume, one cluster, or the link between clusters?
- **Don't fix while diagnosing:** don't detach, destroy, expel or choose a winner until you know the cause. See
  [Procedures](../operations/procedures.md) for the link-outage recovery.

## Step 1 — Initial Triage

```text
VPlexcli:/> health-check
VPlexcli:/> cluster status
VPlexcli:/> validate-system-configuration
VPlexcli:/> rebuild status
```

In `cluster status`, read **health-indications** for any health state other than **ok**, and the operational status:
**cluster departure** (clusters can't talk; commands for distributed storage are refused), **suspended exports**
(some I/O is suspended, possibly waiting for you to confirm a resume), **degraded**, **expelled**, or
**transitioning** (recovering from an earlier incident).

## Step 2 — Distributed Devices and Consistency Groups (Metro)

```text
VPlexcli:/> ds summary
VPlexcli:/> ll /distributed-storage/distributed-devices
VPlexcli:/> consistency-group summary
VPlexcli:/> ll /clusters/cluster-1/consistency-groups
VPlexcli:/> rebuild status --show-storage-volumes
```

- A **rebuild** after a link outage is normal. `rebuild status` shows progress as rebuilt/total (percent).
- A group that is **suspended** with **cluster-departure** has stopped I/O because the clusters can't communicate.
- **requires-resume-at-loser** means the link has healed and the losing cluster is waiting. The recovery is in
  [Procedures](../operations/procedures.md#metro-inter-cluster-link-outage).

## Step 3 — Directors

```text
VPlexcli:/> ll /engines/*/directors
VPlexcli:/> director uptime
VPlexcli:/> director ping -i <ip-address> -n <director>
VPlexcli:/> version -a
```

Look for missing directors, recent restarts, and directors that disagree on version.

## Step 4 — WAN Link (Metro)

```text
VPlexcli:/> connectivity validate-wan-com
VPlexcli:/> vpn status
VPlexcli:/> ll /cluster-witness
```

`cluster status` also reports **local-com**: **warning** (some links have unexpected connectivity), **error** (some
connectivity missing) or **fail** (all connectivity missing).

## Step 5 — Storage Views and Host Paths

```text
VPlexcli:/> export storage-view summary
VPlexcli:/> export storage-view checkconfig
VPlexcli:/> export initiator-port show-logins *
VPlexcli:/> export storage-view find-unmapped-volumes
```

`checkconfig` finds volumes exported more than once, views with only one port, and disabled views. `show-logins`
shows which VPLEX ports each host initiator is logged in to. Then check multipathing on the host itself.

## Step 6 — Back-End Paths

```text
VPlexcli:/> connectivity validate-be -d
VPlexcli:/> storage-volume summary
VPlexcli:/> storage-volume list-banished
```

Dell's guide says each storage volume should be reachable from each director through 2 or more VPLEX back-end ports
and 2 or more array target ports, with 2 or more paths (ITLs).

## Logs

The guide refers to these locations on the management server:

| Location | Contents |
|---|---|
| `/var/log/VPlex/cli/` | VPlexcli logs, including `events.log` |
| `/var/log/VPlex/cli/reports/` | Reports such as capacity reports |
| `/diag/collect-diagnostics-out` | Output of `collect-diagnostics` |

## Step 7 — Diagnostics for Dell Support

Run `collect-diagnostics` **only when Dell Support asks**. It collects logs, cores and configuration from the
management server and directors, and writes two files to `/diag/collect-diagnostics-out`: a base file and a larger
**extended** file (heap dump, trace dump, core files). Dell's guide recommends sending the base file first. Send
them only through your Dell case, and check them for secrets before you share anything else.

## Verify resolution

- `health-check` shows no errors and `cluster status` shows **ok**
- `rebuild status` shows no active rebuilds, or only expected ones finishing
- `consistency-group summary` shows no suspended groups
- Hosts have all their paths back

---

## See also

- [VPLEX — Common Issues](../common-issues/)
- [VPLEX — Escalation](../escalation/)
- [VPLEX — Health Checks](../../operations/health-checks/)
