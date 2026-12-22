---
tags:
  - aws
  - security
  - hardening
  - vmware
description: "Secure Amazon EVS step by step: network ACLs, the NSX firewall for management and VMs, ESX hosts, logs, and a checklist."
---
# Amazon EVS: Hardening

<div class="kb-summary">
Do these steps in small changes and test after each one. A wrong firewall rule or lockdown setting can lock you out of the whole environment.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

n: "1. Network ACL"
f: "2. NSX firewall"
h: "3. ESX hosts"
l: "4. Logs"
c: "5. Check"

n -> f -> h -> l -> c
```

## Before you begin

- Keep a second way in: another administrator, another session.
- Write down the old setting of everything you change.
- Have current backups of NSX and vCenter.
- One change at a time, with approval.

## 1. Network ACLs

They protect the management of the hosts and appliances. Security groups don't work there.

1. Create your own network ACL with the rules from [Ports](../architecture/ports.md#network-acl-thats-safe-to-start-with).
2. Allow access from outside only for the administration network.
3. Link it to **one** VLAN subnet. Check EVS, vCenter and vSAN.
4. Then link it to the others.
5. The `hcx` subnet gets its own ACL if it's public.

Things that EVS needs, for example port 22 and 443 from the service access subnet, have to stay open. Otherwise the status changes to `FAILED`.

## 2. NSX firewall

It filters the traffic of the VMs, also between two VMs in the same network.

**First, protect yourself from being locked out:** Security → Distributed Firewall → Actions → Exclusion List. Check that vCenter is on it. NSX Manager and the Edge nodes are there by themselves. If a rule blocks vCenter, it's very hard to undo.

Then, one application after the other:

1. Create groups with tags, for example `app=shop`, `tier=web`. Tags stay with a VM when its address changes.
2. Write the rules that allow what the application needs, with logging on.
3. As the last rule for this application, allow everything else, **with logging**.
4. Watch the log for two weeks, better over the end of a month. Add what's missing.
5. Only then, change the last rule to Drop. Do it when the owner can test.
6. Take the next application.

Before each change, save a draft: Actions → Save. With Actions → View, you can go back.

## 3. ESX hosts

| Setting | Recommendation |
|---|---|
| SSH and ESX Shell | SSH off. EVS leaves the ESX Shell on, so that the serial console works. Ask AWS before you turn it off |
| Timeout of the shell | 15 minutes: `UserVars.ESXiShellInteractiveTimeOut` = 900 |
| Lockdown mode | Normal. **Not** Strict |
| Time | `169.254.169.123` on every host |
| Access to the serial console | Turn it on for the account only when you need it, and limit the right in IAM |

Two facts about lockdown mode from Broadcom:

- In **Strict** mode, a host that loses vCenter can't be reached any more, unless exceptions were set up before. You may have to install it again.
- Normal mode keeps the console. The users in `DCUI.Access` can still sign in there.

EVS itself uses SSH to the hosts. Ask AWS Support how lockdown mode affects this **before** you turn it on. Test one host for a few days.

## 4. Logs

Send all logs to a server **outside** EVS. Use TCP with TLS, not UDP.

| Source | Where to set it |
|---|---|
| ESX | Host → Configure → Advanced: `Syslog.global.logHost` |
| vCenter | `https://<vcenter>:5480` → Syslog |
| NSX | System → Fabric → Profiles → Node Profiles |
| SDDC Manager | See Broadcom's guide for your version |
| EVS and EC2 | CloudTrail, in a separate account |
| Network | VPC flow logs |

Check with a test message that logs from **every** system arrive. Good alerts to start with:

- Sign-in with `administrator@vsphere.local` or `root`
- A new administrator in vCenter or NSX
- SSH turned on
- `DeleteEnvironmentHost`, `DeleteEnvironment`, `TerminateInstances`
- Reading of an EVS secret

## 5. Checklist

- [ ] Management can't be reached from the internet. Test it from outside
- [ ] Nobody can stop the hosts in EC2: [Protect the hosts](access-control.md#protect-the-hosts-in-ec2)
- [ ] Passwords from the installation are changed
- [ ] People sign in with their own account and a second factor
- [ ] SSH is off on all hosts
- [ ] Logs arrive outside EVS
- [ ] Backups are locked in another account
- [ ] ESX, vCenter and NSX have the last security patches

```powershell
# Hosts with SSH turned on, and the lockdown mode
Get-VMHost | Get-VMHostService | Where-Object { $_.Key -eq 'TSM-SSH' -and $_.Running } | Select-Object VMHost, Running
Get-VMHost | Select-Object Name, @{N='Lockdown';E={$_.ExtensionData.Config.LockdownMode}}
```

## Sources

- [Create a network ACL for VLAN subnet traffic](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-nacl-cong.html)
- [Troubleshoot hosts](https://docs.aws.amazon.com/evs/latest/userguide/troubleshoot-hosts.html)
- [Lockdown mode (Broadcom)](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)

## See also

- [NSX](../../../../virtualization/vmware/products/nsx/index.md)
- [AWS hardening](../../security/hardening/index.md)
