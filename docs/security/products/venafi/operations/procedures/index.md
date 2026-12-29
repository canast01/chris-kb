---
tags:
  - operations
  - security
description: "Daily Venafi tasks step by step: request, renew, download, install and revoke a certificate, fix an error, find certificates and add a CA."
---
# Venafi — Procedures

<div class="kb-summary">
The most common tasks in Venafi, step by step.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
r: "Request"
a: "Approve\nif needed"
i: "Install"
v: "Check the\nreal server"
n: "Renew in time"
r -> a -> i -> v -> n
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- **Access:** rights on the folder that you work in: *View*, *Read*, *Write* and *Create*. To revoke, also *Revoke*. To download a private key, also *Private Key Read*
- **Changes:** a new certificate on a live server can cause an outage if it's wrong. Try it with a test certificate first
- **Names:** replace anything in `<angle_brackets>` with your own value

## Request a Certificate

1. In the Certificate Manager menu, open **Inventory > Certificates**, and click **Create a New Certificate**.
2. Choose the folder. **The folder decides the rules:** which CA, which key size and who must approve.
3. Choose the [management type](#choose-the-management-type).
4. Enter the name, and add **every** DNS name that people use as a *Subject Alternative Name*. Browsers only look there.
5. Choose the CA, and click **Create Certificate**.

If someone must approve it, the certificate waits until they do.

## Choose the Management Type

| Type | Venafi warns you | Venafi gets the new certificate | Venafi installs it |
|---|---|---|---|
| Unassigned | **No** | No | No |
| Monitoring | Yes | No | No |
| Enrollment | Yes | Yes | No. You do it |
| Provisioning | Yes | Yes | Yes |

!!! warning "Unassigned certificates can expire without a warning"
    Use *Unassigned* only for a short time, for example right after a network scan. Then give each certificate an owner and another type.

## Renew a Certificate

1. Find it in **Inventory > Certificates**.
2. Click **Renew Now**.
3. Wait until the status is good. If there's a red banner, see [Fix an error](#fix-an-error).
4. For *Enrollment*: download it, and install it yourself. **A renewed certificate does nothing until it's on the server.**
5. [Check the real server](#check-the-real-server).

By default, Venafi renews automatically, **30 days** before the end. You can change both on the folder.

## Download a Certificate

1. Find the certificate, and choose **Download**.
2. Choose the format. For Windows and Java, that's mostly PKCS#12. For Linux, it's mostly PEM.
3. Set a strong password for the file. Send the password another way than the file.
4. Delete the file when it's installed.

**PKCS#12 isn't in the list?** You don't have *Private Key Read*, or Venafi doesn't have the key. That's normal if someone made the CSR elsewhere, or if a network scan found the certificate.

## Let Venafi Install It

1. Set the type to **Provisioning**.
2. On the certificate, click **Add Installation**.
3. Choose or create the device, and choose what runs there.
4. Try *Track and validate* first. It only looks. Choose *automate installation* when this works.
5. Venafi needs a login on the device. Give this account only the rights that it needs.

## Fix an Error

Open the certificate, and read the red banner. **Solve the cause first.** Then choose:

| Button | What it does |
|---|---|
| **Retry** | Does the last step again. Mostly the right one |
| **Restart** | Forgets the error, and starts from the beginning |
| **Reset** | Forgets the error, and **stops**. The certificate isn't renewed |

What each number means: [Known issues](../../troubleshooting/known-issues.md#stages).

## Revoke a Certificate

!!! danger "You can't undo this"
    Programs that check for it stop trusting the certificate. If a server still uses it, that can cause an **outage**.

1. Is the private key stolen? Tell your security team first.
2. Get a **new certificate with a new key**, install it everywhere, and check it.
3. Then open the old one in the **History** tab, and revoke it there.
4. Choose the right reason. If you use the API, keep the comment under 250 characters. Longer ones fail in 26.2.
5. Look again later. **If a revocation fails, Venafi doesn't try again by itself.** Click **Retry**.

For DigiCert CertCentral and GlobalSign MSSL, you can't revoke from the *History* tab. Do it at the CA.

## Find Certificates on the Network

1. Open **Configuration > Jobs**, and click **+ Create New Job > Network Discovery**.
2. Enter the targets: IP address, range, CIDR, host name, or `<ip>:<port>`. IPv6 doesn't work here.
3. Add **placement rules**. The first rule that fits decides the folder.
4. Choose a default folder for the rest. Its type should be *Unassigned*.
5. **Tell the network and security teams first.** A scan can look like an attack.
6. Click **Create & Run**, or set a schedule. You can set times when it must not run.

## Add a Microsoft CA

1. Use an account only for this. On the CA it needs *Read*, *Issue and Manage Certificates* and *Request Certificates*. On each template it needs *Read* and *Enroll*.
2. In the certificate template, the subject must be **supplied in the request**.

    !!! danger "Protect this template"
        Anyone who can enroll with it can ask for **any name**, even an administrator's. Allow only the Venafi account, and don't allow *Client Authentication* unless you need it.

3. In the **Policy Tree**, add a user name credential, and then a **CA Template > Microsoft**.
4. Enter the host name and the service name, which is the CA's own common name. Click **Retrieve**, and choose the template.
5. Request a test certificate before other people use it.

## Check the Real Server

```bash
openssl s_client -connect <server>:443 -servername <server> </dev/null 2>/dev/null |
  openssl x509 -noout -subject -issuer -dates -fingerprint -sha256
```

Do the certificate and key files belong together? Both lines must be the same:

```bash
openssl x509 -in server.crt -noout -pubkey | openssl sha256
openssl pkey -in server.key -pubout | openssl sha256
```

## Verify

- The real server shows the **new** end date, and not only Venafi
- Every server behind a load balancer has it
- **Validate Now** in Venafi shows success
- The certificate has an owner

## See also

- [Common issues](../../troubleshooting/common-issues/index.md)
- [Commands with vcert](../cli-reference/index.md)
- [Vendor: create a certificate](https://docs.venafi.com/Docs/current/TopNav/Content/Aperture/t-get-new-cert-aperture-tpp.php)
- [Vendor: about revoking](https://docs.venafi.com/Docs/current/TopNav/Content/Certificates/c-cert-revoking-manually-about.php)
- [Vendor: Microsoft CA settings](https://docs.venafi.com/Docs/current/TopNav/Content/Drivers/r-MSCertServerCATempObjSettings-tpp.php)
