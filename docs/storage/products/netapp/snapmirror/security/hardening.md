---
tags:
  - netapp
  - security
description: "A checklist for securing SnapMirror networks, accounts, encryption and alerts."
---
# SnapMirror — Hardening

<div class="kb-summary">
A checklist for securing SnapMirror networks, accounts, encryption and alerts.

*Applies to: SnapMirror*
</div>
![SnapMirror — Hardening](../../../../../assets/storage-netapp-snapmirror-security-hardening.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

---

## Hardening Checklist

### Network

- [ ] Only the two clusters' intercluster LIFs can use the [required ports](../../architecture/ports/)
- [ ] **Both clusters** can start TCP connections, and ICMP is allowed both ways
- [ ] On ONTAP 9.10.1 and later, LIF **service policies** control access. Firewall policies
      are deprecated
- [ ] MTU settings match along the whole network path

### Access

- [ ] Unused peers are removed, but only after checking that nothing uses them
- [ ] Only DR administrators can run [risky commands](../access-control/)
- [ ] Monitoring accounts are read-only, and passwords are kept in a vault

### Encryption

- [ ] Every peer connection uses `tls-psk`, **including those created on ONTAP 9.5 or earlier**
- [ ] Source and destination volumes are encrypted as your company requires
- [ ] The DR site can get its encryption keys if the main site is down

### Monitoring and recovery

- [ ] Alerts cover missing relationships, high lag, unhealthy states and `UNKNOWN` results
- [ ] Audit logs are sent to a separate system
- [ ] For active sync, both clusters show the Mediator as connected, with a quorum status
      of `true`
- [ ] Failover has been tested with a [clone](../../operations/procedures/#test-failover),
      and you have a separate backup

Set up event alerts with NetApp's docs for your ONTAP version. Test that each alert
reaches someone. Sources:
[peering requirements](https://docs.netapp.com/us-en/ontap/peering/prerequisites-cluster-peering-reference.html),
[active sync ports](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/network-port-requirements.html)

---

## See also

- [Snapmirror — Authentication](../authentication/)
- [Snapmirror — Access Control](../access-control/)
- [Snapmirror — Encryption](../encryption/)
