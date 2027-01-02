---
tags:
  - security
  - troubleshooting
search:
  boost: 1.5
description: "First steps for login, certificate, CyberArk, Duo, Kerberos and log server problems."
---
# Security — Troubleshooting

<div class="kb-summary">
First steps when a login, a certificate, the password vault, Duo or the log server doesn't work.

*Applies to: Active Directory, TLS, CyberArk and Duo*
</div>

<div class="kb-grid kb-grid-1">
<a class="kb-card" href="authentication-failures/"><strong>Authentication Failures</strong><span>Logins with Active Directory, Kerberos, LDAP, certificates and MFA, step by step.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

q: "What fails?"
l: "Login"
c: "Certificate"
v: "Password vault"
g: "Logs are missing"
q -> l
q -> c
q -> v
q -> g
```


!!! danger "Don't switch the protection off to test"
    Turning off MFA, certificate checks or the firewall "for a moment" is how many attacks begin. If you must, get approval, do it for one account or one server, and write down when it goes back on.

## Where to Start

| What you see | First step |
|---|---|
| Nobody can log in | Domain controllers, DNS, and the time. See [Kerberos](#kerberos) |
| One person can't log in | Is the account locked, disabled, or has the password ended? |
| *Certificate not trusted* | See [Certificates](#certificates) |
| CyberArk doesn't change a password | See [CyberArk](#cyberark) |
| No Duo message on the phone | See [Duo](#duo) |
| The log server gets nothing | See [Logs](#logs) |

## Certificates

```bash
openssl s_client -connect <host>:443 -servername <host> -showcerts </dev/null
openssl x509 -in <certificate>.crt -noout -subject -issuer -dates -ext subjectAltName
```

| `Verify return code` | Meaning |
|---|---|
| `0 (ok)` | All good |
| `10 (certificate has expired)` | Renew it |
| `20` or `21` | The server doesn't send the certificate in the middle, or your computer doesn't trust the root |
| `18` or `19` | Self-signed |

If the name is wrong, the browser complains although `openssl` says `ok`. Compare the name with `subjectAltName`. More in [TLS — Troubleshooting](../../networking/protocols/tls/troubleshooting/index.md).

## CyberArk

On the server with the problem, for example the CPM:

```powershell
Test-NetConnection <vault> -Port 1858
Get-Service | Where-Object DisplayName -Match 'CyberArk|Idira' | Select-Object DisplayName, Status
```

All services should be `Running`. Then see [CyberArk — Common Issues](../products/cyberark/troubleshooting/common-issues/index.md). It has the log files for each part.

## Duo

1. Does the person have a phone in the *Duo Admin Panel*, under *Users*? What does the *Authentication Log* say?
2. If other people can log in, the phone has no network. A code from the app works without one.
3. If nobody can log in, check the Authentication Proxy:

| | Linux | Windows |
|---|---|---|
| Log | `/opt/duoauthproxy/log/authproxy.log` | `C:\Program Files\Duo Security Authentication Proxy\log\authproxy.log` |
| Test | `/opt/duoauthproxy/bin/authproxy_connectivity_tool` | `authproxy_connectivity_tool.exe`, in the folder `bin` |

!!! warning "What if Duo can't be reached?"
    In `authproxy.cfg`, `failmode=safe` is the **default**. It lets people in **with only their password**. `failmode=secure` lets nobody in. Choose on purpose, and write it down ([Duo](https://help.duo.com/s/article/2215)).

## Kerberos

```bash
timedatectl
klist -e
kinit <user>@<REALM>
```

On Windows:

```powershell
w32tm /query /status
klist
setspn -Q HTTP/<host>
setspn -X
```

| Cause | Sign |
|---|---|
| Clocks more than 5 minutes apart | `Clock skew too great` |
| Service name is missing | `setspn -Q` finds nothing |
| Service name exists twice | `setspn -X` lists it |
| Realm in small letters | It must be in capitals: `EXAMPLE.COM` |

## Logs

1. Send a test: `logger -n <log_server> -P 514 -T "log test"`. Without `-T`, it uses UDP.
2. Does it arrive? On the log server: `tcpdump -n -i any port 514`
3. If it arrives, but you can't find it: look at the time zone, and at the rules that sort the messages.

With UDP, nobody notices lost messages. Use TCP with TLS, on port 6514. See [Syslog](../../networking/protocols/syslog/index.md).

## See also

- [Security](../index.md)
- [Networking — Troubleshooting](../../networking/troubleshooting/index.md)
- [Event Correlation](../operations/event-correlation/index.md)
