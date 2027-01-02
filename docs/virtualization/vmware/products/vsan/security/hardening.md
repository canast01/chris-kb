---
tags:
  - security
  - vmware
  - vsan
  - vsphere-8
description: "Make a vSAN cluster safer: encryption, the vSAN network, file shares and iSCSI, disk claiming and the host settings that matter."
---
# vSAN — Hardening

<div class="kb-summary">
What to switch on, what to switch off, and what each setting costs.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Separate\nvSAN network"
b: "2. Encryption"
c: "3. File shares and iSCSI:\noff, or protected"
e: "4. Hosts and\nvCenter"
a -> b -> c -> e
```

The values come from Broadcom's [Security Configuration Guide](https://github.com/vmware/vcf-security-and-compliance-guidelines/tree/main/security-configuration-hardening-guide) for version 9.1. Most of them also exist in version 8.

## Before you begin

- **Access:** the *Administrator* role on the cluster and its hosts
- **Health:** *Cluster → Monitor → vSAN → Skyline Health* is green. Don't change security settings on a cluster with a problem
- **Way back:** save the current settings first, and keep a second way to sign in. Security settings can lock you out
- **Test:** try it on one test system first, and get approval for the real one

## The Short List

| Setting | New system | Recommended |
|---|---|---|
| Encryption on the disks | off | on |
| Encryption on the network (OSA) | off | on |
| Claim disks automatically | on | **off** |
| Space kept for vSAN itself | off | on |
| Automatic rebalance | off | on |
| *Force provisioning* in a policy | off | off |
| *Disable object checksum* in a policy | off | off |
| Hardware list from the internet | direct | through a proxy, or off |

- **Claim disks automatically:** vSAN takes every empty disk it finds, also one you meant for something else
- **Space kept for vSAN:** without it, a full cluster may not be able to repair itself
- **Checksums** find damaged data and repair it from a good copy. Never switch them off

*Cluster → Configure → vSAN → Services* has most of these settings.

## The vSAN Network

- Give vSAN its **own VLAN**, without a route to users or the internet
- Only the hosts of the cluster, and a witness if you have one, belong there
- Which ports: [Ports](../architecture/ports.md)

## Encryption

| | On the disks | On the network |
|---|---|---|
| Protects | a stolen or returned disk | traffic that someone listens to |
| Needs a key server | yes | no |
| Costs | some CPU | some CPU |

- **Key first:** the key provider must work, and its backup must be **outside** this cluster. No key means no data
- **Switching it on later** rewrites the data in the background. Plan it for a quiet time
- **New keys:** Broadcom suggests every 60 days. *Generate New Encryption Keys* changes only the outer key, so it's quick
- **Network:** *Configure → vSAN → Services → Data Services → Data-In-Transit Encryption*

All steps: [vSAN — Encryption](encryption.md).

## File Shares and iSCSI

**Not in use? Leave them off.**

| In use | Set |
|---|---|
| NFS share | *Customize Net Access*: list the addresses that may use it |
| SMB share | *Protocol Encryption* on. Clients need SMB 3 |
| iSCSI | *Mutual CHAP*, and its own network |

!!! warning "These can cut off clients"
    Old SMB 1 and 2 clients, NFS clients that aren't on the list, and iSCSI clients without the new passwords all lose access. Make a list of who connects **first**.

## Hosts

These are the same for every ESXi host. vSAN just makes them more important.

| Setting | New system | Recommended |
|---|---|---|
| SSH and ESXi Shell | off | off |
| Idle session ends after | never | 900 seconds |
| SSH switches itself off after | never | 600 seconds |
| Wrong tries before a lock | 5 | 5 |
| Locked for | 900 seconds | 900 seconds |
| Old passwords remembered | 5 | 5 |
| Lockdown mode | off | Normal |
| Logs to another server | no | yes, with TLS |
| Time servers | none | 4, or 1. **Never 2** |

```bash
# Show the settings of one host. Only reading
esxcli system settings advanced list -o /UserVars/ESXiShellInteractiveTimeOut
esxcli system settings advanced list -o /UserVars/ESXiShellTimeOut
esxcli system settings advanced list -o /Security/AccountLockFailures
esxcli system settings advanced list -o /Security/AccountUnlockTime
esxcli system syslog config get
esxcli system ntp get
```

- **Time:** vSAN warns when a host and vCenter differ by more than **60 seconds** ([KB 326424](https://knowledge.broadcom.com/external/article/326424))
- **SSH keeps working?** Then look who uses it before you switch it off: backup and hardware tools sometimes need it
- **How to change them:** [ESXi Security — Hardening](../../esxi/security/hardening.md). Lockdown mode: [vCenter Security — Hardening](../../vcenter/security/hardening.md#lockdown-mode-on-hosts)

## Keep All Hosts the Same

- **Version 9:** use **vSphere Configuration Profiles**. One set of settings for the whole cluster
- **Host Profiles** still work in 9, but Broadcom will [remove them](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/host-profiles/what-are-vsphere-host-profiles.html) in a later version

**Checking** is safe. **Applying** isn't: it can change the network and storage of a host, and may need a restart.

1. Check **one** host, and read every difference with the network and storage teams
2. vSAN must be healthy, with enough free space to do without that host
3. Get approval, and agree when to stop
4. Change that one host. Then check access, network, vSAN health and the machines
5. Only then the next one

*Compliant* only means that the settings are equal. It doesn't mean the host is healthy.

??? info "Did you use the old commands from this page?"

    An older version of this page had commands that attached one profile to **every host in a cluster** and applied it without asking.

    - Keep every open vCenter, host and console session open
    - Don't repeat it, and don't try to undo it on your own
    - Check vSAN health, and test the emergency console from a **new** session
    - Tell the VMware, storage and security teams which hosts it was, and when. Is someone locked out, or data missing? Treat it as an emergency, and call support

## Rules From Outside

- **Broadcom's guide** is a list you can go through, with the reason for every setting: [Security Configuration Guide](https://github.com/vmware/vcf-security-and-compliance-guidelines/tree/main/security-configuration-hardening-guide)
- **DISA STIG** is for the US government. It's stricter in places: for example, 3 wrong tries instead of 5. Get it from [the DoD Cyber Exchange](https://public.cyber.mil/stigs/)
- **VCF Operations** can show which hosts differ from a guide

## Verify

- *Skyline Health* is still green
- All file shares and iSCSI clients still connect
- Backup and monitoring still work
- You can still sign in, also with the emergency account

## See also

- [vSAN — Access Control](access-control.md)
- [vSAN — Authentication](authentication.md)
- [vSAN — Encryption](encryption.md)
- [vSAN — Health Checks](../operations/health-checks.md)
