---
tags:
  - networking
description: "TLS certificate expiration: the new limits of 200, 100 and 47 days, find all certificates, alarms with Prometheus, automatic renewal, and what to do after one expired."
---
# TLS Certificate Expiration

<div class="kb-summary">
An expired certificate stops a service from one second to the next. Public certificates are getting shorter and shorter, so renewal by hand won't work much longer.

*Applies to: public and internal TLS certificates*
</div>

```d2
direction: right

f: "Find all\ncertificates"
r: "Renew\nautomatically"
l: "Load it in\nthe service"
c: "Check from\noutside"
a: "Alarm if\nit fails"

f -> r -> l -> c -> a
```

## Limits for public certificates

| Issued | Valid for at most | Domain check can be reused for |
|---|---|---|
| Since 15 March 2026 | 200 days | 200 days |
| From 15 March 2027 | 100 days | 100 days |
| From 15 March 2029 | 47 days | 10 days |

The day of issue counts. Older certificates stay valid until their date. The limits don't apply to internal CAs, but shorter lifetimes are a good idea there as well.

## Find all certificates

- **Your DNS names:** a scan of port 443 and other ports such as 636, 993 and 8443.
- **Public logs:** all public certificates for your domain are listed at [crt.sh](https://crt.sh/).
- **The forgotten ones:** load balancers, VPN, storage, vCenter, iDRAC and iLO, printers, LDAPS, SAML signing, code signing.

Write down for each one: where it is, who is responsible, and how it's renewed.

## Check

```bash
# One server
openssl s_client -connect www.example.com:443 -servername www.example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -enddate

# Less than 21 days? Then the exit code is 1
openssl x509 -in www.crt -noout -checkend $((21*86400))

# A list of servers
while read -r host; do
  end=$(openssl s_client -connect "$host:443" -servername "$host" </dev/null 2>/dev/null | openssl x509 -noout -enddate 2>/dev/null)
  echo "$host ${end:-no certificate received}"
done < hosts.txt
```

Checking the **file** isn't enough. A service often still uses the old certificate until it's reloaded. So always ask the server.

## Alarms with Prometheus

The Blackbox Exporter needs a module that speaks TLS. The module `tcp_connect` only opens the port and never sees a certificate.

```yaml
# blackbox.yml
modules:
  tls_connect:
    prober: tcp
    timeout: 5s
    tcp:
      tls: true
```

```yaml
# prometheus.yml
scrape_configs:
  - job_name: tls
    metrics_path: /probe
    params:
      module: [tls_connect]
    static_configs:
      - targets: ["www.example.com:443", "ldap.example.com:636"]
    relabel_configs:
      - source_labels: [__address__]
        target_label: __param_target
      - source_labels: [__param_target]
        target_label: instance
      - target_label: __address__
        replacement: 127.0.0.1:9115
```

```yaml
# rules
groups:
  - name: tls
    rules:
      - alert: CertificateExpiresSoon
        expr: probe_ssl_earliest_cert_expiry - time() < 14 * 86400
        for: 1h
      - alert: TlsProbeFailed
        expr: probe_success{job="tls"} == 0
        for: 10m
```

You need **both** alarms. After the certificate has expired, the connection fails, and the first value may disappear.

### When should it warn?

Set it by the lifetime, not by a fixed number of days. If the renewal runs after two thirds of the time, an alarm means that the renewal has **failed**.

| Valid for | Renew when this much is left | Alarm at |
|---|---|---|
| 200 days | 65 days | 30 days |
| 90 days | 30 days | 14 days |
| 47 days | 15 days | 7 days |

## Automatic renewal

With ACME, a program proves that you control the name, and gets the certificate by itself.

```bash
sudo certbot renew --dry-run          # test, changes nothing
systemctl list-timers | grep -i certbot
```

The service has to load the new certificate. Put this into `/etc/letsencrypt/renewal-hooks/deploy/reload.sh`, and make it executable:

```bash
#!/bin/sh
nginx -t && systemctl reload nginx
```

For a wildcard or a server without internet access, use the check through DNS (DNS-01). Internal CAs can offer ACME as well.

## It has expired. What now?

1. **Confirm it.** Look at the date, and also at the clock of the client and the server.
2. **Issue a new one** in the normal way. That's usually the fastest solution. An expired certificate can't be extended.
3. **Install it with the chain**, check the configuration, and reload the service.
4. **Check from outside** with the command above. Also check other servers behind the same load balancer.
5. **Find out why** the renewal and the alarm didn't work, and correct both.

!!! danger "Don't turn off the check in the clients"
    Options like `curl -k` or `verify=False` tend to stay forever. Then nobody notices an attack. And never set the clock back: that breaks Kerberos and other certificates.

## Sources

- [CA/Browser Forum: Ballot SC-081v3](https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/)
- [Blackbox Exporter: configuration](https://github.com/prometheus/blackbox_exporter/blob/master/CONFIGURATION.md)
- [Certbot documentation](https://eff-certbot.readthedocs.io/en/stable/using.html#renewing-certificates)

## See also

- [Certificates](../certificates/index.md)
- [Validation](../validation/index.md)
