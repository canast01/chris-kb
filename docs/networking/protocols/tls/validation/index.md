---
tags:
  - networking
description: "Check TLS after a change: name, date, chain, versions and key with OpenSSL, compare key and certificate, revocation, and a short checklist."
---
# TLS Validation

<div class="kb-summary">
Check from a client, not on the server itself, and check the name too. OpenSSL doesn't compare the name unless you ask it to.

*Applies to: OpenSSL 3 · curl · any TLS server*
</div>

```d2
direction: right

n: "Name\nin the SAN?"
d: "Date\nvalid?"
c: "Chain\ncomplete?"
v: "Only TLS\n1.2 and 1.3?"
o: "Done"

n -> d -> c -> v -> o
```

## The quick check

```bash
H=www.example.com
openssl s_client -connect "$H:443" -servername "$H" -verify_hostname "$H" -verify_return_error -brief </dev/null
```

`Verification: OK` means that the date, the chain and the name are right. With `-verify_return_error`, the connection stops at the first mistake.

For an internal CA, add `-CAfile internal-root.crt`.

`curl` checks the name by itself:

```bash
curl -sS -o /dev/null -w '%{http_code} verify=%{ssl_verify_result}\n' "https://$H/"
```

To test a new server before DNS points to it:

```bash
curl -sS -o /dev/null -w '%{http_code}\n' --resolve "$H:443:10.0.0.50" "https://$H/"
```

## All details

```bash
# Names, issuer and dates
openssl s_client -connect "$H:443" -servername "$H" </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName

# The whole chain
openssl s_client -connect "$H:443" -servername "$H" -showcerts </dev/null 2>/dev/null | grep -E '^ *[0-9]+ s:|^ +i:'
```

If you send the output to `openssl x509`, you only see the **first** certificate. Use the second command for the chain.

Other protocols start without encryption and switch over: `-starttls smtp`, `-starttls ldap`, `-starttls imap` or `-starttls postgres`.

## Do the key and certificate belong together?

```bash
A=$(openssl x509 -in www.crt -noout -pubkey) && B=$(openssl pkey -in www.key -pubout) \
  && [ -n "$A" ] && [ "$A" = "$B" ] && echo "MATCH" || echo "NO MATCH, or a file can't be read"
```

This works for RSA and ECDSA. Older instructions with `-modulus` and `md5sum` only work for RSA.

## Versions and ciphers

```bash
nmap --script ssl-enum-ciphers -p 443 "$H"
```

For a complete report, use [testssl.sh](https://testssl.sh/), or [SSL Labs](https://www.ssllabs.com/ssltest/) for public servers. There, select "Do not show the results on the boards". Only scan servers that belong to you.

## Has it been revoked?

A CA can declare a certificate invalid before its date. There are two ways to find out:

| Way | State |
|---|---|
| CRL: a list to download | The usual way now |
| OCSP: a question to the CA | Optional for public CAs. Let's Encrypt turned it off in August 2025 |

```bash
openssl x509 -in www.crt -noout -ext crlDistributionPoints
openssl x509 -in www.crt -noout -ocsp_uri         # empty: no OCSP
```

If the certificate has no OCSP address, remove `ssl_stapling` from nginx. It has no effect there and only writes warnings.

## Checklist after a change

- [ ] The quick check says `Verification: OK`
- [ ] All names that users enter are in the SAN
- [ ] The new date is visible from **outside**
- [ ] The intermediate is sent
- [ ] Every server behind the load balancer has been checked, each with `--resolve`
- [ ] Not only browsers: also one program without its own list, such as `curl`
- [ ] TLS 1.0 and 1.1 are refused
- [ ] The alarm for the date knows this server

## Sources

- [openssl-s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/)
- [Let's Encrypt: End of OCSP](https://letsencrypt.org/2025/08/06/ocsp-service-has-reached-end-of-life/)

## See also

- [Chains](../chains/index.md)
- [TLS Troubleshooting](../troubleshooting/index.md)
