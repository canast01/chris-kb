---
tags:
  - operations
  - san
---
# Cisco Nexus Dashboard — Operations CLI Reference

*Applies to: Cisco MDS / NX-OS*
![Cisco Nexus Dashboard — Operations CLI Reference](../../../../assets/san-cisco-nexus-dashboard-operations-cli-reference.svg)

Log in to a node as `rescue-user`, then run:

```bash
acs health
acs show cluster
acs show nodes
acs version
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

!!! danger "Don't reset a cluster that isn't healthy"
    `acs reboot clean` **erases all Nexus Dashboard data on the node**, and
    `acs reboot factory-reset` resets the node. Don't use either to fix an unhealthy
    cluster: you could permanently lose data. Contact Cisco TAC instead. On a
    single-node cluster, `acs reboot clean` can also break the cluster (CSCwt42224).

!!! danger "Before an upgrade"
    - Read the target version's release notes, and check your path in Cisco's
      [deployment guide](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/deployment/43x/cisco-nexus-dashboard-deployment-guide-43x.html). Don't assume you can upgrade directly from 3.x.
    - Make sure `acs health` shows no problems. If it does, stop and contact Cisco TAC.
    - Back up first, but **a backup can only be restored to the same version**. It can't
      undo an upgrade.

Upgrade from the web interface. See [Managing Your System Software](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/managing-your-system-software.html).

Use the Nexus Dashboard web interface for this. For the steps, see [System Settings](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/working-with-system-settings.html). The `acs` commands we listed here aren't in Cisco's [troubleshooting guide](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html).

As `rescue-user`, you can use **read-only** `kubectl` commands. Pod names and namespaces can differ between versions, so list them first:

```bash
kubectl get pods -A
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

Log in to a node as `rescue-user`, then run:

```bash
acs techsupport collect
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

Collect this **before** you restart anything. It can contain sensitive information, so only share it through your Cisco support case.

The old API examples here turned off certificate checks while sending a password, and some used addresses for the separate services in 3.x. **From 4.1.1, those services are part of one product.** Use the [API reference](https://developer.cisco.com/docs/nexus-dashboard/latest/) for your exact version. Keep certificate checks on, and treat a missing field as an error, not as zero.

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Nexus Dashboard — Procedures](../procedures/)
- [Nexus Dashboard — Scripts](../scripts/)
- [Nexus Dashboard — Health Checks](../health-checks/)
