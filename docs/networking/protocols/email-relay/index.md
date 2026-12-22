---
tags:
  - networking
search:
  boost: 1
description: "Email relay for servers and devices: Postfix with TLS and sign-in, the end of passwords in Microsoft 365, SPF, DKIM and DMARC, and queue problems."
---
# Email Relay (SMTP)

<div class="kb-summary">
Servers, storage and scanners send their alarms by email. Let them all send to one relay inside your network, and let only the relay talk to the outside.

*Applies to: Postfix 3.5 and later · RHEL 9 and 10 · Ubuntu 22.04 and 24.04 · Microsoft 365*
</div>

```d2
direction: right

d: "Devices" {
  a: "Storage alarms"
  b: "Scanners"
  c: "Servers"
}
r: "Relay\nonly accepts your networks"
p: "Mail provider\nport 587, TLS, sign-in"
u: "Recipient"

d.a -> r: "25"
d.b -> r: "25"
d.c -> r: "25"
r -> p -> u
```

## Ports

| Port | For |
|---|---|
| 25 | Between mail servers, and from devices to your relay. Many internet providers block it to the outside |
| 587 | Sending with a sign-in. Starts without encryption and switches to TLS (STARTTLS) |
| 465 | Sending with a sign-in, with TLS from the start |

## Microsoft 365: passwords are ending

Sending through `smtp.office365.com` with a user name and password (Basic authentication for SMTP AUTH) is being turned off:

- **From the end of January 2027**, Microsoft turns it off by default, step by step for all customers.
- Until **31 March 2027**, you can exempt up to 50 mailboxes.
- Microsoft wants to announce the final end in the second half of 2027.

First find out who still uses it: the report is in the Exchange admin center. Then choose another way:

| Way | Recipients | Fits |
|---|---|---|
| Relay with a connector: port 25 to your MX address, recognized by a certificate or fixed IP address | All | Your own relay in your own network |
| `smtp.office365.com` with OAuth | All | Programs that support it |
| High Volume Email | Only your own | Many internal messages |
| Another mail provider | All | Everything else |

With your own relay, you only have to change this in **one** place, and not on every scanner.

## Set up Postfix

```bash
# Which database type does this system use? RHEL 10: lmdb. Older ones: hash
postconf -h default_database_type
```

In `/etc/postfix/main.cf`:

```ini
# Who may send through this relay. Keep it as small as possible
mynetworks = 127.0.0.0/8 10.10.0.0/24
inet_interfaces = all
mydestination =
smtpd_relay_restrictions = permit_mynetworks, reject

# Where it goes
relayhost = [smtp.example.net]:587
smtp_tls_security_level = secure
smtp_sasl_auth_enable = yes
smtp_sasl_security_options = noanonymous
smtp_sasl_password_maps = lmdb:/etc/postfix/sasl_passwd
```

- The brackets in `relayhost` mean: use exactly this server and don't look for an MX record.
- `secure` also checks the certificate. `encrypt` encrypts, but would accept any certificate. `smtp_use_tls` is outdated.
- RHEL 10 no longer has the type `hash`. On older systems, write `hash:` instead of `lmdb:`.

The password file `/etc/postfix/sasl_passwd` has one line, `[smtp.example.net]:587 user:password`:

```bash
sudo install -m 600 /dev/null /etc/postfix/sasl_passwd
sudoedit /etc/postfix/sasl_passwd
sudo postmap /etc/postfix/sasl_passwd
sudo postfix check && sudo systemctl reload postfix
```

If the sign-in fails with "no mechanism available", install `cyrus-sasl-plain` (RHEL) or `libsasl2-modules` (Ubuntu).

!!! danger "Never an open relay"
    If `mynetworks` is too large or the relay is reachable from the internet, others send spam through it. Your addresses then end up on block lists within hours. Test from a computer **outside** the allowed networks: the answer must be `Relay access denied`.

## Test

```bash
printf 'Subject: Relay test\n\nTest from %s\n' "$(hostname)" | sendmail -f alerts@example.com admin@example.com
sudo journalctl -u 'postfix*' -n 30
```

`status=sent` with `250` means that the **next** server accepted it. It can still end up in the spam folder.

## So that it isn't treated as spam

| Record | Says |
|---|---|
| SPF | Which servers may send for your domain |
| DKIM | A signature that shows the message wasn't changed |
| DMARC | What the recipient should do if both fail |

Use a real sender address in your own domain, such as `alerts@example.com`. Addresses like `root@server01.local` are refused by many recipients.

## Problems

```bash
postqueue -p                  # waiting messages, with the reason
sudo postcat -q <queue-id>    # look at one message
sudo postqueue -f             # try again now
```

| Message | Cause | Solution |
|---|---|---|
| `Connection timed out` on port 25 | The provider blocks it | Use 587 |
| `535 Authentication failed` | Wrong password, or passwords are no longer allowed | See above for Microsoft 365 |
| `Relay access denied` | The device isn't in `mynetworks` | Add its address, not the whole network |
| `unsupported dictionary type: hash` | RHEL 10 | Use `lmdb`, and run `postmap` again |
| `Server certificate not verified` | Name in `relayhost`, or the CA is missing | [TLS Troubleshooting](../tls/troubleshooting/index.md) |
| `550 5.7.x` with SPF or DMARC | The sending server isn't in the SPF record | Add it |

Don't delete the whole queue with `postsuper -d ALL`. It may contain real alarms. Delete single messages with their ID.

## Monitor the relay

If the relay is down, **no alarm** arrives, and everything seems quiet. So send a test message every day, and set an alarm in another system if it's missing. Also watch the number of waiting messages.

## Sources

- [Microsoft: SMTP AUTH reminder, December 2026](https://techcommunity.microsoft.com/blog/exchange/reminder-smtp-auth-basic-authentication-will-be-disabled-by-default-soon/4583078)
- [Microsoft: Devices and applications that send email](https://learn.microsoft.com/en-us/exchange/mail-flow-best-practices/how-to-set-up-a-multifunction-device-or-application-to-send-email-using-microsoft-365-or-office-365)
- [Postfix: SASL](https://www.postfix.org/SASL_README.html) and [TLS](https://www.postfix.org/TLS_README.html)
- [Red Hat: Changes in RHEL 10](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/considerations_in_adopting_rhel_10/infrastructure-services)

## See also

- [Protocols](../index.md)
- [Service integrations](../service-integrations/index.md)
