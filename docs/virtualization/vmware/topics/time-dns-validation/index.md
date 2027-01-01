---
tags:
  - vmware
description: "Check time and name resolution on ESXi hosts and vCenter: commands that only read, what a good result looks like, and how to repair it."
---
# DNS and NTP Validation

<div class="kb-summary">
Wrong time or missing names cause strange errors. Check both first.

*Applies to: vSphere 7, 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
n: "Time server"
d: "DNS server"
v: "vCenter"
h: "Every host"
s: "Sign-in, certificates\nand logs work"
n -> v
n -> h
d -> v
d -> h
v -> s
h -> s
```

## What goes wrong

| Problem | You see |
|---|---|
| Clocks differ by more than 5 minutes | Sign-in with Active Directory fails |
| Clocks differ | Certificates are "not valid yet", logs don't fit together |
| A name can't be found | Hosts can't be added, updates and backups fail |
| The address gives another name | Installers and upgrade checks stop |

## Time: compare all hosts

```powershell
$now = (Get-Date).ToUniversalTime()
Get-VMHost | Where-Object ConnectionState -eq 'Connected' | ForEach-Object {
  $t = (Get-View $_.ExtensionData.ConfigManager.DateTimeSystem).QueryDateTime()
  [pscustomobject]@{
    Host = $_.Name
    Ntp = (Get-VMHostNtpServer -VMHost $_) -join ', '
    Running = (Get-VMHostService -VMHost $_ | Where-Object Key -eq 'ntpd').Running
    SecondsOff = [math]::Round(($t - (Get-Date).ToUniversalTime()).TotalSeconds)
  }
}
```

`SecondsOff` compares with **your own computer**. One or two seconds are normal. Look for the host that is different from the others.

On a host or on vCenter:

```bash
ntpq -pn      # one line must start with *
```

| First character | Meaning |
|---|---|
| `*` | This server is used now. Good |
| `+` | Good reserve |
| empty or `x` | Not used |
| `reach` is 0 | No answer: check the firewall, UDP port 123 |

## Names: both directions

```powershell
Get-VMHost | ForEach-Object {
  $ip = (Get-VMHostNetworkAdapter -VMHost $_ -VMKernel | Where-Object ManagementTrafficEnabled | Select-Object -First 1).IP
  [pscustomobject]@{
    Host = $_.Name
    ManagementIP = $ip
    NameGives = (Resolve-DnsName $_.Name -Type A -ErrorAction SilentlyContinue).IPAddress -join ', '
    AddressGives = (Resolve-DnsName $ip -ErrorAction SilentlyContinue).NameHost -join ', '
  }
}
```

`ManagementIP` and `NameGives` must be equal, and `AddressGives` must be the name of the host. `Resolve-DnsName` needs Windows. Elsewhere use `nslookup`.

## Repair

1. **Use the same time servers everywhere**: hosts, vCenter, NSX and domain controllers. Take at least three.
2. **Host:** *Configure > System > Time Configuration*. Set the service to *start with the host*.
3. **vCenter:** port 5480, *Time*.
4. **Large difference?** Don't set the clock by hand while VMs run. Tell the application owners, then put the host in maintenance mode first.
5. **Missing name?** Add the **A record and the PTR record**.

## See also

- [Check a cluster](../cluster-state-validation/index.md)
- [Packet loss](../network-packet-loss/index.md)
