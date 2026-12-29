---
tags:
  - operations
  - security
description: "What to check each day, week and month: servers with old certificates, the CA service, CRLs, failed requests and backups."
---
# Certificates — Health Checks

<div class="kb-summary">
What to check each day, week and month, so that no certificate ends by surprise.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: right
d: "Each day\nservers and CRLs"
w: "Each week\nrequests"
m: "Each month\nCA and templates"
d -> w -> m
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** read rights on the CA. For the server check, only a network connection
- **Changes:** none. All commands here only read
- **Names:** replace anything in `<angle_brackets>` with your own value

## Run This Routine

**Each day** (let a script do it):

1. [Check the real servers](#check-the-real-servers).
2. [Check each CRL](#check-the-crls). An old CRL can stop **everything** that uses your CA.
3. Check that the CA runs:

```powershell
Get-Service certsvc
certutil -ping
```

**Each week:**

1. Which certificates end soon, and who has them? See [the list from the CA](../cli-reference/index.md#list-certificates-from-the-ca).
2. Which requests failed, or wait for approval?
3. Open `pkiview.msc`. Every line should be **OK**. Don't delete old entries there: old certificates can still need them.
4. Did the automatic renewals work? Look at the logs of Certbot, cert-manager or Venafi.

**Each month:**

1. When do the CA certificates end? Renew at half of the lifetime.
2. When does the **root CRL** end? Plan the day to power on the root CA.
3. Did the backup work? Test a restore twice a year.
4. Who's in the CA groups? Did someone [change a template](../../security/hardening/index.md#check-the-templates)?

## Check the Real Servers

This script asks each server for its certificate. It finds renewed certificates that nobody installed. It needs Linux with `openssl` and `timeout`.

```bash
#!/bin/bash
# cert-expiry-check.sh — check the certificate each server sends
# Usage: ./cert-expiry-check.sh example.com:443 app.example.com:8443
# Checks the expiry date and name, but not whether the chain is trusted.
# Exit codes: 0 = OK, 2 = problem found, 3 = UNKNOWN (a server could not be checked)
set -uo pipefail
WARN_DAYS="${WARN_DAYS:-14}"   # EXAMPLE: allow time to fix a failed renewal
[ $# -gt 0 ] || { echo "Usage: $0 host:port ..." >&2; exit 3; }
[[ "$WARN_DAYS" =~ ^[1-9][0-9]{0,3}$ ]] || { echo "UNKNOWN: WARN_DAYS is not valid" >&2; exit 3; }
PROBLEMS=0; UNKNOWN=0

for TARGET in "$@"; do
  NAME="${TARGET%:*}"
  # -servername matters: without it, the server may send a different certificate
  CERT=$(timeout 20 openssl s_client -connect "$TARGET" -servername "$NAME" < /dev/null 2> /dev/null \
    | openssl x509 2> /dev/null)
  if [ -z "$CERT" ] || ! END=$(openssl x509 -noout -enddate <<< "$CERT"); then
    echo "UNKNOWN: $TARGET: could not read a certificate"; UNKNOWN=1; continue
  fi
  BAD=""
  openssl x509 -noout -checkend $((WARN_DAYS * 86400)) <<< "$CERT" > /dev/null \
    || BAD="expired, or expires within $WARN_DAYS days"
  openssl x509 -noout -checkhost "$NAME" <<< "$CERT" | grep -q "does match certificate" \
    || BAD="${BAD:+$BAD; }the certificate isn't for $NAME"
  if [ -n "$BAD" ]; then
    echo "PROBLEM: $TARGET: $BAD (${END#notAfter=})"; PROBLEMS=1
  else
    echo "OK: $TARGET (${END#notAfter=})"
  fi
done

[ "$PROBLEMS" -eq 0 ] || exit 2
[ "$UNKNOWN" -eq 0 ] || exit 3
```

```text title="Example output (test data)"
OK: localhost:45551 (Jan 28 09:54:09 2027 GMT)
PROBLEM: localhost:45554: expired, or expires within 14 days (Feb  1 00:00:00 2020 GMT)
UNKNOWN: localhost:45999: could not read a certificate
```

Send an alert for exit code 2 **and** 3. A server that you can't check isn't a good server.

**Behind a load balancer**, check each server with its own address. One of them may have the old certificate.

## Check the CRLs

Use [crl-check.sh](../scripts/index.md#check-a-crl) for each link in your certificates. It checks that the file is new enough, **and** that your CA signed it.

Only checking that the link gives an answer isn't enough. An old CRL, or a sign-in page, also gives an answer.

## When to Send an Alert

Don't use fixed days for all certificates. 60 days is fine for one year, but not for 47 days.

| What is left | What to do |
|---|---|
| One third | It should renew now |
| One quarter | The renewal failed. Open a ticket |
| One tenth | Call the owner |
| 0 | Outage. See [Escalation](../../troubleshooting/escalation/index.md#a-certificate-has-expired) |

These are our examples. Change them if you need more time.

## Verify

- [ ] Stop the check on purpose. Does someone notice that it doesn't run?
- [ ] Add a test server with an old certificate. Does the alert come?
- [ ] Does the alert go to a **team**, not to one person?

## See also

- [Scripts](../scripts/index.md)
- [Diagnostics](../../troubleshooting/diagnostics/index.md)
- [Microsoft: watch the health of AD CS](https://learn.microsoft.com/windows-server/identity/ad-cs/monitor-ad-cs-health-enterprise-pki)
