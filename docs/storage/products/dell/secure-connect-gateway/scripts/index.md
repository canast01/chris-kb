---
tags:
  - dell
description: "A small tested script that checks the certificate on the gateway web page, and why the old gateway scripts were removed."
---
# Secure Connect Gateway — Scripts

<div class="kb-summary">
A small script that checks the certificate on the gateway's web page, and why the old scripts were removed.

*Applies to: Secure Connect Gateway 5.x (virtual edition)*
</div>

!!! danger "Don't use saved copies of the old scripts"
    They used **gateway commands and API addresses we couldn't find in Dell's guides**, and the wrong port. A script like that can report a problem that isn't there, or hide a real one. One of them also turned off certificate checks.

```d2
direction: down
run: "Run the script"
q1: "Did it get a certificate?" {shape: diamond}
unk: "UNKNOWN: not a pass"
q2: "Does it end soon?" {shape: diamond}
bad: "EXPIRES SOON: plan a renewal"
ok: "OK: the date is fine"
run -> q1
q1 -> unk: "No"
q1 -> q2: "Yes"
q2 -> bad: "Yes"
q2 -> ok: "No"
```

## Certificate Check

It reads the certificate on port 5700 and warns you if it ends within 30 days. **It doesn't sign in or change anything.** It doesn't check who issued the certificate, or whether alerts reach Dell.

```bash
#!/bin/bash
# Check when the certificate on the gateway's web page ends. Read-only.
# Usage: ./gateway_cert_check.sh <gateway> [port] [days]
host="$1"; port="${2:-5700}"; days="${3:-30}"

unknown() { echo "UNKNOWN: $1. This isn't a pass."; exit 3; }

[[ -n "$host" ]] || unknown "no gateway name given"
[[ "$port" =~ ^[0-9]+$ && "$days" =~ ^[0-9]+$ ]] || unknown "port and days must be numbers"

cert=$(openssl s_client -connect "$host:$port" -servername "$host" </dev/null 2>/dev/null | openssl x509 2>/dev/null)
[[ -n "$cert" ]] || unknown "no certificate from $host:$port"
end=$(openssl x509 -noout -enddate <<< "$cert" | cut -d= -f2)
[[ -n "$end" ]] || unknown "can't read the end date"

if openssl x509 -noout -checkend $((10#$days * 86400)) <<< "$cert" >/dev/null; then
  echo "OK: $host:$port certificate ends $end"
else
  echo "EXPIRES SOON: $host:$port certificate ends $end"
  exit 2
fi
```

```text title="Expected output"
OK: gateway01.example.com:5700 certificate ends Mar 14 12:00:00 2027 GMT
```

## Run It

1. Save it as `gateway_cert_check.sh` on an admin computer with Bash and OpenSSL
2. Read it, so you know what it does
3. Run `chmod +x gateway_cert_check.sh`
4. Run `./gateway_cert_check.sh <gateway>`. You can add a port and a number of days
5. Check the result:

| Result | Exit code | What to do |
|---|---|---|
| `OK` | 0 | Nothing |
| `EXPIRES SOON` | 2 | Plan a renewal with Dell's guide. It also covers a certificate that has already ended |
| `UNKNOWN` | 3 | **Not a pass.** Check the name, the network and port 5700 |

It was tested against public websites, not a real gateway. If a firewall drops the connection, it can wait a minute or more before it answers.

## Check for Missing Systems

The most useful check is comparing **your own list** with what the gateway or CloudIQ shows. Use the script on [Dell AIOps — Health Checks](../../dell-aiops/operations/health-checks.md#find-missing-systems).

## Before You Write Your Own

- Take API addresses from **Dell's guide for your version**
- Use an account that can only read
- Keep passwords out of the script and the command line
- Treat a blank or failed answer as **unknown**, never as healthy
- Test what happens when the gateway is off

## See also

- [CLI Reference](../cli-reference/index.md)
- [Operations](../operations/index.md)
- [Dell AIOps — Scripts](../../dell-aiops/scripts/index.md)
