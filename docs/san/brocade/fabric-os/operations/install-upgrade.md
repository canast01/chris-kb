---
tags:
  - operations
  - san
description: "FabricOS install and upgrade: firmwaredownload from SCP/FTP, firmware commit procedure, HA failover test, and downgrade rollback steps."
---
# FabricOS — Install & Upgrade

<div class="kb-summary">
FabricOS install and upgrade: `firmwaredownload` from SCP/FTP, firmware commit procedure, HA failover test, and downgrade rollback steps.

*Applies to: Brocade FOS 9.x*
</div>

---

## Before you begin

- **Access:** the `user` role is enough to look. Changes need `admin`, or `zoneadmin` for zoning only
- **Timing:** some steps can interrupt service or change data. Read each one to the end, check what it affects, and use an approved window for changes
- **Not at the same time:** no upgrade or data move is running on the same systems
- **Notes:** save what you see before and after

---

## Firmware Upgrade Sequence (HA Director)

```mermaid
sequenceDiagram
    participant Admin
    participant StandbyCp as Standby CP
    participant ActiveCp as Active CP
    participant Fabric

    Admin->>Admin: Pre-checks: configupload, porterrshow, fabricshow
    Admin->>StandbyCp: firmwaredownload (default mode, not -s)
    StandbyCp->>StandbyCp: Download and install firmware
    StandbyCp-->>Admin: firmwaredownloadstatus — complete
    Note over StandbyCp,ActiveCp: CP failover — non-disruptive to fabric I/O
    StandbyCp->>ActiveCp: haFailover (CP switchover)
    ActiveCp-->>StandbyCp: Old active CP becomes standby
    StandbyCp->>StandbyCp: Install firmware on former active CP
    StandbyCp-->>Admin: firmwaredownloadstatus — complete
    Admin->>Admin: version — confirm both CPs on new FOS
    Admin->>Fabric: switchshow, fabricshow — verify fabric intact
```

3. Connect ISL cables to the edge ports of the core switch.
4. Verify the new switch joins the fabric:

```bash
fabricshow     # New switch should appear
topologyshow   # ISL path visible
```

5. Configure trunk groups on the ISL ports:
```bash
# Verify trunking formed automatically (requires same speed on both ends)
trunkshow
```

6. Update CMDB and SAN design register with the new domain ID and port map.

---

## Switch Replacement

When replacing a failed switch with an identical model:

1. Collect the config backup from the original switch (if available) or restore from the latest `configupload` backup.
2. Apply the same static domain ID on the new switch before connecting to the fabric.
3. Restore configuration: `configdownload`
4. Connect to the fabric and verify all devices re-login:

```bash
nsshow    # All devices logged in
cfgshow   # Zone database present and correct
```

5. Activate the zone set if it was not restored automatically:
```bash
cfgenable <zoneset-name>
```

---

## Firmware

### Firmware Commands

```bash
# Current firmware
version
firmwareShow

# Firmware upgrade
firmwareDownload -s <server_ip> -p <path/firmware.bin>
firmwareDownloadStatus

# Boot check
haShow          # Check HA / CP status
haFailover      # Force CP failover
```

### Firmware Standards

- All switches in a fabric must run the same Fabric OS version (FOS)
- New FOS versions applied to Fabric B first, validated, then Fabric A
- Minimum: stay within 1 major FOS version of Broadcom's current release
- Check FOS EOL: [support.broadcom.com](https://support.broadcom.com) → Product Lifecycle

---

## Verify

- `switchshow` and `fabricshow` show the same ports and switches as before, plus your change
- The numbers in `porterrshow` no longer go up
- `mapsdb --show` shows no new problem

---

## See also

- [Fabric Os — Procedures](../procedures/)
- [Fabric Os — Health Checks](../health-checks/)
- [Fabric Os — Deploy](../../deploy/)
