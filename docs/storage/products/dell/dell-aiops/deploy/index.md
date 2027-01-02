---
tags:
  - dell
  - deployment
search:
  boost: 1.5
description: "Set up Dell AIOps (formerly CloudIQ): deploy the gateway, connect each type of system, turn on monitoring, and check that data arrives."
---
# Dell AIOps — Initial Setup

<div class="kb-summary">
Deploy the gateway, connect your systems, turn on cloud monitoring on each one, and check that the data arrives.

*Applies to: Dell AIOps (formerly CloudIQ), Secure Connect Gateway 5.x*
</div>

!!! note "The name has changed twice"
    CloudIQ became **APEX AIOps Infrastructure Observability**, and is now **Dell AIOps**. Your storage system's screens may still show an older name.

```d2
direction: down
plan: "Plan: systems, contracts, approval"
gw: "Deploy the gateway"
reg: "Register it with Dell"
con: "Connect each system"
on: "Turn on cloud monitoring on the system"
chk: "Check the data arrives"
ale: "Set up alerts for each person"
plan -> gw -> reg -> con -> on -> chk -> ale
```

## Before you begin

- **Security approval:** data about your systems leaves your site. Get approval, and decide whether Dell may connect remotely
- **Contracts:** each system needs a valid ProSupport (or higher) contract. Dell AIOps then costs nothing extra
- **Dell account:** a business account linked to your company's site, with the Admin or Standard role
- **Firewall:** the rules on the [Ports](../architecture/ports.md) page are in place
- **List:** an approved list of the systems to connect
- **Changes:** this changes each system's support settings, so follow your change process

## Oldest Versions That Work

| System | Needs at least |
|---|---|
| PowerMax/VMAX | Unisphere 9.0.1.6 |
| PowerStore | PowerStoreOS 1.0.0.0.5.109 |
| Unity XT family, UnityVSA Professional | Unity OE 4.1 |
| PowerScale/Isilon | OneFS 9.0.0.0 |
| PowerFlex | Software 3.6, or PowerFlex Manager 3.7 |
| XtremIO | XMS 6.2.1 |
| SC Series | 7.3 |
| PowerVault | ME4: GT280R004. ME5: any |
| PowerProtect DD | DDOS 7.4.0.5 (7.6 for performance data) |
| PowerProtect Data Manager | 19.1 |
| VxRail | 4.5.215, 4.7.001 or 7.0.000 |
| PowerEdge | OpenManage Enterprise 3.7, or Dell Connectivity Client on newer servers |
| Connectrix | Brocade FOS 8.2.1a. Cisco NX-OS 8.2(2), but not 8.3(1) |
| PowerSwitch | OS10 10.5.3, or Enterprise SONiC 4.1 |
| VMware | ESXi 5.5 |

These are the lowest versions Dell AIOps can read, **not** versions to stay on. Some features need newer ones.

## Size the Gateway

From the version 5.x support matrix. Check the one for your version.

| Systems | Processor cores | Memory | Disk |
|---|---|---|---|
| 1 to 50 | 4 | 16 GB | 140 GB |
| 51 to 4,250 | 8 | 16 GB | 140 GB |

It runs on VMware ESXi or Microsoft Hyper-V. Dell prefers **two or more gateways** for high availability. Check in each product's guide how it uses a second one.

## Deploy the Gateway

1. Download the virtual edition from Dell's support site, and check the file's checksum
2. Create an **access key** and PIN on the support site. The key lasts **7 days**
3. Deploy the file on your hypervisor. Set the address, DNS, time server and root password
4. Start it, and wait for it to finish
5. Go to `https://<gateway>:5700`. **Use port 5700**, not 9443
6. Create the admin account. There's no default password to look for
7. Set up the proxy if you use one, then register with the access key and PIN
8. Add your contacts and email server
9. If you need to approve remote sessions, set up Policy Manager on a **separate server**, and change its default password

## Connect Each System

**How you do it depends on the type:**

| Set up on the storage system itself | Added in the gateway |
|---|---|
| PowerStore, PowerScale, Unity | PowerMax 2000 and 8000, VMAX3 |
| PowerMax 2500 and 8500, PowerFlex, VxRail | RecoverPoint, vCenter |

1. Check the type in Dell's User's Guide
2. **Set up on the system:** open its support settings, choose to connect through a gateway, and enter the gateway's address
3. **Added in the gateway:** open **Devices** and add it. Use an account with only the rights Dell's guide asks for
4. Check that it's on the gateway's **Devices** page

## Turn On Cloud Monitoring

**Connecting to the gateway may not be enough.** Each system must also be allowed to send data to Dell AIOps:

| System | Where to turn it on |
|---|---|
| PowerStore 4.0 and later | **Settings > Support > Support Connectivity**, Connection Type tab: tick **Connect to APEX AIOps Observability** |
| PowerStore before 4.0 | **Settings > Support > SupportAssist**: tick **Connect to CloudIQ** |
| PowerMax/VMAX | Unisphere: **Settings > Management > CloudIQ**, then **Send data to CloudIQ** |
| Unity XT | **Settings > Support Configuration > APEX AIOps Infrastructure Observability**: tick the option to send system data |
| PowerScale | On by default. Check **Cluster management > General Settings > Remote support** |
| XtremIO | **XMS > Notifications > CloudIQ Reporting**: set **Report Data to CloudIQ** to YES |
| PowerFlex Manager 4.0 and later | Set up SupportAssist, and turn on **Connect to APEX Observability** (called **Dell AIOps** from 4.8) |
| PowerProtect DD | DD System Manager: **Maintenance > Support**, Configuration tab. Enable **Share data with APEX AIOps Observability** |
| VxRail | Connect through the gateway, and join the **Customer Improvement Program**. Dell recommends the Medium level |

**A few need another step or tool:**

- **SC Series:** turn on SupportAssist. Then, in Dell AIOps, open **Admin > Connectivity** and choose **Add SC Series**. You need the serial number, service tag and Storage Center version
- **PowerVault:** turn on SupportAssist, and tick **Enable CloudIQ** or **Enable APEX AIOps Observability**. Then choose **Add PowerVault** on the same page. You need the WWN, service tag and firmware version
- **PowerEdge:** use OpenManage Enterprise. Versions before 4.0 need the CloudIQ plug-in; from 4.0 it's built in. Many 15th to 17th generation servers can use Dell Connectivity Client instead
- **vCenter, Connectrix and PowerSwitch:** use the Collector (below)

## Set Up the Collector

1. In Dell AIOps, open **Admin > Collectors** and download the Collector. It's a small virtual machine
2. Deploy it on a management network, then open `https://<collector>` in a browser
3. Change its admin password. See [Security](../security/index.md#dell-aiops-collector)
4. Enter the gateway's details, then add vCenter with a **read-only** account
5. Add the switches. Their REST API must be on: Dell gives `mgmtapp --enable rest` for Brocade, `feature nxapi` for Cisco, and `rest api restconf` for OS10. These **change the switch**, so use a change window and check your switch guide first
6. For PowerSwitch, Dell recommends an account with `netoperator` rights
7. Check its status in **Admin > Collectors**

## Check the Data

1. Sign in at `https://aiops.dell.com`
2. Go to **Monitor > Infrastructure**
3. Compare the systems with **your own list**. Something missing won't raise an alarm. [This script](../operations/health-checks.md#find-missing-systems) compares two lists
4. Check each system's **Last Contact Time**. Dell says a storage system usually appears within an hour. Data from a Collector can take up to 24 hours
5. If one is missing, use [Diagnostics](../troubleshooting/diagnostics.md)

## Set Up Users and Alerts

1. **Roles:** in **Admin > Identity Management**, give people only what they need. See [Security](../security/index.md#roles)
2. **Which systems people see:** each person can filter systems in **Admin > Settings > Sites and Systems**. The filter also hides emails for those systems
3. **Emails:** each person chooses their own in **Admin > Settings > Notifications**. There's no shared list
4. **Team tools:** use a webhook. See [Integration](../architecture/integrations.md)

## Verify

- Every system on your list is in Dell AIOps, with a recent Last Contact Time
- A test alert from a storage system reached Dell **and** your team
- Everyone who needs emails has chosen them, and each webhook has passed **Test Webhook**
- You still have a way to watch the systems if the gateway fails

!!! note "Where these facts come from"
    Dell's white paper H15691.13 (September 2026), and Dell's *Secure Connect Gateway 5.x* guides (excerpts and a copy of the support matrix). Screens change between versions, so check Dell's guide for yours. Nothing here was run on a real system.

## See also

- [Procedures](../operations/procedures.md)
- [Ports](../architecture/ports.md)
- [How It Works](../architecture/how-it-works.md)
- [Gateway operations](../../secure-connect-gateway/operations/index.md)
