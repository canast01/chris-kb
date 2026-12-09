---
tags:
  - dell
  - deployment
search:
  boost: 1.5
description: "Step-by-step guide to setting up Dell APEX AIOps, connecting storage arrays, enabling AI-driven recommendations, and configuring dashboards and capacity..."
---
# Dell APEX AIOps — Initial Setup

<div class="kb-summary">
Step-by-step guide to setting up Dell APEX AIOps, connecting storage arrays, enabling AI-driven recommendations, and configuring dashboards and capacity alerts.

*Applies to: Dell AIOps*
</div>

```d2
direction: right

how_systems_reach_dell_aiops: "How systems reach Dell AIOps" {shape: rectangle}
connect_and_check_your_systems: "Connect and check your systems" {shape: rectangle}
set_up_users_notifications_and_integ: "Set up users, notifications and integrations" {shape: rectangle}
validate: "Validate" {shape: rectangle}

how_systems_reach_dell_aiops -> connect_and_check_your_systems
connect_and_check_your_systems -> set_up_users_notifications_and_integ
set_up_users_notifications_and_integ -> validate
```

## Before you begin

- **Access:** a Dell AIOps account with the Admin or Standard role (every user needs one of them). Company
  administrators in MyService360 get Admin automatically unless SSO groups are enabled
- **Contract:** Dell AIOps is free for systems with a valid ProSupport (or higher) contract
- **Timing:** connecting a system changes its support connectivity settings, so follow your change process for each
  system
- **Logging:** record which systems you connected, and how (secure connect gateway, collector or onboarding page)

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691). Dell AIOps was called CloudIQ.

---

## How systems reach Dell AIOps

Dell AIOps is SaaS, hosted by Dell. You sign in at `https://aiops.dell.com`. There is nothing to install for the
portal itself; data reaches it in one of these ways:

| Data from | How it connects |
|---|---|
| Most Dell storage, HCI and data protection systems | Secure connect gateway, set up from the system's own management tool (for example the Support tab in VxRail Manager, or the Maintenance section of DD System Manager) |
| VMware vCenter, Connectrix switches, PowerSwitch | The **Dell AIOps Collector**, a small vApp. It reads vCenter with a read-only user and the switches with a non-privileged user, and sends the data through secure connect gateway |
| SC Series and PowerVault | Onboarded on the **Connectivity** page (Admin menu) |
| PowerEdge servers | Dell Connectivity Client in iDRAC, or the CloudIQ plug-in for OpenManage Enterprise |

Check the supported models and minimum code versions in the paper's requirements table before you start.

---

## Connect and check your systems

1. Set up connectivity on each system as shown in the table above.
2. For VMware, Connectrix or PowerSwitch, download the collector from the **Collectors** section (Admin menu),
   deploy it, and check its status there.
3. Sign in at `https://aiops.dell.com` and open **Monitor > Infrastructure**. Check that each system is listed and
   has a health score.
4. Use the **Connectivity** page to check the connection status of all systems that can connect.
5. If a system is missing, check its connectivity settings in its own management tool and its secure connect gateway
   status, then ask Dell support.

---

## Set up users, notifications and integrations

1. **Roles:** in **Admin > Identity Management**, give extra roles where needed: DevOps for webhooks and REST API
   keys, the Cybersecurity roles, Resource Operator for PowerEdge remote actions. With single sign-on and SSO groups
   you can map all roles, including Admin and Standard, to Active Directory groups.
2. **Which systems people see:** set **Admin > Settings > Sites and Systems** filters. They apply to the UI, the
   mobile app, email and webhooks.
3. **Email:** each user subscribes in **Admin > Settings > Notifications** (event types, daily or weekly digest,
   emails per day, health impact level). There are no shared notification rules or threshold settings.
4. **Webhooks and API:** on the **Integrations** page (DevOps role). Webhooks have an event type, name, payload URL,
   secret and server authentication; **Test Webhook** sends a NULL payload. The REST API is read-only.
5. **Home page:** each user can rearrange the tiles with **Edit Dashboard** and go back with **Reset to Default**.

---

## Validate

- Every expected system appears under **Monitor > Infrastructure** with a health score
- The **Capacity Approaching Full** tile on the Home page shows predictions for pools and clusters
- Any collector shows a good status in the **Collectors** section
- Each person who needs alerts has subscribed to notifications, and each webhook has passed **Test Webhook**
- A user with the Standard role sees only the systems in their site access

---

## See also

- [Dell Aiops — How It Works](../architecture/how-it-works/)
- [Dell AIOps API calls checked against Dell's API guide](../../apex-storage-as-a-service/operations/cli-reference/)

---

## See also

- [Dell Aiops — How It Works](../architecture/how-it-works/)
