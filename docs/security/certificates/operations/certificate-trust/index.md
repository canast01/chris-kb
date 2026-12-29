---
tags:
  - operations
  - security
description: "Make Windows, Ubuntu, RHEL, Java, Python and containers trust your own certificate authority, and remove an old one."
---
# Certificate Trust Store Management

<div class="kb-summary">
How to make computers and programs trust your own CA: Windows, Linux, Java, Python and containers.

*Applies to: Windows, Ubuntu, Debian, RHEL and similar, Java, and common programs*
</div>

```d2
direction: right
r: "Root CA\ncertificate"
g: "Windows\nGroup Policy"
l: "Linux\nsystem store"
j: "Java\ncacerts"
p: "Programs with\ntheir own list"
r -> g
r -> l
r -> j
r -> p
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** administrator on the computer. For Group Policy, rights to edit the policy
- **Changes:** a trusted root can vouch for **any** website or server. Add only a CA that your security team approved
- **Names:** replace anything in `<angle_brackets>` with your own value

!!! danger "Check the fingerprint first"
    Compare it with the one that you got **another way**, for example on paper from the PKI team. Then add it.

```bash
openssl x509 -in root-ca.crt -noout -subject -fingerprint -sha256
```

**Add only the root.** The servers must send the intermediate themselves.

## Windows, Many Computers

In an Active Directory forest with an enterprise CA, or after `certutil -dspublish`, the root arrives by itself. Otherwise:

1. Open **Group Policy Management**, and make a policy for the right computers.
2. Go to **Computer Configuration > Policies > Windows Settings > Security Settings > Public Key Policies > Trusted Root Certification Authorities**.
3. Right-click, choose **Import**, and pick the root certificate.
4. Test on one computer:

```powershell
gpupdate /force
Get-ChildItem Cert:\LocalMachine\Root | Where-Object Subject -like "*<root-ca-name>*" | Format-List Subject, Thumbprint, NotAfter
```

## Windows, One Computer

```powershell
Import-Certificate -FilePath .\root-ca.cer -CertStoreLocation Cert:\LocalMachine\Root
```

## Ubuntu and Debian

The file must be **PEM**, must end in `.crt`, and must have **one** certificate.

```bash
sudo cp root-ca.crt /usr/local/share/ca-certificates/root-ca.crt
sudo update-ca-certificates
```

Snap programs, also browsers, [don't use this store](https://documentation.ubuntu.com/server/how-to/security/install-a-root-ca-certificate-in-the-trust-store).

## RHEL, Rocky and AlmaLinux

```bash
sudo cp root-ca.crt /etc/pki/ca-trust/source/anchors/
sudo update-ca-trust extract
trust list --filter=ca-anchors | grep -i -A3 "<root-ca-name>"
```

See [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/securing_networks/using-shared-system-certificates_securing-networks).

## Java

Java has its own list. Import it into the Java that the program **really uses**:

```bash
"$JAVA_HOME/bin/keytool" -importcert -cacerts -alias <root-ca-name> -file root-ca.crt
```

It asks for the password of the list, and shows the fingerprint. Compare it, then type `yes`.

- A Java update can replace this list. A separate file for your program is safer. Start the program with `-Djavax.net.ssl.trustStore=<file>`.
- **"Alias already exists":** compare the fingerprints. If it's a new CA, use a new alias.
- On RHEL, Java from Red Hat uses the system store.

## Programs with Their Own List

| Program | What to do |
|---|---|
| Firefox | Uses the Windows and macOS stores by default in new versions. On Linux, use a policy |
| Python `requests` | Set `REQUESTS_CA_BUNDLE` to a file with **all** CAs that it needs |
| Node.js | Set `NODE_EXTRA_CA_CERTS` to your root file |
| Git | `git config --global http.sslCAInfo <file>` |
| Containers | Add the root when you build the image. The store of the host doesn't count |

**Don't turn the check off** to make an error go away. Then anyone can listen in.

## Remove a Root

1. Find out who still uses certificates from this CA. The list on the CA helps.
2. Replace those certificates first.
3. Remove the root where you added it: the policy, the Linux folder, or the Java list. Run the update command again.
4. Old signed files and emails can show a warning after that.

## Verify

From the computer, without any special options:

```bash
curl -sS -o /dev/null -w "%{http_code}\n" https://<internal-host>/
```

A number like `200` or `401` means that the certificate is trusted. An error with `(60)` means it isn't. See [Common issues](../../troubleshooting/common-issues/index.md).

## See also

- [Build a CA](../../deploy/pki-deployment/index.md)
- [Microsoft: distribute with Group Policy](https://learn.microsoft.com/windows-server/identity/ad-cs/distribute-certificates-group-policy)
- [Microsoft: trusted and blocked roots](https://learn.microsoft.com/windows-server/identity/ad-cs/configure-trusted-roots-disallowed-certificates)
