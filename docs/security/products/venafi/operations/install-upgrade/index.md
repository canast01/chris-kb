---
tags:
  - operations
  - security
description: "Install and upgrade Venafi Trust Protection Foundation: supported versions, upgrade paths, requirements, upgrade steps and changes in 26.2."
---
# Venafi Lifecycle

<div class="kb-summary">
Which versions are supported, and how to install and upgrade.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
c: "Check: tool,\npath, changes"
t: "Test it"
b: "Back up the key\nand database"
u: "Upgrade server\nby server"
v: "Renew a test\ncertificate"
c -> t -> b -> u -> v
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- **Access:** local administrator on the servers, the local master administrator of Venafi, and the **owner account** of the database
- **Changes:** test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## Supported Versions

A version gets fixes for **2 years**. After that, there are 2 more years of help, but **without fixes**.

| Version | Released | Fixes until | Help until |
|---|---|---|---|
| 26.1 | 28 May 2026 | 28 May 2028 | 28 May 2030 |
| 25.3 | 16 Nov 2025 | 16 Nov 2027 | 16 Nov 2029 |
| 25.1 | 17 Apr 2025 | **16 Apr 2027** | 16 Apr 2029 |
| 24.3 | 23 Sep 2024 | **Ended 22 Sep 2026** | 22 Sep 2028 |
| 24.1 | 22 Apr 2024 | **Ended 21 Apr 2026** | 21 Apr 2028 |

Version **26.2** came out in December 2026, and wasn't in the [vendor's list](https://knowledgebase.paloaltonetworks.com/KCSArticleDetail?lang=en_US&id=kA1hj00000014UjCAI) yet.

## Can I Go There Directly?

| You have | Way to 26.2 |
|---|---|
| 24.3, 25.1, 25.3 or 26.1 | Directly |
| 24.1 or older | **First 25.1 on all servers**, then 26.2 |

## What a Server Needs

- Windows Server 2016, 2019, 2022 or 2025, **with a desktop**, installed from English media
- At least 4 cores, 16 GB memory and 5 GB free disk
- IIS, .NET 4.8, URL Rewrite 2.1 and Visual C++ (32 and 64 bit). From 25.3 also the *WebView2 Evergreen Runtime*
- No *Default Web Site* in IIS
- SQL Server 2014 to 2022, English, on **another** server
- Two database accounts: an **owner**, only for install and upgrade, and one with few rights for each day
- At least two servers behind a load balancer

## Install

1. Prepare Windows and IIS, and create an empty database.
2. Run `UpgradeReadiness.exe`, as described below. It works for new servers too.
3. Run the installer, and follow the Configuration Console.
4. Choose the encryption: a software key, an HSM or both. **[Export the software key](../backup-restore/index.md#export-the-software-key) right away.**
5. Save the local master administrator in a password vault.
6. Add the second server, **with the same key**.
7. Replace the [self-signed certificate](../../security/hardening/index.md#replace-the-self-signed-certificate).

## Changes That Can Break Things

Read the vendor's [full list](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php) first. The most important ones:

| From version | What changes | Do this first |
|---|---|---|
| 26.2 | Log server with TLS: the certificate must have exactly the name or IP address in the field *Host* | Check the certificate, or **no more logs arrive** |
| 26.2 | PKCS#12 files use new encryption. Windows Server 2016 and older can't read them | For these servers, set `PBE-SHA1-3DES` on the application |
| 26.2 | ACME version 1 is gone | Move clients to version 2 |
| 26.2 | VikingCloud and QuoVadis are gone as CAs | Move the certificates to another CA |
| 26.2 | Sign-in with SAML or OIDC: some addresses change, and settings only move if SAML is on | Test the sign-in, and have a local administrator ready |
| 26.2 | The API checks requests more strictly | Test your scripts |
| 26.1 | Entrust isn't its own CA any more. It moved to Sectigo | Move the CA templates |
| 26.1 | Reports can't be sent by FTP | Use SFTP or a Windows share |
| 25.1 | If a folder has a **locked** old key type, such as RSA 1024, the upgrade never finishes. Nothing shows an error, only the event *Migration - Run Error* | Change the folder's rule first |
| 25.1 | Windows Server 2012 isn't supported | New servers |
| 21.3 | API keys are gone | Use [tokens](../../security/authentication/index.md#tokens) |

## Before the Upgrade

1. Test it with a **recent copy** of the database, in a closed network. **Never connect a test server to the live database:** the upgrade changes it.
2. At most 7 days before, run this on **every** server, in PowerShell as administrator:

    ```powershell
    .\UpgradeReadiness.exe
    ```

    It only checks, and writes a report. Solve everything that says **FAIL**. The tool is in the release file, next to the installer.

3. [Export the software key](../backup-restore/index.md#export-the-software-key).
4. Have the password of the database owner ready.

## Upgrade One Server After Another

This works without an outage if you have two or more servers behind a load balancer.

1. Take the first server out of the load balancer.
2. Wait until nobody is connected: `netstat -an | findstr ESTABLISHED`
3. In the **Configuration Console > Product**, stop all services, IIS too. If Windows restarts a service by itself, turn that off first.
4. Close the console, and sign out other users.
5. **Back up the database.**
6. In a command prompt as administrator, run `PaloAltoNetworksTrustProtectionFoundationInstall-26.2.x.msi`.
7. Enter the local master administrator and the database owner.
8. Start the services. Open `https://localhost/Aperture` on the server, and sign in.
9. Put the server back in the load balancer.
10. Do the same with the next server.

**Other ways:** you can replace each server with a new one, for example for a new Windows. Or you stop all servers and upgrade them together, which means an outage.

## If It Goes Wrong

The first server changes the database. So **you can't just go back to the old version**: you need the database backup **and** the old program on all servers. Contact [support](../../troubleshooting/escalation/index.md) before you do this.

## Verify

- All servers show the same new version in the *System Status*
- **Renew a test certificate**, from the request to the installation
- Logs still arrive in the log system
- Sign-in, notifications and your scripts work

## See also

- [Known issues in 26.2](../../troubleshooting/known-issues.md)
- [Vendor: upgrade paths](https://docs.venafi.com/Docs/current/TopNav/Content/Install/r-supported-upgrade-paths-tpp.php)
- [Vendor: upgrade one server after another](https://docs.venafi.com/Docs/current/TopNav/Content/Install/r-rolling-upgrade-in-place.php)
- [Vendor: check tool](https://docs.venafi.com/Docs/current/TopNav/Content/Install/t-upgrade-readiness.php)
- [Vendor: server requirements](https://docs.venafi.com/Docs/current/TopNav/Content/Install/r-deploy-windows-server.php)
