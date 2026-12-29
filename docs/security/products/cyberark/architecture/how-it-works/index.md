---
tags:
  - architecture
  - security
description: "How CyberArk PAM Self-Hosted works: the Vault, PVWA, CPM and PSM, how a session starts, how passwords change, and what happens if a part fails."
---
# CyberArk — How It Works

<div class="kb-summary">
What each part of CyberArk does, and how they work together.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: right
u: "Person"
w: "PVWA\n(website)"
v: "Vault\n(all passwords)"
c: "CPM\n(changes passwords)"
p: "PSM\n(records sessions)"
t: "Your systems"
u -> w: "443"
w -> v: "1858"
c -> v: "1858"
p -> v: "1858"
u -> p: "3389"
p -> t: "RDP, SSH"
c -> t: "new password"
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".


## Before you begin

- **Access:** none. This page only explains
- **To build it:** see [Deployment](../../deploy/index.md)

## The Parts

| Part | What it does |
|---|---|
| **Vault** | Stores the passwords, keys and recordings, encrypted. The other parts always ask it |
| **DR Vault** | Gets a copy of everything, and can take over |
| **PVWA** | The website and the REST API |
| **CPM** | Checks and changes the passwords on your systems |
| **PSM** | Opens sessions for people, so that they don't see the password. It records them |
| **PSM for SSH** | The same, for SSH from a normal terminal |

## Words

| Word | Meaning |
|---|---|
| **Account** | A user name and password (or key) on one system |
| **Safe** | A folder for accounts. You give rights for the whole Safe |
| **Platform** | The rules for one type of system: how to change the password, and what it must look like |
| **Master Policy** | The rules for everything, for example if someone must approve |
| **Reconcile account** | Another account that can reset a password when CyberArk has the wrong one |
| **Credential file** | The file with which a CyberArk server signs in to the Vault |

## How a Session Starts

```mermaid
sequenceDiagram
    participant P as Person
    participant W as PVWA
    participant V as Vault
    participant S as PSM
    participant T as Target
    P->>W: Sign in with MFA
    W->>V: Which accounts may this person use?
    V-->>W: List
    P->>W: Connect
    P->>S: Open the session
    S->>V: Get the password
    S->>T: Sign in with the password
    S-->>P: Show the screen
    S->>V: Store the recording at the end
```

The person never gets the password. The target only sees the address of the PSM.

## How a Password Changes

1. The CPM asks the Vault which passwords must change.
2. It signs in to the target with the old password.
3. It sets a new random one, and checks that it works.
4. It stores the new one in the Vault. The old one stays there as an older version.
5. If something fails, it tries again. After too many errors, it stops managing this account, and someone has to look at it.

## If a Part Fails

| Part | What happens |
|---|---|
| **Vault** | Nobody gets a password until the DR Vault is active |
| **PVWA** | With two behind a load balancer, the other one goes on |
| **CPM** | Passwords stay as they are, and nothing is changed. People can still work |
| **PSM** | Its open sessions end. New ones go to another PSM |
| **DR Vault** | Nothing, at first. **But then you have no spare,** so fix it today |

## When the DR Vault Takes Over

- The DR Vault checks the main one all the time. Without an answer, it can take over by itself, normally after 7 minutes. You can also do it by hand
- PVWA, CPM and PSM have the addresses of **both** Vaults in their `Vault.ini`. So you don't have to change them during an outage
- **Only one Vault may be active.** Both at the same time is worse than an outage

The steps are in [Backup & Restore](../../operations/backup-restore/index.md#switch-to-the-dr-vault).

## See also

- [Ports](../ports.md)
- [Deployment](../../deploy/index.md)
- [Encryption and keys](../../security/encryption/index.md)
