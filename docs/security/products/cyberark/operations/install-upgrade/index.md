---
tags:
  - operations
  - security
description: "See which CyberArk PAM versions are supported and until when, and upgrade the Vault, PVWA, CPM and PSM in the right order with a way back."
---
# CyberArk Lifecycle

<div class="kb-summary">
Which versions are supported, and how to upgrade in the right order.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: right
b: "Backup"
v: "Vault"
d: "DR Vault"
w: "PVWA"
c: "CPM"
p: "PSM"
b -> v -> d -> w -> c -> p
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

## Before you begin

- **Access:** administrator on all CyberArk servers, and the Operator and Master keys
- **Changes:** people can't get passwords while the Vault is down. Plan for this
- **Names:** replace anything in `<angle_brackets>` with your own value

## Supported Versions

From the [vendor's list](https://docs.cyberark.com/end-of-life-policy/latest/en/content/eol-self-hosted-products.htm), December 2026. The end is the last day of the month.

| Version | Released | Normal support ends |
|---|---|---|
| **15.2** (long-term) | July 2026 | July 2029 |
| 15.0 | December 2025 | December 2027 |
| **14.6** (long-term) | June 2025 | June 2028 |
| 14.4 | December 2024 | **December 2026** |
| 14.2 (long-term) | June 2024 | June 2027 |
| 14.0 (long-term) | January 2024 | **January 2027** |
| 13.x and older | | Ended. For 12.6, longer support can be bought until June 2027 |

For a new installation, take a long-term version.

## Can I Go There Directly?

Not always:

| You have | You can go directly to |
|---|---|
| 14.6, 15.0 | 15.2 |
| 14.2 | 15.2 |
| 14.4 | 15.0 at most |
| 13.2 | 14.2 at most |
| 12.6 | 14.6 at most |

Check the [full table](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/considerations-before-upgrading.htm) before you plan. It can change.

## Order

1. Main Vault
2. DR Vault
3. PVWA, all servers
4. CPM
5. PSM, PSM for SSH and the rest

!!! danger "Version 15.2: don't upgrade the CPM too early"
    CPM 15.2 needs a Vault **and** a PVWA with 15.2. If you upgrade it first, password changes fail.

!!! danger "Version 15.2: check your DNS names"
    If the parts find the Vault through DNS SRV records, the names must follow the standard rules, for example about underscores. With a wrong name, **every part loses the Vault** after the upgrade. The vendor's [upgrade page](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/considerations-before-upgrading.htm) has the details.

## Before

- Read the release notes of every version in between
- Check Windows, .NET and your own plug-ins against the new version
- Test the upgrade in a test environment, with your most important platforms
- Make a full backup, and **restore one Safe from it**
- Get the Operator and Master keys. Check that you can read them
- Write down passwords that you need **if CyberArk doesn't come back**, and put them in a physical safe. Change them afterwards
- Save the settings of each server, and the installer of the **old** version

## Upgrade

1. Tell the users. Stop the CPM, so that no password changes during the upgrade.
2. Decide what happens with the DR Vault. It must not take over by itself while you work on the main one.
3. Upgrade the main Vault with the vendor's guide. Test: sign in with the PrivateArk Client.
4. Upgrade the DR Vault. Wait until it's up to date.
5. Upgrade one PVWA, test it, then the others.
6. Upgrade the CPM. Test Verify and Change with a test account.
7. On each PSM, empty the folder `PSM\Logs\Components` first. These are only debug logs, and the upgrade is faster without them. Upgrade one PSM, test a session and its recording, then the others.
8. Run the vendor's hardening again where the guide says so.

**If something goes wrong,** stop. While the other parts still have the old version, going back is easier. Ask support before you restore anything: once the CPM has changed passwords, an old backup has the wrong ones.

## Verify

- **System Health** shows every part connected, with the new version
- The DR Vault is up to date, and the automatic switch is on again, if you use it
- Verify, Change, Reconcile and Connect work
- Scripts and apps that get passwords still work
- A new full backup worked

## See also

- [Backup & Restore](../backup-restore/index.md)
- [Health checks](../health-checks/index.md)
- [Vendor: which versions work together](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20sysreq/compatibility_component_versions.htm)
