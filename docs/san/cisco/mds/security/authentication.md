---
tags:
  - san
  - security
description: "Set up sign-in on Cisco MDS with TACACS+, a local emergency account and SSH keys, and authenticate switches with FC-SP."
---
# Cisco MDS — Authentication

<div class="kb-summary">
Who may log in, and how switches prove who they are.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: down
u: "Person logs in with SSH"
q: "Does the server answer?" {shape: diamond}
t: "Server decides,\nand sends the role"
l: "Local account on the switch"
u -> q
q -> t: "Yes"
q -> l: "No"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.

## Before you begin

- **Access:** `network-admin`, and a **console session that stays open**
- **Changes:** **a mistake can lock everyone out.** Don't save before a test login works
- **Names:** replace anything in `<angle_brackets>`, and the example VSANs, ports and names, with your own

## Accounts

| Account | Use it for |
|---|---|
| Personal, on the sign-in server | Daily work |
| One local account | When the server doesn't answer. Password in a safe |
| One for each tool | Nexus Dashboard, backup, monitoring |

**The local account is normally only used when no server answers.** Cisco calls this the fallback, and it's on by default. `no aaa authentication login default fallback error local` turns it off. Cisco warns that this **can lock your switch**.

## Local Account

```text
configure terminal
password strength-check
username <name> password <password> role network-admin
end
show user-account
```

You type the password in plain text, so nobody should see your screen or your session log. Use at least 8 characters, and better 15 or more.

## TACACS+

1. Turn it on, and add the servers:

    ```text
    configure terminal
    feature tacacs+
    tacacs-server host <server-1> key <shared-key>
    tacacs-server host <server-2> key <shared-key>
    aaa group server tacacs+ SAN-AAA
      server <server-1>
      server <server-2>
    end
    ```

2. Test it **before** you use it:

    ```text
    test aaa group SAN-AAA <user> <password>
    ```

3. Use it for logins, and for the record of commands:

    ```text
    configure terminal
    aaa authentication login default group SAN-AAA
    aaa authentication login error-enable
    aaa accounting default group SAN-AAA
    end
    show aaa authentication
    ```

    `error-enable` tells you at login if the servers don't answer.

4. **Keep this session open.** Log in from a second window with your company account
5. If it works, save. If not, use the open session to undo it

**Later:** `no feature tacacs+` deletes all of these settings.

## The Role Comes from the Server

The server sends the role in an attribute called `cisco-av-pair`:

```text
shell:roles="network-admin"
```

To also set SNMPv3 for this user:

```text
shell:roles="network-admin" snmpv3:auth=SHA priv=AES-128
```

**No role sent?** `show aaa user default-role` shows if such users get a default role. If it's `enabled`, they can log in and read. To refuse them, turn it off with `no aaa user default-role`.

## RADIUS and LDAP

Both work. With RADIUS, only the password is hidden on the network, not the rest. For LDAP, use TLS. More: [External AAA servers](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/security/cisco-mds-9000-nx-os-security-configuration-guide-9x/configuring_security_features_on_external_aaa_server.html).

## SSH Keys for People and Tools

```text
configure terminal
username <name> sshkey ssh-rsa <public-key>
end
```

Protect the private key with a passphrase, and remove the key when someone leaves.

## Between Switches

**FC-SP** makes two switches prove who they are, before they join. It uses DHCHAP and a shared password.

1. Turn it on, on **both** switches: `feature fcsp`
2. Set the DHCHAP passwords, as Cisco's [FC-SP guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/security/cisco-mds-9000-nx-os-security-configuration-guide-9x/configuring_fcsp_dhchap.html) describes
3. Choose the mode of each link:

| Mode of the port | What it does |
|---|---|
| `fcsp auto-passive` | The default. Takes part if the other side starts |
| `fcsp auto-active` | Tries, but also accepts a switch that can't |
| `fcsp on` | Always demands it. The link stays down without it |
| `fcsp off` | Never |

**Start with `auto-active`.** Use `on` after both sides work, one link at a time. You set this **on the port**, not for a VSAN.

From 9.4(2), MD5 isn't supported here, and SHA-1 is the default. If an older switch uses MD5, change it before the upgrade.

## Verify

- A company account can log in, and has the right role in `show user-account`
- The emergency account works on the console
- With the servers blocked in a **test**, the local account works
- `show accounting log` shows your name, and not a shared one
- `show fcsp interface fc1/1` shows that the link authenticated

## See also

- [Access Control](access-control.md)
- [Hardening](hardening.md)
- [Common Issues in Daily Work](../operations/common-issues.md)
