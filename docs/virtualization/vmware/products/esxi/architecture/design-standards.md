---
tags:
  - architecture
  - esxi
  - vmware
  - vsphere-8
description: "Design Standards reference covering BIOS / UEFI Baseline, VMkernel Adapter Layout, NTP Configuration, VIB Acceptance Levels, Storage Path Configuration..."
---
# ESXi — Design Standards

<div class="kb-summary">
Design Standards reference covering BIOS / UEFI Baseline, VMkernel Adapter Layout, NTP Configuration, VIB Acceptance Levels, Storage Path Configuration and 3 more sections.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>
![ESXi — Design Standards](../../../../../assets/virtualization-vmware-esxi-architecture-design-standards.svg)

ESXi Host Design Checklist — Standard Layout

---

## NTP Configuration

All ESXi hosts must synchronise to the same NTP sources as vCenter. Clock skew > 5 minutes causes authentication failures.

```bash
# Check NTP status
esxcli system time get
esxcli system ntp get

# Set NTP servers
esxcli system ntp set --server=ntp1.example.com --server=ntp2.example.com --enabled=true
```


```text title="Expected output"
Output varies by host (current time; NTP enabled state and servers). The set command
returns no output on success. See the ESXCLI reference:
https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_system.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown option` | The documented options are `--server` / `-s` (one or more NTP servers) and `--enabled` / `-e`; check spelling against `esxcli system ntp set --help`. |

---

## VIB Acceptance Levels

ESXi enforces VIB acceptance levels. Production hosts should accept only:

| Level | Description | Production Use |
|---|---|---|
| VMwareCertified | VMware-signed and certified | Yes |
| VMwareAccepted | Partner-signed, VMware accepted | Yes |
| PartnerSupported | Vendor-signed only | Review case-by-case |
| CommunitySupported | No signing | Not in production |

```bash
# Check acceptance level
esxcli software acceptance get

# Set minimum to VMwareAccepted
esxcli software acceptance set --level=VMwareAccepted
```

---

## Storage Path Configuration

| Array Type | Recommended PSP | Notes |
|---|---|---|
| Pure Storage FlashArray | Round Robin | Set I/O ops limit to 1 (not 1000) for Pure |
| Dell PowerStore | Round Robin | |
| NetApp AFF | Round Robin | Use NetApp DSM for advanced features |
| EMC VMAX / PowerMax | Round Robin | |
| Active/Passive legacy | MRU | Do not use RR on A/P arrays |

```bash
# Configure Round Robin with I/O ops limit of 1
esxcli storage nmp psp roundrobin deviceconfig set -d <device-naa> --type=iops --iops=1
```

---

## Host Profile Baseline

Every cluster host must conform to the Host Profile applied from vCenter. A Host Profile captures:

- VMkernel adapter configuration (IP, services, MTU)
- NTP servers
- DNS settings
- Firewall ruleset
- VIB acceptance level
- SATP/PSP rules for storage
- SSH/ESXi Shell state (disabled in profile)
- Syslog server address

After any host change, run **Check Compliance** in vCenter before marking the change as complete.

---

## ESXi Shell and SSH Policy

| Service | Production State | Maintenance State |
|---|---|---|
| ESXi Shell | Stopped / Disabled | Allowed temporarily |
| SSH | Stopped / Disabled | Allowed temporarily |
| DCUI | Running | Running |

Set shell timeout to limit exposure if left enabled:

```bash
esxcli system settings advanced set -o /UserVars/ESXiShellTimeOut -i 600
esxcli system settings advanced set -o /UserVars/ESXiShellInteractiveTimeOut -i 300
```

---

## Cluster Sizing Reference

| Cluster Type | Min Hosts | Storage | HA Capacity |
|---|---|---|---|
| Standalone | 1 | Any | None |
| Standard (N+1) | 3 | Shared SAN/NAS | Survive 1 host failure |
| Standard (N+2) | 5 | Shared SAN/NAS | Survive 2 host failures |
| vSAN (FTT=1 RAID-1) | 3 | Pooled (vSAN) | Survive 1 host failure |
| vSAN (FTT=1 RAID-5) | 4 | Pooled (vSAN) | Survive 1 host failure |
| vSAN (FTT=2 RAID-6) | 6 | Pooled (vSAN) | Survive 2 host failures |

**CPU overcommit guidance:** 4:1 vCPU:pCPU ratio for general workloads; 2:1 for latency-sensitive (databases, real-time). Monitor CPU Ready — sustained > 5% indicates overcommitment.

**Memory overcommit guidance:** Size physical RAM to cover peak active memory across all VMs. Balloon and swap are performance impacts, not design targets. Include 10–15% overhead for VMkernel and VM metadata.

## See also

- [ESXi — How It Works](../how-it-works/)
- [ESXi Host Deployment](../../deploy/)
