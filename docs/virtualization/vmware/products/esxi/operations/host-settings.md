---
tags:
  - esxi
  - operations
  - vmware
  - vsphere-8
description: "Set the time, log server, SNMP, Active Directory, root password, lockdown mode and Quick Boot on an ESXi host, and install a patch offline."
---
# ESXi — Host Settings

<div class="kb-summary">
Time, logs, monitoring, sign-in, lockdown mode and offline patches.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

## Before you begin

- **Access:** *Administrator* on the host in vCenter. For `esxcli`, SSH to the host
- **One host first:** do it there, check it, then do the next
- **Notes:** save what you see before and after
- **Many hosts?** Don't set them one by one. Use [one configuration for the cluster](../architecture/design-standards.md#one-configuration-for-the-cluster)

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
h: "ESXi host"
t: "Time server"
l: "Log server"
m: "Monitoring"
h -> t: "UDP 123"
h -> l: "TCP 1514"
h -> m: "UDP 162"
```

## Set the Time

Use the same time servers as vCenter.

```bash
esxcli system ntp set --server=ntp1.example.com --server=ntp2.example.com
esxcli system ntp set --enabled=true
esxcli system ntp test
```

In vCenter: host → Configure → **Time Configuration**.

## Send Logs to a Server

```bash
esxcli system syslog config set --loghost='ssl://logs.example.com:1514'
esxcli system syslog reload
esxcli network firewall ruleset set --ruleset-id=syslog --enabled=true
esxcli system syslog mark --message="log test"
```

Now look for *log test* on the server. Nothing there? Check the port, and for `ssl://` whether the host trusts the certificate.

| Start of the address | Default port | |
|---|---|---|
| `ssl://` | 1514 | Encrypted. The best choice |
| `tcp://` | 1514 | Plain text |
| `udp://` | 514 | Plain text, and lost messages aren't noticed |

Use five servers or fewer, separated by commas. Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/esx-installation-and-setup/installing-and-setting-up-esxi/setting-up-esxi/configuring-system-logging/esxi-syslog-options.html).

## Set Up SNMP

Use **version 3**. In versions 1 and 2, anyone on the network can read the password (*community*).

```bash
# 1. Turn on passwords and encryption
esxcli system snmp set --authentication=SHA1 --privacy=AES128
# 2. Make the codes. The two files each hold one password, at least 7 characters
esxcli system snmp hash --auth-hash=/tmp/auth.txt --priv-hash=/tmp/priv.txt
# 3. Add the user with the two codes from step 2
esxcli system snmp set --users=monitor/<authhash>/<privhash>/priv
# 4. Where to send alarms. The default port is 162
esxcli system snmp set --v3targets=nms.example.com@162/monitor/priv/trap
# 5. Start and test it, then delete the password files
esxcli system snmp set --enable=true
esxcli system snmp test
rm /tmp/auth.txt /tmp/priv.txt
```

Then limit the `snmp` [firewall rule](network.md#change-a-firewall-rule) to your monitoring server. Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-monitoring-and-performance/snmp-and-vsphere/configure-snmp-for-esx-esxi/configure-esxi-for-snmp-v3.html).

## Join Active Directory

!!! danger "The group ESX Admins"
    Before 8.0 U3, **every member of a domain group called *ESX Admins* was administrator on the host**. Attackers used this to encrypt whole companies (CVE-2024-37085). Update to 8.0 U3 or newer **before** you join a host, or change the three settings in [KB 369707](https://knowledge.broadcom.com/external/article/369707).

**Do you need it?** Usually not: people sign in to vCenter, not to the hosts.

1. Check that DNS, time and the full host name are right.
2. Host → Configure → System → **Authentication Services → Join Domain**.
3. Enter the domain, and an account that may add computers.
4. **From 8.0 U3:** also start the service `lwisOomCheck`, under Configure → System → **Services**.
5. Give your own admin group a role on the host, and test it.

There's no `esxcli` command for this. Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/using-active-directory-to-manage-esxi-users/add-a-host-to-a-directory-service-domain-flex.html).

## Change the Root Password

vCenter doesn't use root for its work, so the host stays connected ([KB 411664](https://knowledge.broadcom.com/external/article/411664)). But backup, monitoring or scripts may use it. Ask first. **Was the password exposed?** Then the security team leads.

1. Make a **different password for each host**, and save it in the password vault.
2. Sign in to the host, and **keep this session open**.
3. Run the command. Type the password only when it asks:

```bash
passwd root
```

4. Test the new password in a **second** session, before you close the first.
5. Test the tools that use it. Then do the next host.

If the command fails, don't restart the host. Its start disk may be broken: see [Common Issues](../troubleshooting/common-issues.md).

## Turn On Lockdown Mode

Then nobody can sign in to the host directly. All work goes through vCenter.

| | Normal | Strict |
|---|---|---|
| Console of the server (DCUI) | Works for people in `DCUI.Access` | Off |
| If vCenter is lost | Sign in at the console, and turn it off | **No way in**, unless SSH or the shell is on **and** there are exception users. Otherwise you must reinstall the host |

**Choose Normal**, unless a rule forces you to use Strict.

1. Find the tools that sign in to the host directly, such as backup or hardware monitoring. Put only these accounts under **Exception Users**. Not people.
2. Check `DCUI.Access` under *Advanced System Settings*. It should contain your emergency account. **Test it at the console.**
3. Host → Configure → **Security Profile → Lockdown Mode → Edit → Normal**.
4. Test vCenter, backup, monitoring and the console. Then do the next host.

Everybody else who is signed in with SSH is thrown out at once. See [Access Control](../security/access-control.md) and [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html).

```powershell
# Look only
Get-VMHost | Select-Object Name, @{N='Lockdown';E={$_.ExtensionData.Config.LockdownMode}}
```

## Use Quick Boot

With Quick Boot, ESXi restarts without the long hardware check of the server. It works only on some servers and drivers.

```bash
/usr/lib/vmware/loadesx/bin/loadESXCheckCompat.py
```

- It says whether the host can do it, and if not, why
- **A security chip (TPM) is fine from 8.0 U1**, but Intel TXT must be off. In older versions, the TPM must be off too
- You turn it on in vCenter, for updates: Lifecycle Manager → **Settings → Images → Edit → Quick Boot**. In 8.0 it's on by default
- If a host can't do it, it just restarts the normal way

Source: [KB 312153](https://knowledge.broadcom.com/external/article/312153).

## Install a Patch Offline

For a single host without vCenter. In a cluster, use [an image](install-upgrade.md#update-a-cluster).

1. Put the host in [maintenance mode](procedures.md#put-a-host-in-maintenance-mode).
2. Upload the file (`…-depot.zip`) to a datastore.
3. Look up the name of the profile. Choose the one that ends in `-standard`:

```bash
esxcli software sources profile list --depot=/vmfs/volumes/<datastore>/<depot>.zip
```

4. Try it without changing anything, then do it:

```bash
esxcli software profile update --depot=/vmfs/volumes/<datastore>/<depot>.zip --profile=<profile> --dry-run
esxcli software profile update --depot=/vmfs/volumes/<datastore>/<depot>.zip --profile=<profile>
```

5. Restart the host, and check `esxcli system version get`.

Use `update`, not `install`: *install* can remove the drivers of your server maker.

## Verify

- [ ] `esxcli system ntp test` is fine
- [ ] The test message arrived on the log server
- [ ] The test alarm arrived in monitoring
- [ ] Backup and monitoring can still sign in
- [ ] You can still sign in, in the way that you planned for emergencies

## See also

- [ESXi — Hardening](../security/hardening.md)
- [ESXi — Procedures](procedures.md)
- [ESXi — Design Standards](../architecture/design-standards.md)
