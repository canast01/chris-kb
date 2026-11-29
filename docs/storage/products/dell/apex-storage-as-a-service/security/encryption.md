---
tags:
  - dell
  - security
description: "Encryption basics for APEX storage: check the array, its keys, host traffic and support connections."
---
# APEX Storage as a Service — Encryption

<div class="kb-summary">
Encryption basics for APEX storage: check the array, its keys, host traffic and support connections.

*Applies to: APEX Storage-as-a-Service*
</div>
![APEX Storage as a Service — Encryption](../../../../../assets/storage-dell-apex-storage-as-a-service-security-encryption.svg)

!!! warning "Check who does each task"
    Dell publishes separate guides for **customer-managed** and **Dell-managed**
    deployments. Use the guide for your deployment, and ask Dell to confirm any task
    that isn't clear: [customer-managed block storage](https://www.dell.com/support/manuals/en-us/apex-data-storage-service/roles_response_cust_mgmd_adss_pub/block-storage-activities?guid=guid-657a6276-bae2-4a82-8f73-4f2f9c2f7051&lang=en-us) or
    [Dell-managed system management](https://www.dell.com/support/manuals/en-in/apex-data-storage-service/roles_responsibilities_adss_colo_onprem_pub/system-management-activities?guid=guid-232c6c9c-5697-4e6a-b0eb-b57fd180829e&lang=en-us).

## Before you begin

- **Access:** use your own account, with only the access you need
- **Agreement:** check your Dell agreement for who does each task, and for response times
- **Changes:** get approval before you change firewalls, hosts or storage

---

## Data on the array

APEX can use different arrays, so don't assume that data is encrypted or that keys
are handled the same way. For each array:

1. Check the encryption status in the array's own tools, and save the result.
2. Record where the keys are kept, who manages them and how they're backed up.
3. Follow that array's guide to back up the keys. Keep them apart from the data.
4. Test key recovery with Dell's help, not for the first time during an emergency.

**Never reset, delete or replace keys to clear an error. You could lose access to the data.**

## Data on the network

- Check each protocol. Don't assume that Fibre Channel, iSCSI, NFS or SMB traffic is encrypted.
- Check that the hosts, network and array all support an option before you turn it on.
- Keep certificate checks on for all management and API connections.
- Don't decrypt traffic between SCG and Dell. See [Network Requirements](../../architecture/ports/).

## When a system is removed

Before the system leaves, agree in writing on who wipes the data, how it's done and what
proof you'll get. Don't wipe anything until the data owners confirm that they have
working copies of everything they need.

---

## See also

- [Apex Storage As A Service — Hardening](../hardening/)
- [Apex Storage As A Service — Authentication](../authentication/)
- [Apex Storage As A Service — Access Control](../access-control/)
