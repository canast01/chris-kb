---
tags:
  - san
  - security
description: "How Brocade Fabric OS logins work: RADIUS, LDAP and TACACS+ with a safe local fallback, SSH keys, lockout and time settings."
---
# FabricOS — Authentication

<div class="kb-summary">
How logins work: RADIUS, LDAP or TACACS+ with a safe local fallback, SSH keys, lockout and time.

*Applies to: Brocade Fabric OS 9.x*
</div>

```d2
direction: down
u: "Someone logs in"
q1: "Does a login server answer?" {shape: diamond}
q2: "Is the login accepted?" {shape: diamond}
loc: "Check the switch's local accounts"
ok: "Logged in"
q3: "Is -backup set?" {shape: diamond}
no: "Refused"
u -> q1
q1 -> loc: "No"
q1 -> q2: "Yes"
q2 -> ok: "Yes"
q2 -> q3: "No"
q3 -> no: "Yes"
q3 -> loc: "No"
```

The diagram shows a switch that uses a login server **and** local accounts.

!!! note "What was checked"
    The facts come from Broadcom's Fabric OS 9.2.x administration guide and command reference. Nothing here was run on a real switch. Other versions can differ, so check yours with `help <command>`.

## Before you begin

- **Approval:** use a change window, and work on **one fabric at a time**
- **Way back in:** test the serial console login first. Keep a second session open while you work
- **Backup:** save the settings with `configupload -all`

## Choose the Login Order

| Setting | What it does |
|---|---|
| `"radius;local"` | Tries RADIUS. If that fails **for any reason**, it tries the local accounts |
| `"radius;local" -backup` | Uses the local accounts **only when no RADIUS server answers** |
| `"radius"` | Never uses local accounts. **If the servers are down, you're locked out** |

`ldap` and `tacacs+` work the same way. With `-backup`, someone you've removed from RADIUS can't get in with an old local account while the servers are up.

## Add a Login Server

1. See what's set now:

```bash
aaaconfig --show
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

2. Add **two** servers with `aaaconfig --add <server> -conf radius`. Use `-conf ldap` or `-conf tacacs+` for the others. See Broadcom's [aaaConfig page](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/aaaConfig_922.html) for the options
3. Protect the connection. For LDAP, use `-tls_mode`. For RADIUS, `peap-mschapv2` needs a certificate

!!! danger "Change the login order last"
    Changing the order can **log everyone out**, unless you add `-nologout`. Before you change it, check that both servers answer and that the local login works on the console. Then test a new login **before you close your old session**.

The shared secret is a password. Commands can be saved in logs, so ask the security team how to enter it, and change it if it's been seen.

## Local Accounts

| Account | Starts as | What to do |
|---|---|---|
| **admin** | On | Change its password on day one. Keep it for emergencies |
| **user** | On | Change its password too |
| **maintenance** | Off | Leave it off. It's for support |

```bash
userconfig --show -a
passwdcfg --showall
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

A `*` next to a name means it **still has the default password**.

**Account lockout:** switches shipped with 9.2's secure settings lock an account after **3** wrong passwords, for 5 minutes. On others, lockout for admin accounts is off by default. The console has its own setting.

## SSH Keys

```bash
sshutil showuser
sshutil showpubkeys
sshutil showhostkey
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

- `sshutil allowuser <name>` chooses who can manage keys
- `sshutil importpubkey` adds a person's **public** key. It asks for the details

!!! warning "A new host key looks like an attack"
    `sshutil genhostkey` changes the switch's identity. Everyone who connects will see a warning, and scripts will stop. Tell them first, and give them the new fingerprint a safe way.

## Time

Logs and certificates need the right time.

```bash
tsclockserver --show
date
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Use at least two of your own time servers.

## Problems

| Problem | What to check |
|---|---|
| Nobody can log in with RADIUS | Whether the switch can reach the server, and the shared secret |
| One person can't log in | Their account and role on the login server |
| An account is locked | Find out **why** first. Then another admin can unlock it with `userconfig --change <name> -u` |
| You're locked out | Use the serial console and the emergency account |

## See also

- [Access Control](access-control.md)
- [Hardening](hardening.md)
- [Standard LDAP Integration](../../../../security/ldap-integration/index.md)
