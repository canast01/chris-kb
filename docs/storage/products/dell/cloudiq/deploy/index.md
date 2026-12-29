---
tags:
  - dell
  - deployment
search:
  boost: 1.5
description: "Set up CloudIQ (Dell AIOps): deploy Secure Connect Gateway, connect storage systems, turn on cloud monitoring and check the data."
---
# CloudIQ — Initial Setup

<div class="kb-summary">
Deploy the gateway, connect your systems, turn on cloud monitoring on each one, and check that the data arrives.

*Applies to: CloudIQ (Dell AIOps), Secure Connect Gateway 5.x*
</div>

!!! note "The name has changed"
    CloudIQ is now called **Dell AIOps**. For a while it was also called APEX AIOps Infrastructure Observability. Older screens and guides use the old names.

```d2
direction: down
plan: "Plan: systems, contracts, approval"
gw: "Deploy the gateway"
reg: "Register it with Dell"
con: "Connect each storage system"
on: "Turn on cloud monitoring on the system"
chk: "Check the data arrives"
ale: "Set up alerts for each person"
plan -> gw -> reg -> con -> on -> chk -> ale
```

## Before you begin

- **Security approval:** data about your systems leaves your site. Get approval, and decide whether Dell may connect remotely
- **Contracts:** each system needs a valid Dell support contract
- **Dell account:** a business account linked to your company's site
- **Firewall:** the rules on the [Ports](../architecture/ports.md) page are in place
- **List:** an approved list of the systems to connect

## Size the Gateway

From the version 5.x support matrix. Check the one for your version.

| Systems | Processor cores | Memory | Disk |
|---|---|---|---|
| 1 to 50 | 4 | 16 GB | 140 GB |
| 51 to 4,250 | 8 | 16 GB | 140 GB |

It runs on VMware ESXi or Microsoft Hyper-V. Dell prefers **two or more gateways** for high availability.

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

**Connecting to the gateway may not be enough.** Each system must also be allowed to send data to the cloud service.

- **PowerStore:** the support settings have a checkbox to connect to the cloud service
- **Unity:** it depends on the software version. See the Unity guide for yours
- **Others:** look for CloudIQ, APEX AIOps or Dell AIOps in the support settings

**VMware, Connectrix and PowerSwitch** use a separate virtual machine called the **Collector**. It needs a **read-only** vCenter account, and sends its data through a gateway.

## Check the Data

1. Sign in to the CloudIQ web page
2. Go to **Monitor > Infrastructure**
3. Compare the systems with **your own list**. Something missing won't raise an alarm
4. Check each system's **Last Contact Time**. Data from a Collector can take up to 24 hours
5. If one is missing, use [Diagnostics](../troubleshooting/diagnostics.md)

## Set Up Alerts

Each person chooses their own emails in **Admin > Settings > Notifications**. There's no shared list. For a team tool such as ServiceNow, use a webhook. See [Integrations](../architecture/integrations.md).

## Verify

- Every system on your list is in CloudIQ, with a recent Last Contact Time
- A test alert from a storage system reached Dell **and** your team
- Everyone who needs emails has chosen them
- You still have a way to watch the systems if the gateway fails

!!! note "Where these facts come from"
    Dell's *Secure Connect Gateway 5.x* guides (excerpts and a copy of the support matrix) and Dell's CloudIQ white paper (H15691). Screens change between versions, so check Dell's guide for yours. Nothing here was run on a real gateway.

## See also

- [Procedures](../operations/procedures.md)
- [Ports](../architecture/ports.md)
- [How It Works](../architecture/how-it-works.md)
- [Gateway operations](../../secure-connect-gateway/operations/index.md)
