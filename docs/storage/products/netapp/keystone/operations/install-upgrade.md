---
tags:
  - netapp
  - operations
description: "How to install, set up and update Keystone Collector."
---
# NetApp Keystone — Install & Upgrade

<div class="kb-summary">
How to install, set up and update Keystone Collector.

*Applies to: Keystone STaaS*
</div>

```d2
direction: down

check_the_requirements: "Check the requirements" {shape: rectangle}
verify_the_download: "Verify the download" {shape: rectangle}
install_and_configure: "Install and configure" {shape: rectangle}
check_the_first_upload: "Check the first upload" {shape: rectangle}

check_the_requirements -> verify_the_download
verify_the_download -> install_and_configure
install_and_configure -> check_the_first_upload
```

## Before you begin

- **Agreement:** your Keystone agreement and who runs the service decide what applies to you
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check with your KSM (Keystone Success Manager) or partner
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real Keystone system**

---

## Keystone Collector Deployment

These steps are for **standard mode**. For sites with limited or no internet access, use
[NetApp's private mode setup](https://docs.netapp.com/us-en/keystone-staas/dark-sites/configure-collector.html).

### Requirements

| | vSphere | Linux |
|---|---|---|
| Platform | vCenter and ESXi **8.0 or later** | Debian 12, RHEL 8.6 or a later 8.x version, or RHEL 9.0 or later. CentOS 7 is for existing setups only |
| CPU | 1 | 2 |
| Memory | 2 GB | 4 GB |
| Disk | 20 GB | 50 GB |

- **ONTAP:** 9.8 or later
- **Unified Manager, if you use it:** later than 9.10 and **earlier than 9.16P2**
- **StorageGRID, if you use it:** 11.6.0 or later. The Collector can't measure usage if
  **single sign-on (SSO)** is turned on
- **vSphere 8.0 Update 1:** the Collector VM may not start. Read NetApp's
  [known limitations](https://docs.netapp.com/us-en/keystone-staas/release-notes/known-limitations.html) first
- **Network:** check the [ports](../../architecture/ports/)

Linux has more package and Python requirements. Sources:
[vSphere](https://docs.netapp.com/us-en/keystone-staas/installation/vapp-prereqs.html),
[Linux](https://docs.netapp.com/us-en/keystone-staas/installation/linux-prereqs.html),
[ONTAP and StorageGRID](https://docs.netapp.com/us-en/keystone-staas/installation/addl-req.html)

### Service accounts

Use a separate account with only the access it needs:

| Usage collected from | Account |
|---|---|
| ONTAP directly | The `readonly` role and `http` access, with password sign-in |
| Unified Manager | The **Operator** role. API Gateway must also be turned on |
| Unified Manager performance data (optional) | A database user with the **Report Schema** role |
| StorageGRID | A local user in a **read-only** admin group with the Tenant Accounts, Maintenance and Metrics Query permissions |

Turning on API Gateway includes **restarting Unified Manager**, so plan for that. Source:
[ONTAP and StorageGRID requirements](https://docs.netapp.com/us-en/keystone-staas/installation/addl-req.html)

### OVA Deployment Steps

1. Download the OVA using the link in
   [NetApp's vSphere guide](https://docs.netapp.com/us-en/keystone-staas/installation/vapp-installation.html).
2. In vSphere, choose **Deploy OVF Template** and select the OVA.
3. On **Review details**, check the OVA is genuine and shows **(Trusted certificate)**. If
   not, follow NetApp's certificate steps. **Don't ignore the warning.**
4. Choose the storage and network, then enter the network settings and a temporary admin
   password. vCenter stores this password in a form that **can be recovered**.
5. Turn on the VM, connect with SSH and **change the password** when asked.
6. In the Collector menu, set the proxy if you need one, then the host name, location and
   NTP server.
7. Go to **Maintenance > Update Collectors**, then restart the menu.

### Linux installation

Follow [NetApp's Linux guide](https://docs.netapp.com/us-en/keystone-staas/installation/linux-installation.html). For RPM systems,
check the signing key's fingerprint **on that page**, and check the repository package's
signature before you install it. **Stop if either one doesn't match.** RHEL 9 uses a
different package name from other RPM systems.

## Set up usage collection

1. Run `keystone-collector-tui`, then go to **Configure > KS-Collector**.
2. Turn on usage collection for your storage, and enter its details and the service
   account.
3. Keep **Remove Private Data** on. This doesn't affect billing.
4. Turn on **Start KS-Collector with System**, then save.
5. On the main screen, check that the status is **Overall: Healthy**.
6. Run the checks below, and confirm the first upload with NetApp.

Never put passwords in commands. Source:
[Collector setup](https://docs.netapp.com/us-en/keystone-staas/installation/configuration.html)

## Upgrade Keystone Collector

**Automatic updates are on by default.** Keep them on unless NetApp and your company agree
on another way to install updates. To update by hand, get approval, then choose **Update
collectors now** on the menu's maintenance screen. Restart the menu to see the new
version. Source: [update guide](https://docs.netapp.com/us-en/keystone-staas/installation/upgrade.html)

NetApp also lists `yum` and `apt-get` commands. The `yum` example is for CentOS. **Don't
use that package name on RHEL 9 without checking the Linux guide.**

## Add or remove a storage system

Talk to NetApp first, because this **can change your bill**. The old `add-array` command
put a password in the command, and neither it nor `remove-array` is in the NetApp guides
used here.

- **Add:** check its version, account, network and subscription. If you use Unified
  Manager, add the cluster there too
- **Remove:** finish the [exit checks](../../lifecycle/) first. Get NetApp's approval and
  confirm it has the final usage data

## Check the installation or update

```bash
# On the Collector
curl -sS -w '\nHTTP %{http_code}\n' http://127.0.0.1:7777/uber/health
sudo journalctl -u ks-collector --since "1 hour ago"
sudo journalctl -u ks-health --since "1 hour ago"
sudo journalctl -u ks-autoupdate --since "1 day ago"
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html
```

| Result | Meaning |
|---|---|
| `200` | Every monitored part is healthy |
| `503` | At least one part isn't healthy. Check `component_details` |
| `403` | The computer isn't on the allow list. **This says nothing about the Collector's health** |
| No reply | The check failed. Don't treat this as healthy |

Source: [health and logs](https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html)

## Verify

- The Collector returns `200`, and its log shows successful uploads
- The dashboard shows usage dated after the change
- Subscriptions, service levels and committed capacity match your agreement

---

## See also

- [Keystone — Procedures](../procedures/)
- [Keystone — Health Checks](../health-checks/)
