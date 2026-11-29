---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Find out if an APEX storage problem is on the host, the network, the support gateway or the storage system."
---
# APEX Storage as a Service — Diagnostics

<div class="kb-summary">
Find out if an APEX storage problem is on the host, the network, the support gateway or the storage system.

*Applies to: Dell APEX Storage-as-a-Service (block storage)*
</div>
![APEX Storage as a Service — Diagnostics](../../../../../assets/storage-dell-apex-storage-as-a-service-troubleshooting-diagn.svg)

!!! warning "Check who does each task"
    Dell publishes separate guides for **customer-managed** and **Dell-managed**
    deployments. Use the guide for your deployment, and ask Dell to confirm any task
    that isn't clear: [customer-managed block storage](https://www.dell.com/support/manuals/en-us/apex-data-storage-service/roles_response_cust_mgmd_adss_pub/block-storage-activities?guid=guid-657a6276-bae2-4a82-8f73-4f2f9c2f7051&lang=en-us) or
    [Dell-managed system management](https://www.dell.com/support/manuals/en-in/apex-data-storage-service/roles_responsibilities_adss_colo_onprem_pub/system-management-activities?guid=guid-232c6c9c-5697-4e6a-b0eb-b57fd180829e&lang=en-us).

## Before you begin

- **Access:** use your own account, with only the access you need
- **Agreement:** check your Dell agreement for who does each task, and for response times
- **Changes:** get approval before you change firewalls, hosts or storage

- **Keep the evidence:** collect the details below before you restart or change anything

---

## Step 1: Check the Linux host

These commands only read the current status.

```bash
multipath -ll
multipathd show paths
iscsiadm -m session
cat /sys/class/fc_host/host*/port_state
```

```text title="Expected output"
Output varies. See: https://manpages.debian.org/bookworm/multipath-tools/multipath.8.en.html
```

- Compare the paths with your records. The right number depends on your setup.
- "No active sessions" is normal if the host doesn't use iSCSI, and a missing
  `fc_host` folder is normal if it doesn't use Fibre Channel.
- Don't sign in to a target, remove a path or reload multipath until you know the cause.

## Step 2: Check the Windows host

```powershell
mpclaim -s -d
Get-Disk | Select-Object Number, FriendlyName, OperationalStatus, HealthStatus
Get-IscsiSession | Select-Object InitiatorNodeAddress, TargetNodeAddress, IsConnected
```

## Step 3: Check the support gateway

1. Open the SCG web page (`https://<scg-host>:5700`), and check its connection and
   device status.
2. Compare your firewall and proxy rules with the
   [SCG network requirements](../../architecture/ports/).
3. If the gateway can't connect, contact Dell. Don't restart or update SCG just to
   clear an error.

Data can keep flowing between hosts and storage when SCG is offline, but health data
may be out of date. Check the hosts as well.

## Step 4: Check the storage system

Use the array's own management page and its section on this site. Who can sign in
depends on your deployment, so check your agreement. Never type an admin password in a
command or turn off certificate checks.

## Step 5: Collect details for Dell

Follow the steps on the [Escalation](../escalation/) page. Check the files for private
details before you send them.

---

## Verify resolution

- Every expected host path is working
- Dell AIOps shows recent data, and the [health check](../../operations/health-checks/) returns 0
- Application owners confirmed that their applications work

---

## See also

- [APEX Storage As A Service — Common Issues](../common-issues/)
- [APEX Storage As A Service — Escalation](../escalation/)
- [APEX Storage As A Service — Health Checks](../../operations/health-checks/)
