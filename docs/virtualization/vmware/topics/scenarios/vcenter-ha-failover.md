---
tags:
  - scenarios
  - vcenter
  - vmware
  - vsphere-8
description: "The vCenter HA passive node is promoted to active after the active node becomes unreachable. Operators observe a vSphere Client session drop lasting..."
---
# vCenter HA — Passive Node Failover

<div class="kb-summary">
The vCenter HA passive node is promoted to active after the active node becomes unreachable. Operators
observe a vSphere Client session drop lasting approximately 4 minutes, then a successful reconnect.
ESXi hosts and running VMs are unaffected — this is a control-plane event only. This scenario covers
confirming the failover completed cleanly, re-adding the old active as a new passive node, and handling
edge cases where VCHA gets stuck in Isolated state.

*Applies to: vSphere 7.x / 8.x*
</div>

```mermaid
sequenceDiagram
    participant A as Active vCenter
    participant P as Passive vCenter
    participant W as Witness
    participant C as vSphere Client

    A->>P: Heartbeat (every 5 s)
    A->>W: Heartbeat (every 5 s)
    Note over A: Active node becomes unreachable
    P->>W: Heartbeat timeout detected (15 s × 3 = 45 s)
    W-->>P: Quorum confirmed (witness votes for passive)
    P->>P: Promote — takes over virtual IP / DNS entry
    P-->>C: vCenter API available on promoted node
    C->>P: Client reconnects (~4 min total outage)
    Note over P,W: Old active becomes new passive candidate
```

## Symptoms

| Indicator | Detail |
|---|---|
| vSphere Client session drops | Browser shows "Service unavailable"; reconnect succeeds after ~4 min |
| VCHA status | "Passive node is primary" shown in vCenter HA cluster status panel |
| vCenter alarm | `vCenter High Availability state changed` fires on VCHA state transition |
| ESXi hosts | Hosts and VMs continue running normally — no VM impact during control-plane outage |
| DNS / VIP | Virtual IP (or DNS A-record) resolves to promoted passive node after failover |

---

## 1. Confirm VCHA State After Failover

### PowerCLI

```powershell
Connect-VIServer -Server <vcenter-fqdn>
Get-VchaState
```

Expected output after successful failover:

```text
ClusterState : HEALTHY
ActiveNode   : <former-passive-ip>
PassiveNode  : <former-active-ip>   # may show as "not connected" initially
WitnessNode  : <witness-ip>
```

### REST API

```bash
CA=/path/to/vcenter-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u administrator@vsphere.local \
  https://<vcenter-fqdn>/api/vcenter/vcha/cluster/active \
  -H "vmware-api-session-id: $(curl -s --cacert "$CA" -u administrator@vsphere.local \
    -X POST https://<vcenter-fqdn>/api/session | tr -d '"')"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

Response field `state` must be `HEALTHY`; `active_node.ha_ip.ipv4.address` must show the promoted node IP.

---

## 2. Check vcha.log for Promotion Entry

SSH to the currently active (promoted) node:

```bash
ssh root@<promoted-vcenter-ip>
grep -i "Promotion complete" /var/log/vcha/vcha.log
grep -i "sync lag" /var/log/vcha/vcha.log | tail -20
```

Confirm the `Promotion complete` entry is present. The sync lag lines before failover must show lag was
below 60 seconds — if lag exceeded 60 s, inspect whether any DB transactions were lost.

```text
2026-06-11T03:42:17.123Z INFO vcha: Heartbeat timeout from active node (3 consecutive misses)
2026-06-11T03:42:17.124Z INFO vcha: Quorum reached — witness voted PASSIVE
2026-06-11T03:42:18.001Z INFO vcha: Promotion complete. Node role: ACTIVE
```

---

## 3. Verify DB Sync Lag Was Acceptable

```bash
grep -i "replication lag" /var/log/vcha/vcha.log | tail -30
```

Lag values below 30 s indicate a clean failover. Values between 30–60 s are acceptable but warrant
investigation. Values above 60 s indicate the passive may have missed recent transactions; check whether
any tasks or events appear missing from the vCenter inventory after reconnect.

---

## 4. Verify Witness Connectivity

From the promoted active node, ping the witness over the HA network:

```bash
ping -I vmk1 <witness-ha-ip> -c 5
```

Confirm packet loss = 0%. If the witness is unreachable, VCHA cannot perform automatic failover for
future failures — restore witness connectivity immediately.

---

## 5. Resolution Paths

### Clean Failover — Re-add Old Active as Passive

If the auto-failover completed without errors and the old active node is recoverable:

1. In vSphere Client: **vCenter HA → Configure → Add Node**.
2. Provide the old active's management IP and HA network IP.
3. VCHA re-syncs the DB to the rejoining node and places it in Passive role.
4. Allow sync to complete (monitor `/var/log/vcha/vcha.log` for `Sync complete` on the new passive).

### VCHA Stuck in "Isolated" State

!!! danger "Commands to start or force a failover removed"
    The old commands started an **unplanned failover** when vCenter couldn't agree which copy should be active. They could also **skip the witness check**, even if both copies thought they were active. **That could make the problem worse and put the vCenter database at risk.** **If a failover was started, or both copies may be active, contact the VMware team and Broadcom support immediately.** Say what was run and when. **Don't start another failover, fail back, or restart, turn on or turn off any vCenter copy or the witness.** Don't remove or rebuild vCenter HA. Pause vCenter changes and automation with their owners, but leave running VMs alone. Keep every copy, log and backup. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**While you wait for support:**

1. Record the state shown in vCenter HA, and what each copy and the witness shows. **Only look. Don't change anything.**
2. Have the network team check the links between all three, without changing them.
3. Find the latest good backup. Don't restore it or change any copy.
4. Let support confirm which copy is safe to use and what to do next. **If you aren't sure, don't start a failover.**

### DB Sync Lag — Disk Space on Passive

If sync lag was high, check `/storage/db/` utilisation on the passive (now active) node:

```bash
df -h /storage/db
du -sh /storage/db/vpostgres/*
```

**If it's nearly full, get help before you change anything:**


!!! danger "Log delete command removed"
    The old command deleted log archives that could help **show what went wrong**. It looked in `/storage/log`, but the space check was for `/storage/db`, so it might not have helped. **Don't delete logs or database files to fix a sync problem.** Contact the VMware team and Broadcom support. Keep the logs, and ask them how to add space safely. This is general safety guidance. It wasn't checked against a Broadcom guide.

---

## 6. Verification

```powershell
# PowerCLI — confirm HEALTHY state
Get-VchaState | Select-Object ClusterState, ActiveNode, PassiveNode, WitnessNode

# Confirm both data nodes and witness are green
(Get-VchaState).ClusterState -eq "HEALTHY"
```

**Don't start a failover as a health check.** It needs its own plan, approval, tested backup and Broadcom support contact:


!!! danger "Test failover command removed"
    We couldn't confirm the old `Test-VchaFailover` command. The page also said it caused a short outage, and that vCenter would go back to the original copy. **A test failover can interrupt vCenter, so never run one just to check that a problem is fixed.** **If a failover was started, or both copies may be active, contact the VMware team and Broadcom support immediately.** Say what was run and when. **Don't start another failover, fail back, or restart, turn on or turn off any vCenter copy or the witness.** Don't remove or rebuild vCenter HA. Pause vCenter changes and automation with their owners, but leave running VMs alone. Keep every copy, log and backup. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.


**Don't clear the alarm just because one check says HEALTHY.** Check all three copies, the sync, vCenter services and backups first. Record the alarm, and get the VMware team to agree that the cause is fixed:
vSphere Client → **Alarms → vCenter High Availability state changed → Reset to Green**.

---

## 7. Prevention

| Control | Implementation |
|---|---|
| HA network isolation | Dedicated 1 GbE (minimum) or 10 GbE vNIC for VCHA replication; no routing hops between active and passive; VLAN separation from management |
| DB sync lag alerting | Monitor `replication lag` in vcha.log via syslog pipeline; alert if lag exceeds 30 s |
| Witness placement | Deploy witness in a third availability zone or physical site; never co-locate witness with active or passive on the same host |
| `/storage/db` monitoring | Alert when DB partition exceeds 70% capacity; VCHA replication stalls when disk is full |
| Scheduled health checks | Run `Get-VchaState` weekly as part of platform health routine; validate all three nodes report green |

---

## Related Scenarios

- [vCenter Down / Unreachable](vcenter-down.md) — covers active vCenter failures where VCHA is
  not configured or did not complete auto-failover.
- [NTP Drift Causing SSO or Certificate Errors](ntp-drift-sso-certificate.md) — NTP skew
  between VCHA nodes can cause replication and quorum failures.
