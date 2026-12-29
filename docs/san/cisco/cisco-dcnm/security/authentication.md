---
tags:
  - san
  - security
description: "Set up local, RADIUS, TACACS+ and LDAP sign-in for Cisco DCNM 11.5, and keep a way in if the login server fails."
---
# Cisco DCNM — Authentication

<div class="kb-summary">
Set up local, RADIUS, TACACS+ and LDAP sign-in for DCNM, and keep a way in if the login server fails.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
a: "Check that a local admin works"
b: "Enter the login server details"
q: "Does the Test button pass?" {shape: diamond}
f: "Fix it before you go on"
c: "Choose Apply"
d: "Test in a private browser window"
a -> b
b -> q
q -> f: "No"
f -> b
q -> c: "Yes"
c -> d
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **There are no more fixes or security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md), and use this page only until then.

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.x guides. Nothing here was run on a real DCNM server.

## Before you begin

- **Access:** a DCNM administrator, and the login server's details from its owner
- **Storage traffic:** DCNM isn't in the storage path. If it stops, hosts keep their storage
- **Changes:** get approval, and agree on a time, before you change anything

- **A way back in:** check that a **local** administrator can log in, and keep that window open until you've finished

## Choose How People Sign In

Go to **Administration > Management Users > Remote AAA Properties**:

| Mode | Who checks the password |
|---|---|
| **Local** | DCNM itself |
| **RADIUS** | Your RADIUS servers |
| **TACACS+** | Your TACACS+ servers |
| **LDAP** | Your directory, such as Active Directory |
| **Switch** | The switches |

For RADIUS and TACACS+, use the **Test** button before you choose **Apply**. **Don't start the secret key with `#`**, because DCNM treats it as already encrypted, and the login fails.

## Use LDAP Safely

1. Set the port to **636**, and tick **SSL Enabled**. The default, 389, sends passwords without encryption
2. Use the server's **DNS name**, so that it matches the certificate
3. Test it with one ordinary user before you tell everyone

!!! warning "Old steps were removed"
    Older versions of this page changed Java's list of trusted certificates, with the default password on the command line, then restarted DCNM with a script we couldn't find in Cisco's guides. Don't use a saved copy.

## Change the Appliance's Passwords

The appliance has its own accounts for SSH, such as `root` and `sysadmin`. They're separate from the web page's accounts. Change them with `appmgr`:

```bash
appmgr stop all
appmgr change_pwd ssh root
appmgr change_pwd ssh sysadmin
appmgr start all
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

- **Leave the password off the command**, so that it isn't saved in the command history. Type it when you're asked
- With two servers, set the **same** password on both. Follow the [restart order](../operations/cli-reference.md#restart-dcnm)
- This stops DCNM for a while, so plan a time

## Verify

- A normal user can log in, and has the right role
- The local administrator still works
- A user who has left the company can't log in

## See also

- [Cisco DCNM — Access Control](access-control.md)
- [Cisco's administration guide](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1151/configuration/san/cisco-dcnm-san-configuration-guide-1151/administration.html)
