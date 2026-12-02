---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
---
# RecoverPoint — Common Issues

*Applies to: Dell EMC Storage*
![RecoverPoint — Common Issues](../../../../../assets/storage-dell-recoverpoint-troubleshooting-common-issues.svg)

```bash
ssh <rpa-cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"
get_group_state group=<CG-name>
get_groups
get_system_status
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Connection refused on port 22` | Verify the RPA hostname/IP is reachable and SSH service is running with `ping` and check firewall rules. |
```bash
ssh <rpa-cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"
get_group_state group=<CG-name>
get_group_statistics group=<CG-name>
```

```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: CG '<CG-name>' not found or inaccessible` | Replace `<CG-name>` with the actual consistency group name and verify you have sufficient permissions to query it. |
    | `Connection refused: Unable to reach appliance at <IP>` | Verify the RecoverPoint appliance is running and network connectivity exists from your management host to the appliance management interface. |
To test a copy or recover production, use Unisphere for RecoverPoint (classic) or the vSphere plugin (RP4VMs). The
image-access commands that were here aren't in Dell's guides.

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
diagnostic_flow: "Diagnostic Flow" {shape: rectangle}
verify_resolution: "Verify resolution" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> diagnostic_flow: investigate
symptom -> verify_resolution: investigate
diagnostic_flow -> resolution
verify_resolution -> resolution
```

## Diagnostic Flow

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

---

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable

---

## See also

- [Recoverpoint — Diagnostics](../diagnostics/)
- [Recoverpoint — Escalation](../escalation/)
- [Recoverpoint — Health Checks](../../operations/health-checks/)
