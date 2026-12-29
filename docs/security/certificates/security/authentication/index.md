---
tags:
  - security
description: "Sign in with certificates: mutual TLS for programs, and smart cards or computer certificates in Active Directory with strong mapping."
---
# Certificates — Authentication

<div class="kb-summary">
How people, computers and programs can sign in with a certificate instead of a password.

*Applies to: nginx, and Active Directory with Active Directory Certificate Services*
</div>

```d2
direction: right
c: "Client\ncertificate and key"
s: "Server"
ca: "Trusted CA\nfor clients"
c -> s: "shows its certificate"
s -> c: "shows its certificate"
ca -> s: "checked against"
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** administrator of the server or of Active Directory
- **Changes:** a mistake can lock out everyone. Keep another way to sign in while you test
- **Names:** replace anything in `<angle_brackets>` with your own value

## Mutual TLS (mTLS)

Normally, only the server shows a certificate. With mTLS, the client shows one too. It's good for programs that talk to each other.

**nginx:**

```nginx
ssl_client_certificate /etc/nginx/client-ca.pem;
ssl_verify_client on;
ssl_verify_depth 2;
ssl_crl /etc/nginx/client-ca.crl.pem;
```

- `client-ca.pem` is the CA that issues **client** certificates. Don't put a public CA there, or anyone with a certificate from it can get in.
- nginx doesn't download CRLs. Copy the new file before the old one ends, and reload. With an old file, it **refuses all clients**. The file needs a CRL for **each** CA in the chain.
- A good certificate only says **who** it is. Your program must still check **what** they may do.

**Test it:**

```bash
curl --cacert root-ca.crt --cert client.crt --key client.key https://<host>/
curl --cacert root-ca.crt https://<host>/
```

The first must work. The second must **fail**. If it works too, the check isn't on.

!!! warning "Don't use public certificates to sign in"
    Public CAs are removing *client authentication*. Let's Encrypt [doesn't have it any more](https://letsencrypt.org/upcoming-features). Use your own CA.

## Sign In to Windows with a Certificate

Smart cards, some Wi-Fi and some VPNs work this way. The domain controller checks:

1. The certificate comes from a CA in the **NTAuth** store.
2. It isn't revoked, and the CRL is reachable.
3. It has a **strong link** to the account. That has been [required since February 2025](https://support.microsoft.com/topic/kb5014754-certificate-based-authentication-changes-on-windows-domain-controllers-ad2c23b0-15d8-4340-a468-4d4f3b188f16).

The strong link is the security ID (SID) of the account. A Windows CA with updates adds it by itself, if the template builds the name **from Active Directory**.

It's **missing** when the name is *supplied in the request*, or when the certificate comes from another tool. For Intune, see [Microsoft's steps](https://learn.microsoft.com/intune/device-configuration/certificates/scep-profiles).

Look at the store:

```powershell
certutil -enterprise -viewstore NTAuth
```

**Only CAs that issue sign-in certificates belong there.** Each one can make a certificate for any user.

## If Sign-In Fails

| What you see | Look at |
|---|---|
| Event 39 in the *System* log of the domain controller | No strong link. Issue a new certificate |
| The CA isn't trusted | The NTAuth store, and the root on the domain controller |
| It fails for everyone at the same time | The CRL ended, or the domain controller's own certificate ended |
| Only one user | Their certificate: the date, the name and the purpose |

## Verify

- [ ] A good client certificate works
- [ ] **No** certificate, one from another CA, and a **revoked** one all fail
- [ ] You know how to sign in if the CA or the CRL doesn't work

## See also

- [Access control](../access-control/index.md)
- [nginx: client certificates](https://nginx.org/en/docs/http/ngx_http_ssl_module.html#ssl_verify_client)
- [Known issues](../../troubleshooting/known-issues.md)
