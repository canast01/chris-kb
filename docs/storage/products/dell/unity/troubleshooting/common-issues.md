---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Common Unity XT problems and read-only uemcli checks: host access, NAS, replication, pool space, storage processors, hardware and management access."
---
# Unity — Common Issues

<div class="kb-summary">
Common Unity XT problems with read-only checks from Dell's Unisphere CLI guide: block and file access, replication, pool space, storage processors and hardware, and management access, plus a triage sequence and an incident form.

*Applies to: Unity XT*
</div>

![Unity — Common Issues](../../../../../assets/storage-dell-unity-troubleshooting-common-issues.svg)

## Before you begin

Commands and fields come from Dell's **Unity Unisphere CLI User Guide** (version 5.5.5, Rev. A19, September 2026).
Causes and fixes are general advice unless a row says it's from Dell's guide. Nothing here was run on a real array.

- **Access:** the **Operator** role (view only) is enough for every check here
- **Connection:** in each check, `uemcli` means `uemcli <switches>` with your approved connection options,
  **including `-d <array>`**. See [CLI Reference](../operations/cli-reference.md#connect-safely)
- **Gather first:** the exact error text, when it started, and the affected hosts, LUNs, shares or sessions
- **Changes:** every fix is a change. Check its impact and use an approved change window. Open a Dell support case
  before anything that could interrupt hosts or change data
- **Logging:** record each command and its output

!!! warning "Diagnose first"
    **Don't restart an SP, delete LUNs or snapshots, remove host access, or pause, resume, fail over or fail back
    replication** to clear a symptom. A blank or failed result isn't a pass: check in Unisphere.

## Common Issues Reference

### Block Storage (FC / iSCSI)

| Symptom | Likely Cause | Check | What to do |
|---|---|---|---|
| LUN not visible to an FC host | Initiators not registered, zoning, or no host access to the LUN | `uemcli /remote/initiator show`; `uemcli /remote/host/hlu -host <host_id> show`; `uemcli /net/port/fc show` | Check zoning includes the host's ports and the SP ports. Registering initiators or giving the host access is a change: do it in Unisphere with approval |
| LUN not visible to an iSCSI host | Initiator not registered, iSCSI interface unreachable, or CHAP mismatch | `uemcli /remote/initiator show`; `uemcli /net/if show`; `uemcli /net/iscsi/node show`; the host's iSCSI log | Check the host can reach the iSCSI interface addresses and that CHAP settings match on both sides |
| LUN lost from a host (no planned change) | An SP or path problem | `uemcli /env/sp show`; `uemcli /sys/general show -detail`; `uemcli /event/alert/hist show` | Check multipathing on the host. If an SP isn't `Mode = Normal` and OK (5), open a Dell support case |
| Host sees the LUN but gets I/O errors | Pool or drive problem, or a path problem | `uemcli /stor/config/pool show -detail`; `uemcli /env/disk show`; `uemcli /event/alert/hist show` | Don't expand or change the pool while it isn't OK (5). Contact Dell Support |
| Can't expand a LUN | Not enough space in the pool | `uemcli /stor/config/pool show -detail` (`Remaining space`) | Find out what's using the space, and plan more space with the storage team. Don't delete LUNs or snapshots just to free space |
| LUN delete fails | The LUN still has host access or snapshots | `uemcli /remote/host/hlu -host <host_id> show`; `uemcli /prot/snap -source <lun_id> show` | **Stop. Don't remove host access or delete snapshots to clear the way.** Find out who uses the LUN and what depends on it, then ask its owner |

### NAS / File Storage

| Symptom | Likely Cause | Check | What to do |
|---|---|---|---|
| NFS mount fails with "No route to host" | The client can't reach the NAS server interface | `uemcli /net/nas/if show`; `uemcli /net/port/eth show` | Check the interface address, the port's Health state, and the VLAN and routing between client and NAS server |
| NFS mount fails with "Permission denied" | The share doesn't give the client access | `uemcli /stor/prov/fs/nfs show -detail`: read `Default access`, `Read-only hosts`, `Read/write hosts`, `Root hosts`, `No access hosts` | Changing share access is a change: get the share owner's approval |
| NFS "stale file handle" after maintenance | The file system or NAS server changed while clients had it mounted | `uemcli /net/nas/server show`; `uemcli /stor/prov/fs show` | Remount on the affected clients using your client procedure. Use the NAS server's DNS name, not an address |
| SMB share can't be reached | The NAS server lost contact with Active Directory or DNS | `uemcli /net/nas/cifs show`; `uemcli /net/dns/config show`; `uemcli /net/nas/server show -detail` | Check DNS and domain controller reachability from the NAS server's network. Re-joining the domain is a change: plan it with the AD team |
| File system full | The file system reached its size | `uemcli /stor/prov/fs show -detail` | Find out what's using the space. Check free space in the pool, then get approval to expand the file system |
| NAS server not responding after an SP problem | The NAS server's SP or interfaces are affected | `uemcli /net/nas/server show` (`SP`); `uemcli /env/sp show`; `uemcli /net/nas/if show` | Check the SP's Mode and Health state. Open a Dell support case if the SP isn't OK |
| SMB access denied with correct credentials | Clock difference between clients, NAS server and domain controllers (Kerberos allows 5 minutes by default) | `uemcli /sys/time show`; `uemcli /net/ntp/server show` | Use the same NTP source for the array, clients and domain controllers |

### Replication

| Symptom | Likely Cause | Check | What to do |
|---|---|---|---|
| Session health isn't OK | Network problem, or the other system can't be reached | `uemcli /prot/rep/session -id <id> show -detail`; `uemcli /remote/sys show`; `uemcli /remote/sys -id <id> verify` (connection test) | **Stop. Don't resume, sync, fail over or fail back yet.** Protect both copies, find the cause and check which copy is correct. If the source is damaged, replication could copy that damage. Then contact the storage team and Dell support |
| Session paused | Paused by an operator, or a problem at the destination | `uemcli /prot/rep/session show -detail` | **Stop. Don't resume, sync, fail over or fail back yet.** Protect both copies, find the cause and check which copy is correct. If the source is damaged, replication could copy that damage. Then contact the storage team and Dell support |
| Last sync is older than the RPO | Not enough bandwidth, or more writes than the link can carry | `uemcli /prot/rep/session -id <id> show -detail` (`RPO`, `Time of last sync`, `Sync status`) | Check the link between the systems and review the RPO with the application owner |
| Can't create a session | No connection to the other system, or no licence | `uemcli /remote/sys show`; `uemcli /sys/lic show` | Creating a replication connection is a change: plan it with the storage team |
| Destination can't be used after a failover | The failover isn't complete, or the state is unclear | `uemcli /prot/rep/session show -detail` | **Stop. Don't run another failover.** Check that the source is stopped, or fully cut off from users and storage. Losing contact with it doesn't prove this. Protect both copies and contact Dell support |

### Pool and Capacity

| Symptom | Likely Cause | Check | What to do |
|---|---|---|---|
| Pool health isn't OK | A drive has failed | `uemcli /env/disk show`; `uemcli /stor/config/dg show`; `uemcli /stor/config/pool show -detail` | Find the failed drive and arrange the replacement with Dell. Follow the rebuild in Unisphere |
| Pool subscription is high | Thin LUNs and file systems can promise more than the pool holds | `uemcli /stor/config/pool show -detail` (`Subscription`, `Subscription percent`, `Remaining space`) | **Don't delete LUNs, data or snapshots just to free space.** Find out what's using it, and plan more space. Get help from the storage team and Dell support. If the pool is almost full, say it's urgent |
| Pool above its alert threshold | Snapshots or data growing faster than expected | `uemcli /stor/config/pool show -detail` (`Alert threshold`, `Remaining space`); `uemcli /prot/snap show` | **Don't delete LUNs, data or snapshots just to free space.** Find out what's using it, and plan more space. Get help from the storage team and Dell support. If the pool is almost full, say it's urgent |
| FAST Cache problem | A FAST Cache drive has failed | `uemcli /env/disk show -detail` (`Used by FAST Cache`, `Health state`) | Arrange the drive replacement with Dell Support |

### Storage Processors and Hardware

| Symptom | Likely Cause | Check | What to do |
|---|---|---|---|
| One SP not OK | Dell's guide lists: SP faulted, missing or not responding (Major failure, 20) | `uemcli /env/sp show -detail`; `uemcli /event/alert/hist show` | Open a Dell support case. Check the other SP is `Mode = Normal` and OK (5) before any planned work |
| SP shows Degraded/Warning (10) | Dell's guide lists: write cache disabled on the SP, the SP is starting, or the SP is in Service mode | `uemcli /env/sp show -detail` (`Health details`) | Read Health details. If it doesn't clear, open a Dell support case |
| Both SPs down | Power loss or a wider fault | Power: UPS, PDUs, power supplies; management network | Restore power with the data centre team and open a top-priority Dell support case |
| Temperature alert | Airflow or room temperature | `uemcli /event/alert/hist show`; hardware view in Unisphere | Check cooling and airflow with the data centre team |
| Battery alert | Battery fault or end of life | `uemcli /env/bat show` | Arrange the replacement with Dell Support |
| Power supply or fan alert | Hardware fault | `uemcli /env/ps show`; `uemcli /env/fan show` | Arrange the replacement with Dell Support |

### Management and Connectivity

| Symptom | Likely Cause | Check | What to do |
|---|---|---|---|
| Unisphere can't be reached | Management network or service problem | Ping the management address; check the management VLAN | Try the other approved management address, and check the network. Don't restart services or storage processors. Check that hosts can still reach their storage, then contact Dell support |
| `uemcli` can't connect | Wrong address or port, network, or certificate | Check the address and port 443 (or your `-port`); check the certificate warning | Check the certificate with the array's owner before you accept it. Don't switch to `-sslPolicy accept` |
| Sign-in fails | Wrong user name format or password, or a locked account | Use the `Local/<user>` form for local accounts | Check the account in Unisphere with an administrator |
| No connection to Dell (remote support) | Network path to Dell blocked | `uemcli /sys/support/connectivityservices show`; `uemcli /sys/support/esrsc show` (older set-ups) | Check the firewall rules against Dell's connectivity documentation for your OE version |

## Incident Triage Sequence

When a host reports I/O errors or can't reach a LUN or share, work through these read-only checks in order:

```text
uemcli <switches> /sys/general show -detail             # 1. is the array healthy?
uemcli <switches> /env/sp show                          # 2. are both SPs Normal and OK?
uemcli <switches> /stor/config/pool show -detail        # 3. are the pools OK, with space?
uemcli <switches> /event/alert/hist show -severity warning   # 4. which alerts are active?
uemcli <switches> /remote/host/hlu -host <host_id> show # 5. which LUNs can the host see?
uemcli <switches> /net/nas/server show -detail          # 6. for file problems: NAS servers
uemcli <switches> /net/nas/if show                      #    and their interfaces
uemcli <switches> /prot/rep/session show                # 7. replication sessions
```

Every object has a **Health state**; anything other than **OK (5)** needs a look. See
[Health Checks](../operations/health-checks.md) for what each value means.

### Incident Data Collection Form

| Question | Answer |
|---|---|
| Which hosts are affected and what LUN/share names? | |
| When did the issue start (approximate time)? | |
| Were any changes made in the 48 hours before the fault? | |
| Are both SPs online? | |
| Is the pool healthy and have sufficient capacity? | |
| Are there active CRITICAL or ERROR alerts at the time of the incident? | |
| Has the replication session state changed? | |
| Is the issue affecting all hosts or a subset? | |

Fill in this form before opening a Dell support case or escalating internally, so the first responder has the context.

## Expected Behaviour

| Behaviour | Explanation |
|---|---|
| Pool subscription above 100% | Thin provisioning lets LUNs and file systems promise more than the pool holds. Watch the space actually used |
| Brief path changes on hosts during SP maintenance | Expected when host multipathing is set up correctly. A host that loses access needs a look |

## Verify Resolution

- The original symptom no longer occurs
- `uemcli <switches> /sys/general show -detail` and the affected objects show OK (5)
- No new alerts in `/event/alert/hist show`
- Record what you found and what fixed it

---

## See also

- [Unity — Diagnostics](../diagnostics/)
- [Unity — Escalation](../escalation/)
- [Unity — Health Checks](../../operations/health-checks/)
