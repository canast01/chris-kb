---
tags:
  - san
  - operations
description: "Add a SAN fabric, make aliases, zones and VSANs, update MDS switches and replace a failed node in Nexus Dashboard 4.3.1."
---
# Cisco Nexus Dashboard — Procedures

<div class="kb-summary">
Step-by-step tasks for SAN fabrics and for the cluster.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: down
a: "Save the switch settings"
b: "Change fabric A"
q: "All hosts have\nboth paths?" {shape: diamond}
c: "Change fabric B"
s: "Stop, and put A back"
a -> b -> q
q -> c: "Yes"
q -> s: "No"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** a Fabric Administrator for the changes
- **Changes:** **zoning and VSAN changes can cut hosts off from their storage.** Use an approved change window
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

- **One fabric at a time:** change A, check every host, and only then change B

## Add a SAN Fabric

First, make an account for Nexus Dashboard on every switch, with SNMPv3 and SSH. Use the same one on all switches of the fabric.

1. **Manage > Fabrics**, then **Actions > Add Fabrics**
2. Enter a **Fabric Name**. Include the site and the letter, such as `dc1-fabric-a`
3. For **Fabric Seed Switch Type**, choose **Cisco**
4. For **Fabric Seed Switch**, enter the `mgmt0` address or DNS name of one switch
5. Turn on **SNMPv3/SSH**, and choose the authentication and privacy setting
6. Enter the account, or a CyberArk key in the **Credential store** tab
7. Save, and wait for the switches to appear

**Verify:** the number of switches is right, and they can all be reached. More: [Creating SAN fabrics](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/creating-editing-san-fabrics.html).

## Add a Device Alias

An alias is a name for a WWN, such as `esxi01-hba0`.

1. **Manage > Fabrics**, and double-click the fabric
2. In the device aliases, choose **Actions > Add device alias**
3. Enter the name beside the right WWN. **Compare the WWN with the host itself**
4. **Save**, then **Apply**

More: [SAN fabric overview](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/understanding-fabric-overview-for-san-fabrics.html).

## Add a Zone

First, save the current settings on a switch:

```bash
show zoneset active vsan <number>
copy running-config startup-config
```

Keep the output of the first command. It shows how things were.

1. **Manage > Zoning**. Choose **Regular**, the fabric, the VSAN and the switch
2. If the fabric has a **lock** icon, stop. Someone else is changing it
3. Choose the active zoneset, then **Actions > Edit zones & members**
4. **Actions > Create new zone**, and give it a name
5. Add one host port and its storage ports, with **Add existing members**
6. Select the zone, and choose **Add to zoneset**
7. Go back to the zonesets, and choose **Activate**

!!! danger "Read the Zoneset Differences page"
    Before it activates, Nexus Dashboard shows what will change. **You should see only your new zone.** If zones disappear, **cancel**. The list isn't the same as what's active, and hosts would lose their storage.

8. With enhanced or smart zoning, also choose **Actions > Changes > Commit changes**

**Verify:** the zone is in **Analyze > Active Zones**, both members are online, and the host sees its storage. More: [Configuring zoning](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/configuring-zoning.html).

**Roll back:** remove your zone from the zoneset, and activate it again. Read the differences this time too.

## Create a VSAN

1. **Manage > Fabrics**, and double-click the fabric
2. **VSANs > Actions > Create VSAN**
3. Follow the steps: number and name, switches, attributes, domain, ports
4. **Don't create it suspended.** Nexus Dashboard doesn't manage suspended VSANs

!!! danger "Moving a port cuts the host off"
    A port that moves to another VSAN loses its zones at once. Only choose ports that aren't in use.

## Update MDS Switches

1. Choose the version. On 6 August 2026, Cisco [recommended](https://www.cisco.com/c/en/us/td/docs/switches/datacenter/mds9000/sw/b_MDS_NX-OS_Recommended_Releases.html) NX-OS **9.4(5)**. Check that your storage vendor supports it
2. Read the release notes for the path from your version. You may need a step in between
3. Save the settings of each switch to another system
4. **Manage > Fabric Software > NX-OS/IOS-XE > Images > Actions > Upload**
5. Put the switches in an update group. **Never put A and B in the same group**
6. **Prepare** copies and checks the image, and restarts nothing
7. **Install Update** changes the switch. Do this in the change window

!!! note "Check this on your own system first"
    MDS is in Cisco's list of image types, but the excerpts that we read describe these steps for LAN fabrics. If you don't see your SAN fabric there, use the [MDS steps](../../mds/operations/index.md).

More: [Fabric software](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/managing-your-fabric-software.html).

## Restart a Node

1. `acs health` must be clean on every node
2. On **one** node, run `acs reboot`
3. Wait until `acs health` is clean on every node again
4. Only then do the next one

## Replace a Failed Node

At least two primary nodes must be healthy.

**With a standby node:**

1. Turn the failed node **off**
2. **Admin > System Status > Nodes**
3. Beside the inactive node, choose **… > Failover**
4. Choose the standby node, and **Save**
5. Wait. It can take 10 minutes

**Without a standby node:** follow [Common Issues](../troubleshooting/common-issues.md#a-node-has-failed).

**Two primary nodes down:** call Cisco. Don't try anything yourself.

## Verify

After every change:

- Every host still has a path in fabric A **and** in fabric B
- `acs health` is clean on every node
- There are no new critical or major anomalies
- You saved the switch settings with `copy running-config startup-config`
- The change is in your change record

## See also

- [Backup and Restore](backup-restore.md)
- [Common Issues](../troubleshooting/common-issues.md)
- [Cisco MDS — Operations](../../mds/operations/index.md)
