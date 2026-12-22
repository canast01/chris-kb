---
tags:
  - networking
description: "TLS cipher suites: what to allow for TLS 1.2 and 1.3, ready settings for nginx, Apache and HAProxy, RHEL crypto policies, and how to test."
---
# TLS Cipher Suites

<div class="kb-summary">
A cipher suite says how client and server agree on a key and encrypt the data. With TLS 1.3, all of them are good. For TLS 1.2, only allow ECDHE together with AES-GCM or ChaCha20.

*Applies to: TLS 1.2 and 1.3 · nginx · Apache 2.4 · HAProxy 2.x and 3.x · RHEL 9 and 10*
</div>

```d2
direction: right

n: "ECDHE-RSA-AES128-GCM-SHA256" {
  a: "ECDHE\nagree on a new key"
  b: "RSA\nprove who the server is"
  c: "AES128-GCM\nencrypt the data"
  d: "SHA256\nderive the keys"
  a -> b -> c -> d
}
```

## Allow

| Version | Ciphers |
|---|---|
| TLS 1.3 | All: `TLS_AES_128_GCM_SHA256`, `TLS_AES_256_GCM_SHA384`, `TLS_CHACHA20_POLY1305_SHA256` |
| TLS 1.2 | `ECDHE` with `AES-GCM` or `CHACHA20-POLY1305` |

**ECDHE** makes a new key for each connection. If somebody steals the server's key later, they still can't read recorded connections. This is called forward secrecy.

## Don't allow

| Part of the name | Reason |
|---|---|
| No `ECDHE` or `DHE` (for example `AES256-SHA`) | No forward secrecy |
| `CBC`, or names that end in `SHA` | Several known attacks |
| `3DES`, `DES`, `RC4` | Broken or too weak |
| `NULL`, `EXPORT`, `aNULL`, `MD5` | No protection |

## Server settings

These follow the profile "Intermediate" of Mozilla. It fits nearly all servers.

### nginx

```nginx
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305;
ssl_prefer_server_ciphers off;
ssl_session_cache shared:TLS:10m;
ssl_session_timeout 1d;
ssl_session_tickets off;
```

### Apache

```apache
SSLProtocol             -all +TLSv1.2 +TLSv1.3
SSLCipherSuite          ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305
SSLHonorCipherOrder     off
SSLSessionTickets       off
```

### HAProxy

```text
global
    ssl-default-bind-options ssl-min-ver TLSv1.2 no-tls-tickets
    ssl-default-bind-ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305
```

These lists are only for TLS 1.2. TLS 1.3 has settings of its own, and its defaults are fine.

Check the file before you load it: `nginx -t`, `apachectl configtest` or `haproxy -c -f /etc/haproxy/haproxy.cfg`.

!!! warning "HSTS can't be undone quickly"
    The header `Strict-Transport-Security` makes browsers refuse connections without TLS for the given time. Start with 5 minutes (`max-age=300`), and raise it when everything works. `includeSubDomains` affects **all** subdomains, internal ones too. `preload` takes months to reverse.

## RHEL: one setting for the whole system

```bash
update-crypto-policies --show
```

| Policy | TLS | RSA at least |
|---|---|---|
| `DEFAULT` | 1.2 and 1.3 | 2048 bits |
| `FUTURE` | 1.2 and 1.3, without 128-bit ciphers | 3072 bits |
| `LEGACY` | 1.2 and 1.3, SHA-1 also allowed | 2048 bits |

`FUTURE` refuses many public websites, because their certificates have RSA keys with 2048 bits. Test it before you set it. After a change with `--set`, restart the server.

On RHEL 9 and later, no policy brings back TLS 1.0.

## Test

```bash
# Everything that the server accepts
nmap --script ssl-enum-ciphers -p 443 www.example.com

# One version
openssl s_client -connect www.example.com:443 -servername www.example.com -tls1_3 -brief </dev/null
```

!!! note "Testing old versions needs an extra option"
    OpenSSL 3 itself refuses TLS 1.0 and 1.1. Then the test fails even if the **server** still allows them, and you think everything is fine. Use `nmap`, or add `-cipher 'DEFAULT:@SECLEVEL=0'`. On RHEL 9 and later, only `nmap` or `testssl.sh` can be trusted for this.

## Before you turn off TLS 1.0 and 1.1

Find out who still uses them. In nginx, add `$ssl_protocol` and `$ssl_cipher` to the log format, and look at the log for some weeks. Old devices such as scanners, badge readers and machines often come up.

## Post-quantum key exchange

Mozilla's recommendation now starts with the group `X25519MLKEM768`. It protects recorded traffic against future quantum computers. It needs OpenSSL 3.5 or later. With an older version, nginx doesn't start if you add it to `ssl_ecdh_curve`.

## Sources

- [Mozilla SSL Configuration Generator](https://ssl-config.mozilla.org/)
- [Red Hat: System-wide cryptographic policies](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/security_hardening/using-system-wide-cryptographic-policies)
- [HAProxy: Global TLS settings](https://www.haproxy.com/documentation/haproxy-configuration-tutorials/security/ssl-tls/global-tls-settings/)

## See also

- [Validation](../validation/index.md)
- [TLS Troubleshooting](../troubleshooting/index.md)
