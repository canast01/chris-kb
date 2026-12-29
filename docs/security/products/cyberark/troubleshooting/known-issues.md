---
tags:
  - troubleshooting
  - cyberark
  - pam
  - known-issues
description: "What the most common CyberArk error codes mean and what to do: ITATS, ITACM, CACPM, PSMSR and PADR codes, and known upgrade problems."
---
# CyberArk — Known Issues and Error Codes

<div class="kb-summary">
What the most common error codes mean, and what to do.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: right
c: "Error code"
a: "ITATS: Vault"
b: "CACPM: CPM"
d: "PSMSR: PSM"
e: "PADR: DR Vault"
c -> a
c -> b
c -> d
c -> e
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".


The first letters tell you which part has the problem. The end is `E` for an error, `W` for a warning, `I` for information and `S` for a serious error.

## Signing In to the Vault

| Code | Meaning | Do |
|---|---|---|
| `ITATS004E` | Sign-in failed. For security, it doesn't say why | For a person: password, group, locked? For a server: [new credential file](common-issues/index.md#a-part-cannot-sign-in-to-the-vault) |
| `ITATS006E` | Locked on this station, by default after 5 wrong passwords | Find the reason, then [unlock](../operations/procedures/index.md#unlock-a-user) |
| `ITATS023E` | The Safe is closed | After a restart or a switch, nothing. It opens again by itself |
| `ITACM012S` | Timeout | Network and firewall, port 1858. Is the Vault running? |

## Password Changes

| Code | Meaning | Do |
|---|---|---|
| `CACPM344E` | Verify failed | Read the second error in the same line. It comes from the target |
| `CACPM345E` | The CPM couldn't mark the account for a reconcile | Read the error in the same line |
| `CACPM346E` | Verify failed, and the account is now marked for a reconcile | Find out why the password was wrong. [More](common-issues/index.md#a-password-change-fails) |
| `CACPM072E` | Signing in or changing failed on the target | Check the account's details, and if the target can be reached |
| `CACPM073E` | The change took too long | Check if the target is slow, or can't be reached |

## PSM and DR Vault

| Code | Meaning | Do |
|---|---|---|
| `PSMSR037E`, `PSMSR100E` | The PSM can't reach the Vault, or can't sign in | Port 1858, then the PSM's [credential files](common-issues/index.md#a-part-cannot-sign-in-to-the-vault) |
| `PADR0014E`, `PADR0015E` | The DR Vault can't reach the main Vault | Check the main Vault and the network **now**, before it takes over |
| `PADR0016E` | **The DR Vault has started to take over** | Make sure that the main Vault is stopped. [More](../operations/backup-restore/index.md#switch-to-the-dr-vault) |
| `PADR0017I` | It has taken over | The DR Vault is active now. Test sign-in and connections |
| `PADR0018E`, `PADR0019E` | It couldn't take over | Read the lines above it in `PADR.log`, and call support |

The vendor's documentation has a list for each part, for example for the [CPM](https://docs.cyberark.com/pam-self-hosted/latest/en/content/messages/central%20policy%20manager%20messages%20-%20general.htm) and the [DR Vault](https://docs.cyberark.com/pam-self-hosted/latest/en/content/messages/disaster%20recovery%20messages.htm). **Read the text of the message too.** The same code can have several reasons.

## Known Problems With Upgrades

| Problem | When | Do |
|---|---|---|
| Password changes fail after a CPM upgrade | CPM 15.2 with an older Vault or PVWA | Upgrade the Vault and PVWA first |
| All parts lose the Vault | 15.2, with DNS SRV names that don't follow the rules | Correct the names **before** the upgrade |
| Monitoring says that a service is missing | New versions: the services now start with "Idira" | Search for `*Password Manager*`, and not for the full name |
| The PSM upgrade takes very long | Many old debug logs | Empty `PSM\Logs\Components` first |

More in [Lifecycle](../operations/install-upgrade/index.md), and in the vendor's release notes for your version.

## See also

- [Common issues](common-issues/index.md)
- [Diagnostics](diagnostics/index.md)
- [Escalation](escalation/index.md)
