---
tags:
  - san
  - security
description: "Lower the risk of a Brocade SANnav 3.0.x server: accounts, allowed addresses, firewall, login banner, FIPS mode and safe updates."
---
# Brocade SANnav — Security Hardening

<div class="kb-summary">
Lower the risk of a SANnav server with supported settings only.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: down
a: "Change every default password"
f: "Open only the needed ports"
w: "Allow only known addresses"
c: "Use your own certificate"
u: "Install Broadcom's updates"
a -> f
f -> w
w -> c
c -> u
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** the `sannavmgr` account, root for the operating system, and User Management rights in SANnav
- **Storage traffic:** SANnav manages the switches. If it's down, storage traffic normally keeps going
- **Changes:** make a [backup](../operations/backup-restore.md#back-up-now) first. Change one thing at a time

!!! warning "SANnav isn't a normal Linux server"
    General Linux hardening can stop it from working. Use only the settings in Broadcom's guide, and ask support before anything else.

## Checklist

| Setting | What to do |
|---|---|
| SANnav `Administrator` | Change the default password at the first login. Keep the new one in your password vault |
| OVA `root` and `sannavmgr` | Change both default passwords at the first login |
| Logins | Use [LDAP or SAML](authentication.md), and keep one local emergency account |
| Roles | Give [the fewest rights](access-control.md) |
| Certificate | Use [your own CA](encryption.md) |
| Mail server | Choose **TLS** in **SANnav Email Setup** |
| Switches | Use HTTPS and **secure syslog**. Fabric OS 10 needs secure syslog |
| Network | Put SANnav on the management network, never on the internet |

## Limit Who Can Open the Web Page

By default, **every address** can. To limit it:

1. List the IPv4 addresses of every person, script and tool that connects. Include SANnav Global View if you use it
2. As `sannavmgr`, open the menu, and choose **7**, then **5**
3. Choose **2**, and enter the addresses with commas between them
4. Test from an allowed address and from one that isn't

If you lock yourself out, use the same menu over SSH. Choice **4** removes the list. IPv6 addresses and host names don't work here.

## Check the Firewall

Open only the [ports SANnav needs](../architecture/ports.md). As root, the menu can show which ones are open (choice **6**):

```bash
cd <prerequisites_home>/bin
./sannavcc
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

**Don't turn off SELinux on the appliance.** Broadcom only supports the 3.0.1x OVA with it on.

## Show a Login Banner

1. Go to **SANnav > Security > Login Banner**
2. Enter the text your legal or security team approved
3. Turn on **Display login banner upon client login**, then **Save**

## Turn Off Weak Ciphers

In the menu, choose **7**, then the choice for SANnav ciphers. Test with one switch and one browser first, because old switches may not support the new ones.

## FIPS Mode

SANnav can run on Red Hat with FIPS-140 mode on, but **SANnav itself isn't certified**. If your company needs it, it's easiest to turn it on **before** you install SANnav. Read [Broadcom's steps](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-installation-and-migration/3-0-1x/enabling-fips-mode.html). It can make SANnav slower.

## Keep It Updated

- **OVA:** don't run a general `yum` update. Use **Broadcom's OS update packages for SANnav**, each with its own release notes
- **Your own Red Hat server:** check that SANnav supports the new version. Stop SANnav, update, then start it. Test it on another server first
- **SANnav:** follow [Install and Upgrade](../operations/install-upgrade.md)

## Before You Change SSH

SANnav needs SSH keys to be allowed (`PubkeyAuthentication yes`), and uses SSH for its own work. If your rules need other SSH changes:

1. Ask support if they're allowed
2. Check that you can open the server's console, in case SSH stops
3. Keep one session open, and test a new one before you close it

If you used the old SSH steps from this page and can't log in, **don't restart anything**. Use the console, and contact support.

## Verify

- No default password works
- A browser on an address that isn't allowed can't open the page
- Every service is running, and every switch is reachable

## See also

- [Brocade SANnav — Encryption](encryption.md)
- [Fabric OS — Hardening](../../fabric-os/security/hardening.md)
