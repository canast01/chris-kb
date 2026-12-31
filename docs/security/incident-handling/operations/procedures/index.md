---
tags:
  - operations
  - security
search:
  boost: 1.5
description: "Handle a security incident step by step: declare it, isolate systems, save evidence, block accounts, remove the attacker, restore, and review."
---
# Incident Handling — Procedures

<div class="kb-summary">
Handle a security incident from the first call to the review. For an outage without an attacker, use your normal outage process.

*Applies to: Windows Server 2016 and later, Red Hat Enterprise Linux 8 and 9, Ubuntu LTS, VMware vSphere 8 and 9, and NSX*
</div>

## Before you begin

- **The security lead decides.** These steps help you do what they ask. They don't replace your incident plan
- **Use a clean computer and a clean admin account.** If you sign in to an affected server with a powerful account, the attacker may steal it
- **Talk outside the affected systems**, for example by phone
- **Write everything down**, with the time and time zone: what you saw, what you did, who decided

```d2
direction: down
a: "Declare it, name one leader"
b: "Isolate"
c: "Save evidence"
d: "Block accounts"
e: "Look for more affected systems"
f: "Found more?" {shape: diamond}
g: "Remove the attacker,\nclose the way in"
h: "Restore, change passwords,\nwatch closely"
i: "Review"
a -> b
b -> c
c -> d
d -> e
e -> f
f -> b: yes
f -> g: no
g -> h
h -> i
```

## Declare the Incident

1. Choose a level from the [table](../../index.md#how-serious-is-it). In doubt, take the higher one.
2. Name **one** person who leads. Others: a technical lead, someone who writes the log, and someone who talks to management.
3. Open a call or a chat on a system that isn't affected.
4. Open a ticket with little detail and **few readers**. The attacker may read tickets too.
5. Tell legal early if personal, customer or card data may be affected. See [the deadlines](../../index.md#who-must-be-told-and-when).

```text
SECURITY INCIDENT - P1
Time: 14:05 UTC
What we know: files on FILE01 are being encrypted
Leader: <name>, <phone>
Call: <number>
Don't use company mail or chat for this. Don't restart anything.
Next update: 14:35 UTC
```

## Isolate

**Which comes first, isolating or evidence?** If the attack is spreading, isolate first. If it's quiet, the security lead may want memory saved first, or may want to disconnect all affected systems at the same moment, so that the attacker isn't warned.

!!! warning "This stops the service"
    Tell the owner. Be extra careful with domain controllers, DNS, storage and hypervisors: many other systems stop with them.

| Method | How | Good to know |
|---|---|---|
| Security software | For example, in Microsoft Defender: open the device, then **Isolate device** | Often the best choice: the server stays connected to Defender, so you can still investigate |
| Virtual machine | vSphere Client: **Edit Settings**, open each network adapter, clear **Connected** and **Connect At Power On** | Do it for **every** adapter. The VM keeps running, and its memory stays |
| NSX | Put the VM in a quarantine group used by a prepared policy | See below |
| Network switch | The network team turns off the port or moves it to a quarantine VLAN | Never do this to an ESXi host's port to isolate one VM: it hits all VMs on the host |
| Cable | Pull it, and turn off Wi-Fi | Works when nothing else does |

**For NSX, prepare this before an incident:** a group that contains VMs with a quarantine tag, and a policy in the **Emergency** category with **two** drop rules:

- From the quarantine group to any
- From any to the quarantine group

One rule alone leaves the other direction open. If you need access for evidence, put a narrow allow rule above them. Check that the VM isn't on the firewall's exclusion list, and that connections that were already open have stopped.

**Many systems at once?** CISA advises taking the network offline at the switch. **Turn a computer off only if you can't disconnect it.** What was in memory is then lost.

**Check it:** from another system, try to reach the isolated one with IPv4 and IPv6. Look in the firewall log for traffic from its address.

**Protect your backups now.** Disconnect the backup server from the affected network if you can, pause jobs that delete old copies, and check that nobody has deleted anything.

## Save Evidence

Take first what disappears first: memory, then connections and processes, then disks, then logs that are stored elsewhere.

**Never save evidence on the affected disk.** That can overwrite deleted files. Use a separate drive or a protected share. In the examples it's `E:\` and `/mnt/evidence`.

**A virtual machine: use a snapshot with memory.** You don't have to sign in to the VM, so the attacker sees less.

1. Check free space on the datastore. The snapshot needs about as much as the VM's memory, and it grows afterwards.
2. In the vSphere Client, open the VM's **Snapshots** tab, then **Take Snapshot**. Select **the virtual machine's memory**. Don't use quiescing. The VM pauses for a moment.
3. Copy the snapshot's `.vmsn` and `.vmem` files **and** the disks to the evidence storage.
4. Never revert to this snapshot on the original VM. A snapshot isn't a backup: remove it when the security lead agrees.

**A physical Linux server:** run a tested copy of AVML from the evidence drive.

```bash
sudo /mnt/evidence/avml acquire /mnt/evidence/host01.lime
```

It doesn't work if the kernel's *lockdown* feature is on. Older versions don't have the word `acquire`. Every tool you run changes the memory a little, so write down what you ran.

**Processes, connections and logs:**

```powershell
# Windows. Run as administrator. E: is the evidence drive
Get-Date -Format o | Out-File E:\time.txt
Get-CimInstance Win32_Process |
  Select-Object ProcessId, ParentProcessId, Name, CreationDate, CommandLine |
  Export-Csv E:\processes.csv -NoTypeInformation
Get-NetTCPConnection | Export-Csv E:\connections.csv -NoTypeInformation
wevtutil epl Security E:\Security.evtx
wevtutil epl System E:\System.evtx
Get-FileHash E:\* -Algorithm SHA256 | Export-Csv "$HOME\hashes.csv" -NoTypeInformation
```

```bash
# Linux. /mnt/evidence is a separate drive
sudo -i
cd /mnt/evidence
date --iso-8601=seconds > time.txt
ps -eo pid,ppid,user,lstart,cmd > processes.txt
ss -tunap > connections.txt
journalctl --no-pager -o export > journal.export
tar -cpf varlog.tar /var/log
sha256sum * > /root/evidence-hashes.txt
```

A compromised server can lie: attackers sometimes replace tools or hide processes. Compare with the security software and the firewall.

**For every item, record** who took it, when, from where, its SHA-256 hash, and who had it since. Work on a copy, never on the original.

**In the cloud or with an EDR tool,** use its own function. Defender has **Collect investigation package**.

## Block Accounts

1. Block the account and end its sessions. The commands are in [A Suspicious Sign-In](../../../security-monitoring/operations/index.md#a-suspicious-sign-in).
2. **Service account?** Ask the owner what stops when you block it. If it must stay on, change its password and limit where it can sign in.
3. Change every password, key and token that was stored on or typed into the affected system. In CyberArk, use **Change** for accounts it manages.
4. Signing a user out of Windows with `logoff` isn't enough. It doesn't end cloud sessions or make a stolen password useless.
5. **Was a domain controller or a domain admin account affected?** Treat the whole domain as affected, and get expert help. The plan will include changing the `krbtgt` password **twice**. Wait at least 10 hours between the two, or longer if your ticket lifetime is longer. All users and computers can notice this, so don't do it on your own.

## Find Everything That Is Affected

Do this **before** you remove anything. If you clean one server while the attacker still sits on another, they come back.

1. Take the signs you have found: addresses, file hashes, account names, program names.
2. Search for them in **all** logs and in the security software, not only on this server.
3. Look at where the affected accounts signed in.
4. Look for ways to come back:

```powershell
# New services, tasks, users and admins since a date
$since = Get-Date '2026-12-01'
Get-WinEvent -FilterHashtable @{ LogName='System'; Id=7045; StartTime=$since } |
  Select-Object TimeCreated, Id, Message
Get-WinEvent -FilterHashtable @{ LogName='Security'; Id=4697,4698,4720,4728,4732,4756,1102; StartTime=$since } |
  Select-Object TimeCreated, Id, Message
```

```bash
# Files changed since a date, users with full rights, and SSH keys
sudo find /etc/systemd/system /etc/cron* /var/spool/cron -type f -newermt 2026-12-01 -ls
awk -F: '$3 == 0' /etc/passwd
sudo find /root /home -name authorized_keys -exec ls -l {} +
```

An empty result proves little. Logs can be deleted and file dates can be changed. A *cleared* log (event 1102) is itself a warning.

5. Find **how** they got in. Until you know, assume they can do it again.

## Remove the Attacker

1. Agree on a time, and do it on all affected systems together.
2. **Rebuild** affected servers from a clean installation. Cleaning is only for harmless cases that you fully understand. A virus scan without findings doesn't prove that a server is clean.
3. Close the way in: install the update, turn off the exposed service, or fix the setting.
4. Remove accounts, keys, app permissions and rules that the attacker made.
5. Block their addresses and domains. This helps for a while only, because they change.

Keep the evidence. Don't delete the old disks until the security lead **and** legal agree.

## Restore

1. Find out when the attacker **first** got in. That's often weeks before anyone noticed.
2. Choose a backup from before that date. **A backup from later can bring the attacker back.** If you need newer data, restore only the data to a newly built server, and scan it.
3. Restore into a separate network first. Scan, install updates, and check settings.
4. Give it **new** passwords, keys and certificates.
5. Reconnect in steps, most important first. Remove the isolation for one system at a time.
6. Let the owner test the service.
7. Turn accounts on again only with a new password and checked MFA methods.
8. **Watch closely for weeks, not minutes.** Add alerts for the signs you found.

`sfc /scannow` checks Windows system files. It doesn't show that a server is free of attackers.

## Review

Meet within about two weeks, while people remember. Ask what happened, not who is to blame.

- When did it start, when did we notice, and when did we stop it?
- What helped, and what slowed us down?
- What would have stopped it, or shown it sooner?
- Which steps, phone numbers or permissions were wrong?

Give every action an owner and a date, and check that it gets done.

**The report** has a short summary without technical words, a timeline in UTC, what was affected, the cause, what you did, and what will change. It describes your weak points, so **store it where few people can read it**. Ask legal before you send it to anyone outside.

## Verify

- [ ] Isolation was tested from another system, with IPv4 and IPv6
- [ ] Evidence is stored elsewhere, with hashes and a record of who had it
- [ ] You know how the attacker got in, and that way is closed
- [ ] All affected accounts have new passwords, and their sessions were ended
- [ ] Legal has confirmed that everyone who must be told was told in time
- [ ] The new alerts have been quiet for the agreed time

## See also

- [Incident Handling](../../index.md)
- [Incident Handling FAQ](../faq.md)
- [Authentication Failures](../../../troubleshooting/authentication-failures/index.md)
- [Microsoft: response actions on a device](https://learn.microsoft.com/defender-endpoint/respond-machine-alerts)
- [Microsoft: reset the krbtgt password](https://learn.microsoft.com/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-reset-the-krbtgt-password)
- [Broadcom: snapshots to memory dumps](https://knowledge.broadcom.com/external/article/181598/converting-a-vmware-virtual-machine-snap.html)
- [AVML](https://github.com/microsoft/avml)
- [RFC 3227: evidence collection](https://www.rfc-editor.org/info/rfc3227)
