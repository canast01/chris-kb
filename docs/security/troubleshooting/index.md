---
tags:
  - security
  - troubleshooting
search:
  boost: 1.5
description: "Security platform troubleshooting — certificate validation failures, CyberArk vault connectivity, Venafi policy errors, MFA authentication issues, and..."
---
# Security — Troubleshooting

<div class="kb-summary">
Security platform troubleshooting — certificate validation failures, CyberArk vault connectivity, Venafi policy errors, MFA authentication issues, and SIEM connectivity problems.
</div>

<div class="kb-grid kb-grid-1">
<a class="kb-card" href="authentication-failures/"><strong>Authentication Failures</strong><span>AD, Kerberos, LDAP, certificate, and MFA authentication failure diagnosis and resolution.</span></a>
</div>

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
symptom_index: "Symptom Index" {shape: rectangle}
tls_certificate_failures: "TLS / Certificate Failures" {shape: rectangle}
cyberark_vault_connectivity: "CyberArk Vault Connectivity" {shape: rectangle}
mfa_duo_troubleshooting: "MFA / Duo Troubleshooting" {shape: rectangle}
kerberos_authentication_failures: "Kerberos Authentication Failures" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> symptom_index: investigate
symptom -> tls_certificate_failures: investigate
symptom -> cyberark_vault_connectivity: investigate
symptom -> mfa_duo_troubleshooting: investigate
symptom -> kerberos_authentication_failures: investigate
symptom_index -> resolution
tls_certificate_failures -> resolution
cyberark_vault_connectivity -> resolution
mfa_duo_troubleshooting -> resolution
kerberos_authentication_failures -> resolution
```

## Symptom Index

| Symptom | Component | First steps |
|---|---|---|
| Certificate not trusted | PKI / TLS | Check chain, expiry, CA trust store |
| CyberArk account locked | CyberArk | Check CPM log; check max allowed requests |
| Venafi policy violation error | Venafi | Check policy zone; verify CSR attributes |
| MFA push not arriving | MFA / Duo | Check Duo proxy; verify user enrolled |
| LDAP bind failing | Identity | `ldapsearch` test; check svc account password |
| SIEM not receiving logs | SIEM | Check syslog forwarding; firewall UDP/514 or TCP/514 |
| Kerberos auth fails | AD / DNS | Check NTP sync; `klist -e`; check SPN |

## TLS / Certificate Failures

```bash
# Check certificate chain
openssl s_client -connect host:443 -servername host.example.com 2>&1 | \
  grep -E 'verify|subject|issuer|Cipher|Protocol'

# Check expiry
openssl x509 -noout -dates -in /etc/ssl/certs/cert.crt

# Check if CA in trust store
openssl verify -CAfile /etc/ssl/certs/ca-certificates.crt cert.crt
```

**Expected output:** Chain check shows `verify return:1` for each cert in the chain and `Verification: OK` at the end. `openssl verify` returns `cert.crt: OK`. Absence of `OK` or presence of `verify error:num=` indicates a chain or trust store problem.

See [TLS Troubleshooting](../../networking/protocols/tls/troubleshooting/) for detailed steps.

## CyberArk Vault Connectivity

```bash
# Test vault reachability (port 1858)
nc -zv vault.corp.local 1858

# Test CPM → target account
# Review: PrivateArk → Monitoring → Last PM Action log

# Verify CPM service running
sc query CyberArk_CPM   # Windows
```

**Expected output:** `nc` returns `Connection to vault.corp.local port 1858 [tcp] succeeded`. `sc query CyberArk_CPM` shows `STATE: 4 RUNNING`. If connection refused, check firewall rule for TCP 1858 between the CPM server and the Vault.

## MFA / Duo Troubleshooting

```text
Symptom: User not receiving push
Check:
1. Mobile app connectivity (iOS/Android not blocked by corporate MDM)
2. Duo Authentication Proxy: tail /var/log/duo/authproxy.log
3. User enrolled: Duo Admin Panel → Users → search user
4. Failopen vs failclosed: check duoproxy.cfg fail_mode
```

## Kerberos Authentication Failures

```bash
# Check time sync (< 5 min drift required)
date; ntpq -pn
timedatectl status

# List current Kerberos tickets
klist -e

# Test kinit
kinit username@CORP.LOCAL
klist

# Check SPN
setspn -L hostname   # Windows
ldapsearch -H ldap://dc -D "CORP\admin" -W -b "DC=corp,DC=local" "(servicePrincipalName=HTTP/host.corp.local)"
```
