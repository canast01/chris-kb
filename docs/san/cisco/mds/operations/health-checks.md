---
tags:
  - san
  - operations
description: "A daily, weekly and monthly routine for Cisco MDS switches, with commands that only read and the results you want to see."
---
# Cisco MDS — Health Checks

<div class="kb-summary">
What to check each day, week and month.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: right
d: "Daily:\nports, logins,\nlog, hardware"
w: "Weekly:\nerrors, waiting,\nbackup"
m: "Monthly:\nversion, zones,\naccounts"
d -> w -> m
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.

## Before you begin

- **Access:** a login with the `network-operator` role is enough
- **Changes:** nothing here changes a setting
- **Names:** replace anything in `<angle_brackets>`, and the example VSANs, ports and names, with your own

## Run This Routine

On every switch, in **both** fabrics:

```text
show clock
show module
show environment
show system resources
show interface brief
show flogi database
show fcdomain domain-list
show zoneset active
show logging last 100
```

| Check | Good |
|---|---|
| Modules | `ok`, `active` or `ha-standby` |
| Power, fans, temperature | All `ok` |
| CPU | Not high for a long time |
| Ports | The ones that should be up are `up` or `trunking` |
| Logins | The same number as yesterday, unless something changed |
| Domains | Every switch is there, with one principal in each VSAN |
| Zoneset | The right name is active in each VSAN |
| Log | No new errors |

The [health check script](scripts.md#check-the-switch) does part of this for you. Run it on your server, not on the switch:

```bash
MDS_HOST=<ip> MDS_USER=<user> EXPECTED_UP="fc1/1 fc1/2" bash mds_fabric_health.sh
```

`EXPECTED_UP` lists the ports that should be up. `0` is good, `2` is a problem, and `3` means that it couldn't check.

## Each Week

```text
show interface counters brief
show interface fc1/1 counters
show logging onboard error-stats
show logging onboard txwait
show port-channel summary
show running-config diff
```

- **CRC errors or invalid words that grow:** a bad cable, SFP or patch panel
- **TxWait that grows:** a slow device. See [Storage Is Slow](../troubleshooting/common-issues.md#storage-is-slow)
- **Port channels:** no member is down
- **`show running-config diff`:** should be empty. If not, someone didn't save their change
- **Backup:** open the newest one, and check its date

Counters show totals since they were last cleared. **Compare two readings.** The [error script](scripts.md#find-growing-errors) does that.

## Each Month

- [ ] **Version:** read [Release Notes](../release-notes.md) and [Cisco's advisories](https://sec.cloudapps.cisco.com/security/center/publicationListing.x)
- [ ] **Zones:** `show zone analysis active vsan 10` counts members that aren't logged in (unresolved). In `show zoneset active`, they have no `*`
- [ ] **Accounts:** `show user-account`. Remove people who left
- [ ] **Changes:** `show accounting log`. Do you know every change?
- [ ] **Time:** `show ntp peer-status`
- [ ] **SFPs:** `show interface transceiver details`. Look for low power
- [ ] **Licenses:** `show license`
- [ ] **Support:** is any switch near its [end of support](../release-notes.md#end-of-support)?

Cisco describes an [automatic check](https://www.cisco.com/c/en/us/support/docs/instructions-guides/220564-perform-mds-health-and-configuration-che.html) that reads a support file. It covers versions, SFPs, load and more.

## Let the Switch Warn You

The **port monitor** watches the counters all the time. See which policy is active:

```text
show port-monitor active
```

The default policy only sends alerts. It doesn't shut down ports. Test a policy that does on a switch without production traffic. More: [Interfaces](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/interfaces/cisco-mds-9000-nx-os-interfaces-configuration-guide-9x/configuring_interfaces.html) and [Monitoring and alerting](https://www.cisco.com/c/en/us/td/docs/dcn/whitepapers/monitoring-and-alerting-in-san-fabric-with-mds9000-and-ndfc.html).

## Verify

- You have results from every switch in both fabrics
- Each problem has a ticket and an owner
- A test message still arrives on the log server

## See also

- [Scripts](scripts.md)
- [Diagnostics](../troubleshooting/diagnostics.md)
- [Common Issues](../troubleshooting/common-issues.md)
