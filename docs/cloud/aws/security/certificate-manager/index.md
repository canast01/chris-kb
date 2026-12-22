---
tags:
  - aws
  - security
description: "AWS Certificate Manager: request certificates with DNS validation, why renewal fails, certificates for CloudFront, export, and imported certificates."
---
# AWS Certificate Manager

<div class="kb-summary">
Certificate Manager (ACM) gives you free certificates for load balancers and CloudFront and renews them by itself. That only works if you use DNS validation, leave the DNS record in place, and really use the certificate.

*Applies to: AWS Certificate Manager · AWS CLI v2*
</div>

```d2
direction: right

r: "Request"
d: "CNAME record\nin DNS"
i: "Issued\nvalid for 198 days"
u: "Load balancer,\nCloudFront"
n: "Renewed 45 days\nbefore the end"

r -> d -> i -> u -> n
n -> u: "by itself"
```

## Before you begin

- You can change the DNS zone of the name.
- You know the Region. A load balancer needs the certificate in **its** Region. **CloudFront** always needs it in `us-east-1`.

## Request a certificate

```bash
aws acm request-certificate --domain-name www.example.com --subject-alternative-names example.com \
  --validation-method DNS --query CertificateArn --output text

aws acm describe-certificate --certificate-arn <arn> \
  --query 'Certificate.DomainValidationOptions[].ResourceRecord' --output table
```

Create the CNAME record that's shown. If the zone is in Route 53, the console has a button for this. **Never delete the record**, because it's needed for each renewal.

A certificate for `*.example.com` covers `www.example.com`, but not `example.com` and not `a.b.example.com`.

## Still "Pending validation"

1. Is the record public? `dig +short CNAME _<value>.www.example.com`
2. Did your DNS provider add the domain a second time (`….example.com.example.com`)?
3. Is there a CAA record that forbids Amazon? `dig CAA example.com`. Allow `amazon.com`, `amazontrust.com`, `awstrust.com` or `amazonaws.com`.
4. Each name in the certificate needs its own record.
5. After 72 hours, the request fails. Then create a new one.

## Certificates that end soon

```bash
aws acm list-certificates --includes keyTypes=RSA_1024,RSA_2048,RSA_3072,RSA_4096,EC_prime256v1,EC_secp384r1,EC_secp521r1 \
  --query 'sort_by(CertificateSummaryList,&NotAfter)[:20].[DomainName,NotAfter,Type,InUse,RenewalEligibility]' --output table
```

Without the list of key types, only some of them are shown.

| Why isn't it renewed? | Solution |
|---|---|
| `InUse` is false | ACM only renews certificates that are used. Remove it if nobody needs it |
| The CNAME record is gone | Create it again |
| Email validation | Somebody has to click a link each time. Change to DNS. AWS ends email validation in 2027 |
| Type `IMPORTED` | ACM never renews these. Import the new one yourself |

ACM reports problems through AWS Health and EventBridge, beginning 30 days before the end. Send these messages to your team, see [AWS Health](../../monitoring/aws-health/index.md).

## Import and replace

```bash
aws acm import-certificate --certificate-arn <existing-arn> \
  --certificate fileb://cert.pem --private-key fileb://key.pem --certificate-chain fileb://chain.pem
```

With `--certificate-arn`, the old one is replaced in place, and load balancers use the new one without a change.

## Use it on a server

Normal public certificates can't be taken out of ACM. For your own servers:

- Request an **exportable** certificate (costs money). You have to install it again after each renewal.
- Or use [ACME](https://docs.aws.amazon.com/acm/latest/userguide/acm-acme.html), which ACM also supports. Programs such as Certbot then get and renew the certificate by themselves. Choose the key type RSA 2048 or ECDSA P-384, because ACM stops ACME requests with P-256 on January 6, 2027.

## The browser still shows the old one

- Look at the certificate that's really sent: `echo | openssl s_client -connect www.example.com:443 -servername www.example.com 2>/dev/null | openssl x509 -noout -subject -enddate`
- Does the name point to another load balancer?
- Is there a proxy or a CDN in front?

More help is on the [TLS pages](../../../../networking/protocols/tls/index.md).

## Sources

- [Renewal with DNS](https://docs.aws.amazon.com/acm/latest/userguide/dns-renewal-validation.html)
- [Renewal fails](https://repost.aws/knowledge-center/certificate-fails-to-auto-renew)
- [Exportable certificates](https://docs.aws.amazon.com/acm/latest/userguide/acm-exportable-certificates.html)
- [End of email validation](https://docs.aws.amazon.com/acm/latest/userguide/email-renewal-validation.html)

## See also

- [Load balancer](../../networking/elastic-load-balancer/index.md)
- [Route 53](../../networking/route-53/index.md)
