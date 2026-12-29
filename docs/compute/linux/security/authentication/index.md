---
tags:
  - linux
  - security
description: "Set up safe Linux logins: directory accounts, SSH keys, turning off passwords and root logins, password rules, lockout and a second factor."
---
# Linux — Authentication

<div class="kb-summary">
How people log in to Linux, and how to make it safer without locking yourself out.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: down
u: "Person"
q: "How do they log in?" {shape: diamond}
k: "SSH key"
p: "Password"
b: "Console"
s: "Server"
u -> q
q -> k: "Normal way"
q -> p: "Turn off for SSH"
q -> b: "Emergency"
k -> s
p -> s
b -> s
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`, and **tested console access**
- **Changes:** a mistake here can lock everyone out. Try it on a test server, and keep a second root session open until a new login works
- **Names:** replace anything in `<angle_brackets>` with your own value

## Use a Central Directory

With Active Directory or LDAP, you close an account once and it's closed everywhere. See [Directory integration](../../directory-integration/index.md).

Keep one local emergency account. Store its password in a safe place, and set an alert for when it's used.

## Turn Off Password Logins

1. Give every person **and every automation account** a key. See [Set up SSH keys](../../operations/procedures/index.md#set-up-ssh-keys).
2. Check who logged in with a password lately, so that you don't cut anyone off:

    ```bash
    journalctl -t sshd -t sshd-session --since "30 days ago" | grep "Accepted password"
    ```

3. Make `/etc/ssh/sshd_config.d/00-local.conf`. SSH uses the first value it finds, so the name must sort first:

    ```text
    PermitRootLogin no
    PasswordAuthentication no
    KbdInteractiveAuthentication no
    ```

    Leave out the last line if you use one-time codes.

    On RHEL 8, there's no such folder by default. Edit `/etc/ssh/sshd_config` instead.

4. Check it, and see what SSH will really use:

    ```bash
    sshd -t
    sshd -T | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication)'
    ```

5. Load it:

    ```bash
    sshd -t && systemctl reload sshd    # Ubuntu: ssh
    ```

6. Log in from a **new** window. Only then close the old one.

To allow only some people, add `AllowGroups <group>`. Everyone outside that group is locked out, including automation.

Don't list ciphers by hand on RHEL. The [system policy](../encryption/index.md#set-the-rules-for-the-whole-server) sets them, and stays up to date.

## Protect the Keys

- Use `ed25519`, and protect the key with a passphrase
- One key per person. Never share one
- Never copy a private key to a server
- When someone leaves, remove their key from `~/.ssh/authorized_keys` on **every** server

For many servers, SSH certificates are easier: they expire by themselves. An older example here used keys that were valid for a year. Hours or days is safer.

## Password Rules

Set the length in `/etc/security/pwquality.conf`:

```text
minlen = 15
```

NIST [advises](https://pages.nist.gov/800-63-4/sp800-63b.html) long passwords, checked against lists of stolen ones. It advises **against** rules for special characters and against regular forced changes. Your company or auditor may ask for something else, and then that counts.

`/etc/login.defs` only sets the password age for **new** accounts. Use `chage -l <user>` to see an account that exists.

## Lock Out After Wrong Passwords

On RHEL and Rocky, `authselect` manages these files. **Don't edit `/etc/pam.d/system-auth` by hand.**

```bash
authselect current
authselect enable-feature with-faillock
```

Set the limits in `/etc/security/faillock.conf`:

```text
deny = 5
unlock_time = 900
```

See and unlock an account:

```bash
faillock --user <user>
faillock --user <user> --reset
```

Many failures can mean that someone is guessing. Look at where they come from before you unlock it.

## Add a Second Factor

A code from a phone, or a security key, protects you when a key or a password is stolen. Ubuntu has a [guide for one-time codes](https://documentation.ubuntu.com/server/how-to/security/two-factor-authentication-with-totp-or-hotp/). With a directory, set it up there, or on a jump server that everyone goes through.

Plan first for automation, emergency access and people who lose their phone.

## Verify

```bash
journalctl -t sshd -t sshd-session --since today | grep -E "Accepted|Failed|Invalid user"
lastb -n 20
```

- A new login with a key works
- A login with a password is refused: `ssh -o PubkeyAuthentication=no <user>@<server>`
- A root login is refused
- The emergency account works on the console

## See also

- [Access control](../access-control/index.md)
- [Directory integration](../../directory-integration/index.md)
- [Hardening](../hardening/index.md)
