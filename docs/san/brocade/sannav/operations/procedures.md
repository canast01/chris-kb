---
tags:
  - operations
  - san
description: "Add and rediscover fabrics, change zoning, update switch firmware, schedule reports and set up email alerts in Brocade SANnav 3.0.x."
---
# Brocade SANnav — Operations Procedures

<div class="kb-summary">
Add fabrics, change zoning safely, update firmware, schedule reports and set up email alerts.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: down
q: "What do you need to do?" {shape: diamond}
a: "Add a fabric"
z: "Take a snapshot, then change zoning"
f: "Update one fabric at a time"
r: "Schedule a report"
e: "Set up email alerts"
q -> a: "New switches"
q -> z: "Zoning"
q -> f: "Firmware"
q -> r: "Reports"
q -> e: "Alerts"
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** a SANnav login with the right role for the task. See [Access Control](../security/access-control.md)
- **Storage traffic:** SANnav manages the switches. If it's down, storage traffic normally keeps going
- **Changes:** zoning and firmware changes **can stop storage traffic**, so get approval first

!!! warning "Old commands and menus were removed"
    Older versions of this page had folders, commands and menu names that we couldn't find in Broadcom's guides. **Don't use saved copies.**

## Add a Fabric

You add a fabric through one switch, the **seed switch**. Pick it carefully:

- A director, if the fabric has one. With a **Base license**, SANnav can't manage directors
- The switch with the newest Fabric OS version
- One with Virtual Fabrics turned on, if the fabric uses them
- **Not** a switch in Access Gateway mode, because you'd only see that switch

Then:

1. Create an account for SANnav on the switches, with the **admin** role. Don't use `root` or `maintenance`. With Virtual Fabrics, it needs access to all of them, and the admin role for the chassis
2. Check that the [ports](../architecture/ports.md) are open, and that the delay to the switches is **100 ms or less**
3. Go to **SANnav > SAN Monitoring > Fabric Discovery**, and choose **+**
4. Enter the seed switch's address and login
5. Leave SNMP on automatic, unless your team set it up by hand. SANnav only uses **SNMPv3**
6. Choose **Next**. If asked, pick the logical fabrics. You can pick **up to four** from one seed switch
7. Open the new fabric and check that every switch is there. Give it a clear name, such as `DC1-Fabric-A`

!!! warning "One SANnav for each switch"
    Only one SANnav server can receive a switch's performance data. If two servers add the same switch, they can also overwrite each other's SNMP settings.

## Rediscover a Fabric

SANnav refreshes a fabric about every **15 minutes**. To do it now:

1. Go to **SANnav > SAN Monitoring > Fabric Discovery**
2. Open the arrow next to the fabric, and choose **Rediscover**

## Change Zoning

!!! danger "Zoning can cut off storage"
    A wrong zone configuration can disconnect **every host in the fabric**. Change one fabric at a time, and check that hosts have working paths through the other one first.

1. Check that nobody else is changing the zoning. SANnav is locked out while they are
2. In **Zoning**, take a **zone database snapshot**
3. Create an alias for each new host or storage port
4. Create the zone. Broadcom recommends one alias for each member. **Peer zones** suit one storage port with many hosts, because the hosts can't see each other
5. Add the zone to the **existing** zone configuration
6. **Compare** it with the active one. Only your change should be different
7. **Activate** it, then check the hosts

Some SANnav wizards **activate new zones straight away**, such as creating a zone from the host inventory. Don't use those outside an approved change.

## Update Switch Firmware

1. Check the supported path in Broadcom's *Fabric OS Target Path* document. Fabric OS can't always skip versions
2. Check that SANnav supports the new version. **Upgrade SANnav first** if it doesn't
3. For Fabric OS 10, switches need **secure syslog** and **secure switch mode**. SANnav blocks the update without them
4. Go to **SANnav > SAN Configuration > FOS Version Management**, and import the firmware file
5. Open the arrow next to one switch, and choose **Update**
6. Read the validation results. For a warning, open **Show Details**. **Stop if it says the switch will do a cold reboot or interrupt traffic**, unless that's in your approved plan
7. Finish and check one fabric before you start the other

See the [Fabric OS upgrade page](../../fabric-os/operations/install-upgrade.md).

## Schedule a Report

1. Go to **Dashboard & Reports > Templates**
2. Find the template and choose **Schedule**
3. Pick daily, weekly or monthly, and the time
4. Add email addresses if you want. [Email](#set-up-email-alerts) must work first
5. Turn on **Active**, then **Save**

To run it now, choose **Generate Report**. It appears under **Reports**, where you can export it as HTML and CSV. **SANnav deletes reports after 30 days**, so export the ones you need.

## Save a Topology View

1. Open **Topology**, and pick a fabric, switch, host or zone
2. Refresh it. The picture doesn't update by itself
3. Choose **Save**

## Set Up Email Alerts

There are three parts, and **you need all of them**:

1. **The mail server:** go to **SANnav > Services > SANnav Email Setup**. Enter the server, port and login, and choose **TLS**. Pick how often to send, choose **Test Email**, turn on **Enable**, then **Save**
2. **Your address:** open **User Preferences** and add your email address
3. **What to send:** in **User Preferences**, edit **Email Notifications**. Turn it on, add rules, and pick the switches

Send alerts to a shared mailbox, so that they still arrive when someone is away.

## Send Alerts to Another System

Go to **SANnav > Fault Management > SNMP and Syslog Management > Forwarding**, choose **+**, then **Syslog** or **SNMP Trap**. **Forwarded syslog isn't encrypted**, so keep it on a protected network.

## Verify

- Every switch in the fabric is reachable
- Hosts can still see their storage after a zoning or firmware change
- Test emails and reports arrive

## See also

- [Brocade SANnav — Common Issues](common-issues.md)
- [Fabric OS — Procedures](../../fabric-os/operations/procedures.md)
- [Brocade SANnav — Backup and Restore](backup-restore.md)
