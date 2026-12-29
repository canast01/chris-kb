---
tags:
  - architecture
  - security
description: "Automate certificates with ACME and Certbot, cert-manager for Kubernetes, HashiCorp Vault, Venafi, and Windows autoenrollment."
---
# Certificates — Integrations

<div class="kb-summary">
Which tool to use to get and renew certificates without manual work, with a small example for each.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: right
le: "Public CA"
ad: "AD CS"
v: "Vault"
w: "Web servers"
k: "Kubernetes"
p: "Windows"
le -> w: "Certbot (ACME)"
le -> k: "cert-manager"
v -> k: "cert-manager"
ad -> p: "autoenrollment"
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** administrator of the tool, and of the server that gets the certificate
- **Changes:** test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## Which One?

| You have | Use |
|---|---|
| Windows computers in the domain | [Autoenrollment](../../deploy/pki-deployment/index.md#8-let-computers-enroll-by-themselves) |
| Linux web servers on the internet | Certbot, or another ACME program |
| Kubernetes or OpenShift | cert-manager |
| Programs that need short certificates | HashiCorp Vault |
| Many CAs, load balancers and teams | [Venafi](../../../products/venafi/index.md) |

## Certbot (Let's Encrypt)

Test first with `--dry-run`. It uses the test system, and doesn't count for the limits.

```bash
sudo certbot certonly --webroot -w /var/www/html -d <host-name> --dry-run
sudo certbot certonly --webroot -w /var/www/html -d <host-name>
```

**Certbot renews by itself, but the web server must reload.** Put this in `/etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh`, and make it executable. It runs only after a renewal that worked:

```bash
#!/bin/sh
nginx -t && systemctl reload nginx
```

- Certbot 4.0 and newer renews when **one third** of the lifetime is left. Older versions always use 30 days, which won't fit certificates of 45 days well. **Upgrade.**
- Check the timer with `systemctl list-timers`.
- For a wildcard, you need the DNS method. Let the DNS login change only that one record.

!!! warning "Let's Encrypt is for servers only"
    Since [July 2026](https://letsencrypt.org/upcoming-features), its certificates don't have *client authentication* at all. If a program uses them to **sign in** to another system, use your own CA for that.

## cert-manager (Kubernetes)

After you [install cert-manager](https://cert-manager.io/docs/installation/helm) and an issuer:

```yaml
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: app-tls
  namespace: app
spec:
  secretName: app-tls
  dnsNames:
    - app.example.com
  privateKey:
    rotationPolicy: Always
  issuerRef:
    name: <issuer-name>
    kind: ClusterIssuer
```

- It renews at **two thirds** of the lifetime. Use `renewBeforePercentage` if you want another moment, not a fixed time.
- Look at problems with `cmctl status certificate app-tls -n app`.
- Your program must read the new file. Many read it only when they start.
- Only the [two newest versions](https://cert-manager.io/docs/releases) are supported: 1.22 and 1.21 in December 2026.

## HashiCorp Vault

Vault can be an issuing CA **below** your root. Don't put your root in Vault.

```bash
vault secrets enable -path=pki_int pki
vault secrets tune -max-lease-ttl=43800h pki_int
vault write -field=csr pki_int/intermediate/generate/internal \
  common_name="<issuing-ca-name>" > pki_int.csr
```

Sign `pki_int.csr` with your root, then:

```bash
vault write pki_int/intermediate/set-signed certificate=@signed_chain.pem
vault write pki_int/roles/<role-name> allowed_domains="app.example.com" \
  allow_subdomains=true max_ttl=72h
vault write pki_int/issue/<role-name> common_name="web.app.example.com" ttl=24h
```

The last command shows the **private key** on the screen. Let programs do this, not people. Vault can also work as an [ACME server](https://developer.hashicorp.com/vault/docs/secrets/pki/considerations).

## Venafi

See [Venafi integrations](../../../products/venafi/architecture/integrations/index.md) and [the `vcert` command](../../../products/venafi/operations/cli-reference/index.md).

## Verify

After you automate it, check the whole way once:

1. Force one renewal in the test environment.
2. Check that the **real server** shows the new date, with the [expiry check](../../operations/health-checks/index.md#check-the-real-servers).
3. Break it on purpose, and check that someone gets an alert.

## See also

- [Procedures](../../operations/procedures/index.md)
- [Ports](../ports.md)
- [Certbot user guide](https://eff-certbot.readthedocs.io/en/stable/using.html)
