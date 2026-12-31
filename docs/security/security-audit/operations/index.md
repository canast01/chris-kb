---
tags:
  - operations
  - security
description: "Audit server settings, open ports, firewall rules, admin accounts, certificates and changed files with read-only commands, then track findings."
---
# Security Audit — Procedures

<div class="kb-summary">
How to collect audit evidence without changing anything, and follow findings until they are fixed.

*Applies to: Windows Server 2016 and later, Red Hat Enterprise Linux 8 and 9, Ubuntu LTS, VMware ESXi 8, PAN-OS 10.1 and later, and Wazuh 4*
</div>

## Before you begin

- **Permission in writing**, with the systems and dates, before you scan or collect anything
- **Read-only accounts** where the product has them
- **A protected folder** for the results. Lists of admins and weak points are useful to an attacker
- **Don't fix things during the audit.** Record them, then fix them with a normal change

## The Order of Work

```d2
direction: down
a: "Servers and hypervisors"
b: "Open ports and firewall rules"
c: "Admin accounts"
d: "Certificates"
e: "Changed files"
f: "Report"
x: "Signs of a real attack?" {shape: diamond}
y: "Stop. Start incident handling"
a -> b
b -> c
c -> d
d -> e
e -> x
x -> y: yes
x -> f: no
```

You can find signs of an attack at any step, not only at the end.

## Check Servers

**Linux:**

```bash
# The SSH settings that are really used, including extra files
sudo sshd -T | grep -Ei '^(permitrootlogin|passwordauthentication|maxauthtries) '

# Are the firewall and audit services running?
systemctl is-active firewalld ufw nftables auditd

# Programs that run with the rights of their owner or group
sudo find / -xdev -type f -perm /6000 2>/dev/null | sort
```

Only one of the three firewall services is normally active. `-xdev` stays on one file system, so repeat the last command for others, such as `/var`. It reads the whole disk: run it at a quiet time.

**Windows:**

```powershell
auditpol /get /category:*
Get-SmbServerConfiguration | Select-Object EnableSMB1Protocol
Get-NetFirewallProfile | Select-Object Name, Enabled
Get-LocalGroupMember -Group 'Administrators'
```

**VMware ESXi,** with PowerCLI. This shows whether SSH is running, and whether it starts by itself:

```powershell
Get-VMHost | Get-VMHostService | Where-Object Key -eq 'TSM-SSH' |
  Select-Object VMHost, Running, Policy
```

For a full check, use the CIS Benchmark for the product and version. For ESXi, use the security configuration guide from Broadcom.

## Check Open Ports

!!! warning "A port scan can disturb fragile devices"
    Old storage controllers, printers, medical and industrial systems can stop working. Leave them out, and tell the network and security teams before you start.

1. Put only the approved addresses in a file, one on each line.
2. Try it with two or three systems first.
3. Then scan the rest slowly, at a quiet time:

```bash
nmap -sT -T2 --top-ports 1000 -iL approved-hosts.txt -oN portscan.txt
```

4. Compare the open ports with what each server should offer. Ask the owner about every port you can't explain.

This doesn't check all ports or UDP. For a regular, deeper check use a [vulnerability scan](../../vulnerability-management/operations/index.md).

## Check Firewall Rules

Look for:

- **Any** as source, destination or service
- Rules without a change number, an owner or a description
- Temporary rules that are still there
- Rules that nobody uses

On Palo Alto firewalls, this shows how often each rule was used, and when last:

```text
show rule-hit-count vsys vsys-name vsys1 rule-base security rules all
```

In the web page, **Policies > Security > Policy Optimizer > Rule Usage** can list the unused rules for a time you choose.

!!! warning "Not used doesn't mean not needed"
    A rule for a yearly job, disaster recovery or a cluster failover can have no hits for months. The counter also starts again when someone resets it or renames the rule. Ask the owner. Then **disable** the rule first, wait, and delete it later.

## Check Admin Accounts

This only reads. It shows who has the rights now, also through other groups:

```powershell
$groups = 'Domain Admins','Enterprise Admins','Schema Admins','Administrators','Backup Operators'
foreach ($g in $groups) {
  Get-ADGroupMember -Identity $g -Recursive |
    Select-Object @{n='Group'; e={ $g }}, Name, SamAccountName, objectClass
}
```

*Enterprise Admins* and *Schema Admins* exist only in the first domain of the forest. Run it there, or expect an error for them.

For each account, ask: who owns it, is it still needed, is it a separate admin account, and does it use MFA? The next steps are in [Access Review Procedures](../../access-review/operations/index.md).

## Check Certificates

```bash
# Shows the end date, and says if it ends within 30 days
for h in vcenter.example.com portal.example.com; do
  echo "== $h"
  openssl s_client -connect "$h:443" -servername "$h" </dev/null 2>/dev/null |
    openssl x509 -noout -subject -enddate -checkend 2592000
done
```

On a Windows certificate authority, this lists what ends in the next 60 days:

```powershell
certutil -view -restrict "NotAfter>=now,NotAfter<=now+60:00,Disposition=20" -out "RequestID,CommonName,NotAfter" csv
```

A list from the certificate authority doesn't tell you where a certificate is **used**. Also look for certificates from other sources, including self-signed ones.

## Check Changed Files

A file integrity tool shows which important files changed. In Wazuh 4:

1. Open **File Integrity Monitoring** and choose the server.
2. Look at **Events** for changes in places like `/etc`, `/boot` or `C:\Windows\System32`.
3. Compare each change with your change records and update times.
4. Do you need a new scan now? On the Wazuh server:

```bash
sudo /var/ossec/bin/agent_control -r -u <agent-id>
```

A change that nobody can explain, for example in `sudoers`, SSH or sign-in settings, isn't only a finding. Follow [Incident Handling](../../incident-handling/index.md), and don't change the server first.

## Write the Report

1. One page for managers: what was checked, the biggest risks, and what you need from them.
2. For each finding: systems, proof, risk, fix, owner and date.
3. **What you didn't check**, and why.
4. Let the system owners check the facts. They can correct facts, but not remove a finding because it looks bad.
5. Send it only to the people who need it.

## Follow the Findings

- Use a ticket for each finding, with limited access
- Agree dates with [How Fast to Fix](../../vulnerability-management/index.md#how-fast-to-fix)
- Close it only after **someone else** has checked the fix
- If the date passes, go to the manager named in your policy
- Accepting a risk needs a name, a reason and an end date

## Verify

- [ ] Every system on the list was checked, or is named as not checked
- [ ] Each finding has proof, an owner and a date
- [ ] The results are in the protected folder, and copies elsewhere are deleted
- [ ] Temporary accounts and firewall openings for the audit are removed

## See also

- [Security Audit](../index.md)
- [Security Audit FAQ](faq.md)
- [Palo Alto Networks: view policy rule usage](https://docs.paloaltonetworks.com/pan-os/11-1/pan-os-admin/monitoring/view-policy-rule-usage)
- [Microsoft: certutil](https://learn.microsoft.com/windows-server/administration/windows-commands/certutil)
- [Wazuh: file integrity monitoring](https://documentation.wazuh.com/current/user-manual/capabilities/file-integrity/interpreting-fim-module-analysis.html)
