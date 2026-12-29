---
tags:
  - troubleshooting
  - venafi
  - certificates
  - known-issues
description: "What the Venafi stage numbers and validation results mean, and the known issues in version 26.2 from the vendor's release notes."
---
# Venafi Trust Protection Platform — Known Issues and Error Codes

<div class="kb-summary">
What the stage numbers and results mean, and the known issues in 26.2.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
a: "0 to 450\nkey and request"
b: "500 to 750\nat the CA"
c: "800 to 1100\ninstallation"
d: "1200\ncheck"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- Note the exact error, the stage number, the time and your version
- **Don't revoke a certificate to solve an error**

## Stages

| Stage | What Venafi does | If it stops here |
|---|---|---|
| 0 | Starts | Look at the settings |
| 100, 200 | Prepares the store on the server | Login on the server, path, rights |
| 300 | Makes the private key | Key type and size |
| 400 | Makes the CSR | Names, and the rules on the folder |
| 500 | Sends it to the CA | The CA, its login and the template |
| 600 | Waits for the approval at the CA | Someone must approve it |
| 700 | Gets the certificate | Is it ready at the CA? |
| 800–899 | Installs it | Login, path and rights on the server |
| 1100 | Restarts the program | Rights to restart |
| 1200 | Checks the result | See below |
| 1400 | Revokes | Click **Retry**. It doesn't try again by itself |
| 1500, 1600 | Changes trusted CAs | Rights on the server |

From 500 to 750, the server that's set on the **CA template** does the work. Before that, it's the one for the certificate. So look at the log of the right server.

## Validation Results

| Result | It means |
|---|---|
| Hostname not resolved | DNS doesn't know the name |
| Connection failure | Server off, firewall or wrong port |
| Host did not present a certificate | Something answers, but not with TLS |
| Old version found | **The new certificate isn't installed yet** |
| Unexpected certificate found | Another certificate that Venafi knows |
| Unmanaged certificate found | A certificate that Venafi doesn't know. Who put it there? |
| Incomplete chain | The server doesn't send all certificates between it and the root |

## Known Issues in 26.2

The number is the vendor's. Look in the [release notes](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/Readme.php) for your exact version, because fixes come later.

| Number | Problem |
|---|---|
| 79849 | An error message on **Workflow > Requests > Pending** |
| **75433** | Through the API, someone who isn't an approver can approve |
| 64316 | Database error with *Always On*, while it syncs or when the service broker is off |
| 91418 | Error when you change the database account to a gMSA |
| 88704 | Microsoft CA: a request with the *external communicator* attribute fails |
| 64668 | NetScaler pair: fails while the second one is offline |
| 86617 | Java keystore on Windows: fails at stage 200 when the key is made on the server |
| 91130 | A certificate credential can't use a PKCS#12 file with encryption that Venafi doesn't support |
| 89654 | HydrantID: a renewal makes a completely new certificate |
| 67644 | A scan finds a certificate again with other DNS names, but Venafi renews it with the **old** names |
| 68813 | A renewal with your own CSR fails if you change the details first |
| 66367 | Revoking through the API fails if the comment is longer than 250 characters |

## Changes in 26.2 That Look Like Errors

| You see | Why |
|---|---|
| Logs stop after the upgrade | [Stricter check of the log server's certificate](../architecture/integrations/index.md#syslog-with-tls) |
| Old Windows servers can't read a PKCS#12 file | New encryption. Set `PBE-SHA1-3DES` for them |
| Scripts get errors from the API | Requests are checked more strictly |
| ACME clients stop | Version 1 is gone |

More: [all changes](../operations/install-upgrade/index.md#changes-that-can-break-things).

## See also

- [Common issues](common-issues/index.md)
- [Vendor: stages](https://docs.venafi.com/Docs/current/TopNav/Content/Certificates/r-cert-lifecycle-stages.php)
- [Vendor: validation results](https://docs.venafi.com/Docs/current/TopNav/Content/Validation/r-validation-results-tpp.php)
- [Certificates — Known issues](../../../certificates/troubleshooting/known-issues.md)
