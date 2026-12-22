---
tags:
  - networking
  - troubleshooting
search:
  boost: 1.5
description: "Find TLS problems step by step: no connection, handshake failure, certificate errors, SNI, client certificates, and TLS inspection by a firewall."
---
# TLS — Troubleshooting

<div class="kb-summary">
First find out where it stops: before TLS (network), during the handshake (versions, ciphers), or at the check of the certificate. Each has its own reasons.

*Applies to: TLS 1.2 and 1.3 · OpenSSL 3*
</div>

## Before you begin

- **Who is affected?** One client: its clock, its CA list or its version. All clients: the server.
- **Since when?** Midnight or a full hour often means an expired certificate.
- **Collect:** the exact error text, the client and its version, the name in the address, and the time.
- **Don't turn off the check** to "solve" it. For a test, it only hides the reason.

---

## Find the step

```d2
direction: down

p: "Does the port\nanswer?" {shape: diamond}
p1: "Network, firewall,\nservice is down"
h: "Does the server send\na certificate?" {shape: diamond}
h1: "Version, cipher,\nor not TLS at all"
c: "Verification: OK?" {shape: diamond}
c1: "Date, name\nor chain"
m: "Does it still\nstop?" {shape: diamond}
m1: "Client certificate,\nor the application"
ok: "Solved"

p -> p1: "No"
p -> h: "Yes"
h -> h1: "No"
h -> c: "Yes"
c -> c1: "No"
c -> m: "Yes"
m -> m1: "Yes"
m -> ok: "No"
```

```bash
H=www.example.com
nc -vz "$H" 443
openssl s_client -connect "$H:443" -servername "$H" -verify_hostname "$H" </dev/null
```

Run it on the client that has the problem.

## Handshake fails

| Message | Meaning | First step |
|---|---|---|
| `wrong version number`, `SSL_ERROR_RX_RECORD_TOO_LONG` | The server doesn't speak TLS on this port | Right port? Does the service need STARTTLS? |
| `alert protocol version`, `unsupported protocol` | No common TLS version | Update the older side |
| `alert handshake failure`, `ERR_SSL_VERSION_OR_CIPHER_MISMATCH` | No common cipher, or no certificate for this name | [Compare the ciphers](../ciphers/index.md#test) |
| `unrecognized name` | The server doesn't know this name | Check SNI and the server's configuration |
| `Connection reset` right after the start | Often a firewall in between | Try it from another network |
| `certificate required` | The server wants a client certificate | [mTLS](#client-certificates-mtls) |

## The certificate is refused

| Message | Meaning | First step |
|---|---|---|
| `certificate has expired` | Date, or the clock of the client | [Expiration](../expiration/index.md#it-has-expired-what-now) |
| `certificate is not yet valid` | The clock of the client or the CA is wrong | Check the time |
| `unable to get local issuer certificate` | Intermediate is missing, or the root is unknown | [Chains](../chains/index.md) |
| `self-signed certificate in certificate chain` | The root is unknown to this client: an internal CA or TLS inspection | Look at the issuer |
| `hostname mismatch`, `ERR_CERT_COMMON_NAME_INVALID` | The name isn't in the SAN | Right server? Otherwise, a new certificate |
| `EE certificate key too weak` | Key or signature is too weak for this client | A new certificate with a larger key |

### Wrong certificate

```bash
# With and without the name
openssl s_client -connect "$H:443" -servername "$H" </dev/null 2>/dev/null | openssl x509 -noout -subject
openssl s_client -connect "$H:443" -noservername </dev/null 2>/dev/null | openssl x509 -noout -subject
```

If the results differ, the server chooses by name (SNI). A client or load balancer that doesn't send the name gets the default certificate. In HAProxy, the setting to the server behind it is `sni str(www.example.com)`, and in nginx it's `proxy_ssl_server_name on;`.

## TLS inspection

If the **issuer** is your firewall or proxy and not the real CA, the connection is opened and read on the way.

- The company's root must be on the client, and also in the lists of [Java, Python and others](../chains/index.md#programs-with-their-own-list).
- Some programs only accept their own certificate. For these, the firewall needs an exception.

## Client certificates (mTLS)

```bash
openssl s_client -connect "$H:443" -servername "$H" -cert client.crt -key client.key -cert_chain intermediate.crt </dev/null
```

1. Look at `Acceptable client certificate CA names` in the output. Is your CA listed?
2. Does the certificate have the use `TLS Web Client Authentication`? `openssl x509 -in client.crt -noout -ext extendedKeyUsage`
3. With TLS 1.3, the refusal only comes **after** the handshake. So it looks successful first, and then the first request fails.

If it stopped working after a renewal, look at point 2 first. Let's Encrypt has issued no certificates for clients since July 2026, and other public CAs follow. Use an internal CA.

## Logs

| Server | Where |
|---|---|
| nginx | `error_log` with the level `info` shows failed handshakes |
| Apache | `LogLevel ssl:info` |
| Windows | System log, source `Schannel` |
| Java | `-Djavax.net.debug=ssl:handshake`, only for a short time |

---

## Verify resolution

- The [quick check](../validation/index.md#the-quick-check) says `Verification: OK` on the client that had the problem.
- The application works, not only the test.
- Exceptions that you made for testing are gone.
- The renewal and the alarm work, if it was an expired certificate.

## Sources

- [openssl-s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/)
- [openssl-verification-options](https://docs.openssl.org/3.0/man1/openssl-verification-options/)

## See also

- [TLS — Known Issues](known-issues.md)
- [Validation](../validation/index.md)
