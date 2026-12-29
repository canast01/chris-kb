---
tags:
  - operations
  - security
description: "Read-only scripts: check a CRL, check the certificates of servers, and report certificates on Windows servers."
---
# Certificates — Scripts

<div class="kb-summary">
Three scripts that only read: check a CRL, check servers, and list certificates on Windows.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: right
s: "Script"
a: "0: OK"
b: "2: problem"
c: "3: could not check"
s -> a
s -> b
s -> c
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** a normal user for the CRL and server checks. Administrator on each server for the Windows report
- **Changes:** none. The scripts only read
- **Names:** replace anything in `<angle_brackets>` with your own value

## The Scripts

| Script | What it does | Tested? |
|---|---|---|
| [crl-check.sh](#check-a-crl) | Is the CRL new, and signed by the right CA? | Yes, with test CRLs |
| [cert-expiry-check.sh](../health-checks/index.md#check-the-real-servers) | Asks servers for their certificate | Yes, with test servers |
| [Windows report](#report-for-windows-servers) | Certificates that end soon, on many servers | **No.** Try it on one server first |

## Check a CRL

It needs `openssl`, `curl` and `python3`.

```bash
#!/bin/bash
# crl-check.sh: is the CRL on the web server signed by the right CA, and new enough?
# Usage: ./crl-check.sh <crl-link> <issuing-ca.pem> [hours]     It only reads.
# Exit codes: 0 = OK, 2 = problem found, 3 = UNKNOWN (could not check)
set -uo pipefail
[ $# -ge 2 ] || { echo "Usage: $0 <crl-link> <issuing-ca.pem> [hours]" >&2; exit 3; }
URL=$1; CA=$2; HOURS=${3:-12}
[[ "$HOURS" =~ ^[1-9][0-9]{0,3}$ ]] || { echo "UNKNOWN: hours is not valid" >&2; exit 3; }
openssl x509 -in "$CA" -noout 2>/dev/null || { echo "UNKNOWN: cannot read $CA" >&2; exit 3; }
TMP=$(mktemp -d) || exit 3
trap 'rm -rf "$TMP"' EXIT

curl -fsS -m 20 -o "$TMP/ca.crl" "$URL" || { echo "PROBLEM: cannot download $URL"; exit 2; }
# openssl finds out by itself if the file is DER or PEM
openssl crl -in "$TMP/ca.crl" -noout 2>/dev/null || { echo "PROBLEM: this is not a CRL: $URL"; exit 2; }
openssl crl -in "$TMP/ca.crl" -noout -CAfile "$CA" 2>&1 | grep -q "verify OK" \
  || { echo "PROBLEM: not signed by the CA in $CA"; exit 2; }

NEXT=$(openssl crl -in "$TMP/ca.crl" -noout -nextupdate | cut -d= -f2)
END=$(python3 -c 'import calendar,sys,time; print(calendar.timegm(time.strptime(sys.argv[1], "%b %d %H:%M:%S %Y GMT")))' "$NEXT" 2>/dev/null) \
  || { echo "UNKNOWN: cannot read the date: $NEXT"; exit 3; }
LEFT=$(( (END - $(date +%s)) / 3600 ))
if [ "$LEFT" -lt "$HOURS" ]; then echo "PROBLEM: the CRL ends in $LEFT hours ($NEXT)"; exit 2; fi
echo "OK: the CRL is good for $LEFT more hours ($NEXT)"
```

```text title="Example output (test data)"
OK: the CRL is good for 167 more hours (Jan  5 07:53:43 2027 GMT)
PROBLEM: the CRL ends in -8527 hours (Jan  8 00:00:00 2026 GMT)
PROBLEM: not signed by the CA in root.crt
```

**How many hours?** Take less than the spare time of your CRL, or you get alerts every time. With a new CRL each 7 days and 12 hours of spare time, use 6 hours.

## Report for Windows Servers

It needs *PowerShell Remoting*. Put one server name on each line of `servers.txt`.

```powershell
$days    = 30
$servers = Get-Content .\servers.txt | Where-Object { $_.Trim() }

$found = Invoke-Command -ComputerName $servers -ErrorAction SilentlyContinue -ErrorVariable failed -ArgumentList $days -ScriptBlock {
    param($days)
    Get-ChildItem Cert:\LocalMachine\My |
        Where-Object { $_.NotAfter -lt (Get-Date).AddDays($days) } |
        Select-Object Subject, Issuer, NotAfter, Thumbprint
}
$found | Sort-Object NotAfter | Export-Csv .\certificates.csv -NoTypeInformation

# Servers that did not answer. Don't count them as good
$failed | ForEach-Object { Write-Warning $_ }
"Certificates that end within $days days: $(@($found).Count). Errors: $(@($failed).Count)"
```

A certificate in the store isn't always **in use**. Compare the thumbprint with `netsh http show sslcert`.

## Verify

- [ ] Test each script with something that's wrong. It must say so
- [ ] The job runs with an account that has only the rights it needs
- [ ] Someone gets a message for exit code 2 **and** 3

## See also

- [Health checks](../health-checks/index.md)
- [Commands](../cli-reference/index.md)
- [Venafi scripts](../../../products/venafi/operations/scripts/index.md)
