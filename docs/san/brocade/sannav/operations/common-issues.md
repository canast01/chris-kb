---
tags:
  - operations
  - san
description: "Everyday Brocade SANnav problems: zoning changes that seem to do nothing, failed backups, old certificates, full session limits and restarts."
---
# SANnav — Operations Common Issues

<div class="kb-summary">
Everyday SANnav problems with zoning, backups, certificates, logins and restarts.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: down
q: "What went wrong?" {shape: diamond}
z: "Check the active zoning"
b: "Check the backup folder"
c: "Check the certificate"
l: "Check the sessions"
t: "Open the troubleshooting page"
q -> z: "Zoning"
q -> b: "Backup"
q -> c: "Browser warning"
q -> l: "Login"
q -> t: "Switch, alerts or charts"
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** a SANnav login, and the `sannavmgr` account on the server
- **Storage traffic:** SANnav manages the switches. If it's down, storage traffic normally keeps going
- **Changes:** get approval, and agree on a time, before you change anything

!!! warning "Old commands and menus were removed"
    Older versions of this page had folders, commands and menu names that we couldn't find in Broadcom's guides. **Don't use saved copies.**

For switches that SANnav can't find, missing alerts and empty charts, see [Troubleshooting](../troubleshooting/common-issues.md).

## A Zoning Change Did Nothing

1. Check that you **activated** the zone configuration. Saving it isn't enough
2. In SANnav, compare the saved zoning with the active zoning
3. On a switch in that fabric, look at what's really active:

```bash
cfgactvshow
cfgtransshow
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

4. If `cfgtransshow` shows an open change, someone else is editing the zoning. SANnav **can't change it until they finish**. Find that person. Don't cancel their work
5. If the zoning is right, scan for storage again on the host

SANnav can show Boot LUN, traffic isolation and target driven zones, but it **can't edit them**.

## The Firmware Version Looks Old

Check the switch itself:

```bash
firmwareshow
firmwaredownloadstatus
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

If the switch has the new version, SANnav will catch up. It refreshes about every **15 minutes**. To do it now, go to **SANnav > SAN Monitoring > Fabric Discovery** and choose **Rediscover**.

If the update is still running, leave it alone. Don't collect support files from that switch until it's done.

## A Scheduled Backup Didn't Run

1. Go to **SANnav > Services > SANnav Backup** and open **Outputs**
2. Check that **Backup Schedule** is turned on for that backup
3. Choose **Validate All Locations**. `sannavmgr` must be able to read and write there
4. Check the free space with `df -h`
5. If the folder is on another server, check that it's still mounted
6. Choose **Backup Now** to test it

## The Browser Shows a Certificate Warning

SANnav's own certificates last **13 months**. Check which one you have:

```bash
openssl s_client -connect <sannav-name>:443 -servername <sannav-name> </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

- If it has expired, or it's self-signed, [replace it](../security/encryption.md#replace-the-certificate)
- If the name is wrong, use the full name that's in the certificate
- **If you don't recognize the certificate, don't log in.** Tell the security team

## Login Failed, Service Is Not Available

SANnav is probably still starting. Wait a few minutes. A start can take **up to 15 minutes**. Also check that you aren't using a proxy, because SANnav doesn't support one for its web page.

## Too Many Sessions

SANnav allows **25 open sessions**, including scripts. Someone with **User Management** rights can log in and end the old ones. Then find the script that isn't logging out.

## SANnav Is Down After a Restart

SANnav starts by itself after a server restart **only if it was running before**. If it was stopped, start it from the [menu](cli-reference.md#open-the-sannav-menu) (choice **3**).

## Verify

- The same task now works
- No new alarms appeared
- The cause is written down

## See also

- [Brocade SANnav — Troubleshooting](../troubleshooting/common-issues.md)
- [Brocade SANnav — Procedures](procedures.md)
- [Fabric OS — Common Issues](../../fabric-os/troubleshooting/common-issues.md)
