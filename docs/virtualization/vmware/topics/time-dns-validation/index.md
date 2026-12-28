---
tags:
  - vmware
description: "DNS and NTP Validation reference covering Why This Matters, NTP Validation — ESXi Host, NTP Validation — vCenter Appliance, DNS Validation — ESXi Host..."
---
# DNS and NTP Validation

<div class="kb-summary">
DNS and NTP Validation reference covering Why This Matters, NTP Validation — ESXi Host, NTP Validation — vCenter Appliance, DNS Validation — ESXi Host, DNS Validation — PowerCLI and 3 more sections.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: down

why_this_matters: "Why This Matters" {shape: rectangle}
ntp_validation_esxi_host: "NTP Validation — ESXi Host" {shape: rectangle}
ntp_validation_vcenter_appliance: "NTP Validation — vCenter Appliance" {shape: rectangle}
dns_validation_esxi_host: "DNS Validation — ESXi Host" {shape: rectangle}
dns_validation_powercli: "DNS Validation — PowerCLI" {shape: rectangle}
time_consistency_check_across_cluste: "Time Consistency Check Across Cluster" {shape: rectangle}

why_this_matters -> ntp_validation_esxi_host: uses
ntp_validation_esxi_host -> ntp_validation_vcenter_appliance: uses
ntp_validation_vcenter_appliance -> dns_validation_esxi_host: uses
dns_validation_esxi_host -> dns_validation_powercli: uses
dns_validation_powercli -> time_consistency_check_across_cluste: uses
```

## Why This Matters

Time and DNS are foundational dependencies for the entire VMware stack. Failures cause cascading issues:

| Problem | Effect |
|---|---|
| Time drift > 5 minutes | Kerberos authentication fails → hosts disconnect from vCenter |
| Time drift between hosts | vSAN resync corruption risk; certificate validation failures |
| Forward DNS failure | vCenter cannot resolve hostnames; hosts can't join domain |
| Reverse DNS failure | SSO authentication may fail; log correlation breaks |
| Certificate time mismatch | vCenter API TLS errors; NSX Manager unreachable |

## NTP Validation — ESXi Host

```bash
# NTP service status and configuration
esxcli system ntp get

# NTP running state
/etc/init.d/ntpd status

# Start/restart NTP daemon
/etc/init.d/ntpd restart

# Current host time
date

# Offset from NTP server (requires ntpq on shell)
ntpq -p

# Configure NTP server
esxcli system ntp set --server=ntp.example.local
esxcli system ntp set --enabled=true
```

## NTP Validation — vCenter Appliance

```bash
# SSH to vCenter Appliance (VCSA)
# vCenter 7 and 8 use ntpd. One line must start with *
ntpq -pn

# Check time synchronisation status
timedatectl status

# Key output: "System clock synchronized: yes" and offset < 100ms
```

## DNS Validation — ESXi Host

```bash
# DNS server configuration
esxcli network ip dns server list

# Forward lookup
nslookup <hostname>
nslookup vcenter.example.local

# Reverse lookup (PTR record)
nslookup <ip_address>
nslookup 10.0.0.10

# Verify hostname resolves to correct IP
getent hosts <hostname>
```

## DNS Validation — PowerCLI

```powershell
# DNS settings on each host
Get-VMHost | ForEach-Object {
    $net = Get-VMHostNetwork -VMHost $_
    [PSCustomObject]@{
        Host     = $_.Name
        DNS1     = $net.DnsAddress[0]
        DNS2     = $net.DnsAddress[1]
        Domain   = $net.DomainName
        Hostname = $net.HostName
    }
}

# Validate hostname resolves correctly
Resolve-DnsName vcenter.example.local
Resolve-DnsName 10.0.0.10   # reverse lookup
```

## Time Consistency Check Across Cluster

```powershell
# Compare host times (requires SSH or WMI access)
Get-VMHost | Sort-Object Name | ForEach-Object {
    $esxi = $_
    $hostTime = (Get-View $esxi).ConfigManager
    # Use vCenter's view of host time (not always accurate — use SSH for precise check)
    [PSCustomObject]@{ Host = $esxi.Name; UpTime = $esxi.ExtensionData.Summary.Runtime.BootTime }
}
```

## Pre-Change Validation Checklist

```bash
# Run on each ESXi host before maintenance

# 1. NTP status
esxcli system ntp get

# 2. Time offset (acceptable range: < 1 second from reference)
ntpq -p | grep -v "^#\|^="

# 3. Forward DNS
nslookup $(hostname)

# 4. Reverse DNS
nslookup $(esxcfg-nics -l | grep vmnic0 | awk '{print $5}')

# 5. vCenter hostname resolves
nslookup vcenter.example.local
```

## Common Issues and Fixes

| Issue | Symptom | Fix |
|---|---|---|
| NTP not running | `ntpd status` shows stopped | `esxcli system ntp set --enabled=true` + restart |
| Wrong NTP server | `ntpq -p` shows no sync | `esxcli system ntp set --server=<correct_ntp>` |
| Time drift > 5 min | Hosts disconnect from vCenter | Force time sync: `date -s` (temporary), fix NTP |
| No PTR record | Reverse lookup fails | Add PTR record in DNS for each host/VMk IP |
| DNS server unreachable | `nslookup` times out | Check network connectivity to DNS servers |
