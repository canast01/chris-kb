---
tags:
  - operations
  - security
description: "Losing a Certificate Authority's private key is an unrecoverable event — every certificate it issued becomes untrusted."
---
# Certificates — Backup & Restore

<div class="kb-summary">
Losing a Certificate Authority's private key is an unrecoverable event — every certificate it issued becomes untrusted.
</div>

 This page covers the full backup and restore lifecycle for both Windows Active Directory Certificate Services (ADCS) and OpenSSL-based private CAs, including key ceremony documentation, PKCS#12 export, and validated restore procedures.

---

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

participant "Source\n(Backup Restore)" as SRC
participant "Backup Engine" as ENG
participant "Target / Vault" as TGT

SRC -> ENG: Backup Strategy Overview
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Backup / Restore Workflow
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Windows ADCS  Backup
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: PKCS12 (PFX) Export
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: OpenSSL Private CA  Backup
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Windows ADCS  Restore Procedure
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done

@enduml
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Backup Strategy Overview

| Component | What to Back Up | Tool |
|---|---|---|
| Windows CA private key | CA certificate + private key | `certutil -backupKey` |
| Windows CA database | Issued certificate database | `certutil -backupDB` |
| Windows CA configuration | Registry hive under `HKLM\SYSTEM\CurrentControlSet\Services\CertSvc` | `reg export` |
| OpenSSL CA | `ca.key`, `ca.crt`, `index.txt`, `serial`, `crlnumber` | `openssl`, filesystem copy |
| PKCS#12 bundle | Certificate + chain + key (portable) | `openssl pkcs12` / `certutil` |
| Issued end-entity certs | PEM/PFX archives | Application-specific |

---

## Backup / Restore Workflow

![Backup / Restore Workflow](../../../../assets/security-certificates-operations-backup-restore-mermaid-svg.svg)

---

## Windows ADCS — Backup

### Back Up the CA Private Key

```cmd
REM Back up the CA private key and certificate to a password-protected PFX
REM Run on the CA server as a local administrator

certutil -backupKey C:\CABackup\
```

This creates a `.p12` file in the target directory. Protect it with a strong password when prompted.

Let `certutil` ask for the password. Don't put it in a script or command, where other users or logs could show it. Keep the password in a vault: **you need it to restore the CA**. If the key is in an HSM, use the vendor's steps. See [certutil](https://learn.microsoft.com/windows-server/administration/windows-commands/certutil).

### Back Up the CA Database

```cmd
REM Back up the CA database (issued certificates, pending requests, CRL)
certutil -backupDB C:\CABackup\

REM Incremental backup (since last full)
certutil -backupDB C:\CABackup\ Incremental
```

The target directory will contain:
- `<CAName>.edb` — Extensible Storage Engine (ESE) database
- `<CAName>*.log` — Transaction logs

### Back Up the CA Registry Configuration

```cmd
REM Export the CA registry hive
reg export "HKLM\SYSTEM\CurrentControlSet\Services\CertSvc" C:\CABackup\CertSvc.reg /y
```

### Full ADCS Backup Script

```powershell
# Run as administrator on the CA. certutil asks for a password for the key.
$ErrorActionPreference = "Stop"
$BackupRoot = "C:\CABackup\$(Get-Date -Format 'yyyyMMdd-HHmmss')"   # use a protected folder
New-Item -ItemType Directory -Path $BackupRoot | Out-Null

# certutil and reg are separate programs, so check each exit code
function Assert-LastExit($Step) {
    if ($LASTEXITCODE -ne 0) { throw "CA backup FAILED at: $Step (exit code $LASTEXITCODE)" }
}
certutil -backupKey $BackupRoot;  Assert-LastExit "key"
certutil -backupDB $BackupRoot;   Assert-LastExit "database"
reg export "HKLM\SYSTEM\CurrentControlSet\Services\CertSvc\Configuration" "$BackupRoot\Configuration.reg" /y
Assert-LastExit "registry"

foreach ($Pattern in "*.p12", "Configuration.reg", "Database\*.edb", "Database\certbkxp.dat") {
    $Files = @(Get-ChildItem -Path (Join-Path $BackupRoot $Pattern) -File -ErrorAction SilentlyContinue)
    if ($Files.Count -eq 0 -or @($Files | Where-Object Length -eq 0).Count -gt 0) {
        throw "CA backup FAILED: missing or empty file: $Pattern"
    }
}
Write-Host "Backup files created in $BackupRoot"
```

If the CA has a `CAPolicy.inf` file (`%windir%\CAPolicy.inf`), back that up too. Copy everything to a protected system and test a restore. See Microsoft's [backup steps](https://learn.microsoft.com/windows-server/identity/ad-cs/migrate-certification-authority#perform-backups).

---

## PKCS#12 (PFX) Export

PKCS#12 bundles a certificate, its private key, and the chain into a single portable file. Use this format for CA migration, archival, and handing off certificates between systems.

### Windows — Export with certutil

```cmd
REM Export a certificate by thumbprint from the local machine store
certutil -exportpfx -p "StrongPassphrase" My <Thumbprint> C:\export\cert.pfx
```

### OpenSSL — Create a PKCS#12 Bundle

```bash
# Combine certificate, private key, and CA chain into a PFX
openssl pkcs12 -export \
  -in server.crt \
  -inkey server.key \
  -certfile ca-chain.pem \
  -out server.pfx \
  -name "server.corp.example.com"
```


```text title="Expected output"
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `unable to load private key` | Verify the private key file path is correct and the file has read permissions (`chmod 600 server.key`). |
    | `Error outputting keys and certificates` | Ensure the certificate file (server.crt) and CA chain file (ca-chain.pem) are in PEM format and not corrupted; validate with `openssl x509 -in server.crt -text -noout`. |
    | `MAC verification failure` | Make the PFX again, and let `openssl` ask for the password. Keep a strong password. |
### OpenSSL — Import a PKCS#12 Bundle

```bash
# Extract certificate from PFX
openssl pkcs12 -in server.pfx -clcerts -nokeys -out server.crt

# Extract the private key. This file is NOT encrypted, so only you can read it (umask 077).
( umask 077; openssl pkcs12 -in server.pfx -nocerts -noenc -out server.key )

# Extract CA chain from PFX
openssl pkcs12 -in server.pfx -cacerts -nokeys -out ca-chain.pem
```


```text title="Expected output"
(no output — command completes silently)
(no output — command completes silently)
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error opening input file server.pfx` | Verify the PFX file exists in the current directory with `ls -la server.pfx` and correct the path if needed. |
    | `Mac verify failure` | Check the password. Let `openssl` ask for it instead of putting it in the command. |
    | `unable to load private key` | If extracting the key fails silently, the PFX may be corrupted or the `-nodes` flag was omitted; re-export the PFX from the certificate authority or use `-nodes` to skip encryption on the output key. |
---

## OpenSSL Private CA — Backup

The OpenSSL CA directory structure must be backed up atomically (while no signing operations are in progress).

### Typical OpenSSL CA Directory

![Certificates — Backup & Restore — Diagram](../../../../assets/security-certificates-operations-backup-restore-diagram.svg)

### Backup Command

Stop signing certificates while you make the backup. Encrypt it with a backup **public** key, so no password is typed in a command, where other users could see it. **Keep the private key on another system.** Without it, you can't restore the backup.

```bash
( set -euo pipefail
umask 077
CA_DIR="/etc/ssl/CA"
RECIPIENT="<backup-key-fingerprint>"
OUT="/backup/ca-backup-$(date +%Y%m%d-%H%M%S).tar.gz.gpg"
WORK=$(mktemp -d)               # holds an unencrypted copy for a moment, so use an encrypted disk
trap 'rm -rf "$WORK"' EXIT

[ -s "$CA_DIR/ca.key" ] && [ -s "$CA_DIR/ca.crt" ] && [ -f "$CA_DIR/index.txt" ] && [ -s "$CA_DIR/serial" ] \
  || { echo "ERROR: CA files are missing" >&2; exit 1; }
[ ! -e "$OUT" ] || { echo "ERROR: $OUT already exists" >&2; exit 1; }
tar -czf "$WORK/ca.tar.gz" -C "$(dirname "$CA_DIR")" "$(basename "$CA_DIR")"
tar -tzf "$WORK/ca.tar.gz" > /dev/null
gpg --batch --encrypt --recipient "$RECIPIENT" --output "$WORK/ca.gpg" "$WORK/ca.tar.gz"
[ -s "$WORK/ca.gpg" ]
cp "$WORK/ca.gpg" "$OUT.part"
cmp "$WORK/ca.gpg" "$OUT.part"
mv "$OUT.part" "$OUT"
echo "Backup saved: $OUT"
)
```

```text title="Example output (test data)"
Backup saved: /backup/ca-backup-20261129-050000.tar.gz.gpg
```

Copy the backup to another system, then **test a restore** there. If the CA key is in an HSM, use the vendor's backup steps for the key instead.

### Verify CA Key Integrity

!!! warning "Don't compare MD5 hashes of the modulus"
    Two failed commands give the **same hash**, so missing files can look like a match.
    `d41d8cd98f00b204e9800998ecf8427e` is the MD5 hash of **nothing**. Our old example
    showed it as a success. The old check can also say that a correct EC key and
    certificate **don't** match.

```bash
( set -euo pipefail
KEY="/etc/ssl/CA/ca.key"
CERT="/etc/ssl/CA/ca.crt"

# Compare the public keys. This works for RSA and EC, and stops if a file can't be read.
KEY_PUB=$(openssl pkey -in "$KEY" -pubout) && [ -n "$KEY_PUB" ] || { echo "UNKNOWN: cannot read $KEY" >&2; exit 3; }
CERT_PUB=$(openssl x509 -in "$CERT" -noout -pubkey) && [ -n "$CERT_PUB" ] || { echo "UNKNOWN: cannot read $CERT" >&2; exit 3; }
if [ "$KEY_PUB" = "$CERT_PUB" ]; then echo "MATCH"; else echo "NO MATCH" >&2; exit 1; fi
)
```

```text title="Example output (test data)"
MATCH
```

---

## Windows ADCS — Restore Procedure

### Prerequisites

- OS reinstalled or clean Windows Server instance
- CA backup files, the key password, and `CAPolicy.inf` if the CA had one
- The old CA is off the network. **Never run two copies of the same CA.**

### Steps

!!! danger "Follow Microsoft's order"
    - **Import the key first**, then set up the CA role with that **existing key**.
      Don't create a new key.
    - If you're replacing a server and need to remove the old CA, do that **before** you
      install the new one. Doing it afterwards can make the new CA **unusable**. See
      [moving a CA](https://learn.microsoft.com/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/move-certification-authority-to-another-server).
    - Use the same CA name and type. Check the rules if the server name is different.

Follow all of Microsoft's [migration steps](https://learn.microsoft.com/windows-server/identity/ad-cs/migrate-certification-authority). In short:

1. Import the CA certificate and private key. For an HSM, use the vendor's steps.
2. If the old CA had a `CAPolicy.inf` file, review it and copy it to `%windir%`.
3. Install the CA role. Choose **Use existing private key**, then pick the imported certificate.
4. Stop the service and restore the database. Use the **parent** of the `Database` folder:

```cmd
net stop certsvc
certutil -f -restoredb "<backup-folder>"
```

5. **Back up the new server's CA registry settings.** Then review the old `.reg` file, and correct or remove server names and paths that don't apply. Don't import it without checking it.
6. Import the reviewed file, start the service, and check the result:

```cmd
reg import "<reviewed-file>.reg"
net start certsvc
certutil -ping
certutil -cainfo
```

7. Check the templates, the issued and revoked certificates, and the CRL locations. When everything is right, publish new CRLs with `certutil -CRL`, then check that clients can download them. **Publishing on the CA doesn't prove that clients can get them.** See [CRL publishing](https://learn.microsoft.com/windows-server/identity/ad-cs/operate-certificate-revocation-crl-cdp).

---

## OpenSSL CA — Restore Procedure

The backup is unpacked into a **new folder** and checked before anything live changes. Stop everything that uses the CA first. Make sure this is the latest backup: **an older one can reuse serial numbers or lose revocations**.

```bash
( set -euo pipefail
umask 077
BACKUP="/backup/<backup-file>.tar.gz.gpg"
CA_DIR="/etc/ssl/CA"
PARENT=$(dirname "$CA_DIR")
NEW=$(mktemp -d "$PARENT/ca-restore.XXXXXX")
trap 'rm -f "$NEW/ca.tar.gz"' EXIT

# gpg stops with an error if the file is damaged or the key is wrong
gpg --decrypt --output "$NEW/ca.tar.gz" "$BACKUP"
tar -tzf "$NEW/ca.tar.gz" > /dev/null
tar -xzf "$NEW/ca.tar.gz" -C "$NEW"
DIR="$NEW/$(basename "$CA_DIR")"
[ -s "$DIR/ca.key" ] && [ -f "$DIR/index.txt" ] && [ -s "$DIR/serial" ]

# The key and certificate must match
KEY_PUB=$(openssl pkey -in "$DIR/ca.key" -pubout) && [ -n "$KEY_PUB" ]
CERT_PUB=$(openssl x509 -in "$DIR/ca.crt" -noout -pubkey) && [ -n "$CERT_PUB" ]
[ "$KEY_PUB" = "$CERT_PUB" ] || { echo "ERROR: the key and certificate don't match" >&2; exit 1; }

read -r -p "Checked the date, index.txt and serial in $DIR? Type RESTORE: " OK
[ "$OK" = "RESTORE" ]
OLD=""
if [ -e "$CA_DIR" ]; then
  OLD="$CA_DIR.old.$(date +%Y%m%d%H%M%S)"
  mv "$CA_DIR" "$OLD"
fi
if ! mv "$DIR" "$CA_DIR"; then
  if [ -n "$OLD" ]; then mv "$OLD" "$CA_DIR"; fi   # put the old folder back
  exit 1
fi
echo "Restored. Old folder: ${OLD:-none}"
)
```

```text title="Example output (test data)"
Restored. Old folder: /etc/ssl/CA.old.20261129050500
```

Check the owner, permissions, serial number, CRL number and revoked certificates **before you sign anything**. The old folder still contains the private key, so protect it. Delete it securely only once the restored CA has been checked.

---

## Key Ceremony Documentation

A key ceremony is the formal, witnessed procedure for generating or accessing a CA's root private key. It should be documented and signed off by at least two authorized personnel.

### Ceremony Checklist

| Step | Action | Witness Required |
|---|---|---|
| 1 | Verify identity of all participants | Yes |
| 2 | Confirm air-gapped environment (or HSM) | Yes |
| 3 | Generate CA key pair with specified algorithm and key length | Yes |
| 4 | Record key fingerprint / serial in the ceremony log | Yes |
| 5 | Encrypt key material and split into ≥2 key custodians (Shamir's Secret Sharing or dual-control) | Yes |
| 6 | Store encrypted copies in separate physical locations | Yes |
| 7 | Destroy plaintext key material from ceremony host | Yes |
| 8 | Sign ceremony log | Yes |
| 9 | Schedule next ceremony date | No |

### Ceremony Log Template Fields

```text
Date/Time (UTC):
Location:
CA Distinguished Name:
Key Algorithm / Length:
Serial Number:
SHA-256 Thumbprint:
Participants (Name / Role / Signature):
Key Custodians:
Backup Locations:
Next Ceremony Date:
```

---

## Backup Schedule and Retention

| Backup Type | Frequency | Retention | Storage |
|---|---|---|---|
| CA database (full) | Weekly | 6 months | Encrypted, off-site |
| CA database (incremental) | Daily | 30 days | Encrypted, on-site |
| CA private key | At key generation / change only | Forever | HSM or offline vault |
| CA registry config | After any config change | 6 months | With DB backup |
| PKCS#12 export (offline copy) | Quarterly ceremony | Forever | Fireproof, off-site |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [Certificates — Procedures](../procedures/)
- [Certificates — Health Checks](../health-checks/)
- [Certificates — CLI Reference](../cli-reference/)
- [Certificates — Scripts](../scripts/)
- [Certificates — Install and Upgrade](../install-upgrade/)
- [Certificates — Common Issues](../../troubleshooting/common-issues/)
