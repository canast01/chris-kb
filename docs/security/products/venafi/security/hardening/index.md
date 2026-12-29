---
tags:
  - security
description: "A checklist to protect Venafi servers: IIS host names, a real certificate, TLS, few administrators, network rules, logs and separate accounts."
---
# Venafi — Hardening

<div class="kb-summary">
How to protect the servers that hold your certificates and keys.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
n: "Few networks\nmay connect"
s: "Clean server"
p: "Few admins"
l: "Logs to\nthe SIEM"
n -> s -> p -> l
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- **Access:** local administrator on the servers, and the local master administrator
- **Changes:** test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

!!! danger "Protect it like a CA"
    Someone who controls Venafi can get certificates for your names, and can log in to the servers where it installs them.

## Checklist

- [ ] Only Venafi runs on these servers. No other software, no web browsing
- [ ] Only a few people are administrators, and they use separate admin accounts with MFA
- [ ] Only the networks that need it can reach [the ports](../../architecture/ports.md)
- [ ] The *Default Web Site* is removed from IIS
- [ ] IIS [only accepts your host names](#only-accept-your-host-names)
- [ ] The [self-signed certificate](#replace-the-self-signed-certificate) is replaced
- [ ] [Only TLS 1.2 and 1.3](../encryption/index.md#tls-versions) are on
- [ ] The *Verification Mode* is [Strict](../encryption/index.md#check-other-servers)
- [ ] The daily database account isn't the **owner** of the database
- [ ] Each program has its own account and token, for one folder
- [ ] Logs go to another system, and someone gets alerts
- [ ] You use a [supported version](../../operations/install-upgrade/index.md#supported-versions)

## Only Accept Your Host Names

This stops attacks that send a false host name.

1. In **IIS Manager**, open **Sites**, and select the Venafi site.
2. Click **Bindings**, select the HTTPS binding, and click **Edit**.
3. Enter the name in *Host name*, for example `venafi.example.com`.
4. Do this for each name that people and programs use. **Don't forget the name on the load balancer** and its health check.
5. Do it on each server, and test the web page, the API and your scripts.

## Replace the Self-Signed Certificate

Each new server has a self-signed *Venafi Operational Certificate*. People then learn to click away warnings, so replace it:

1. In the **Policy Tree**, open the folder *Venafi Operational Certificate*, and select the certificate of the server.
2. Clear *Processing Disabled*, and set the type to *Enrollment*.
3. Choose a CA template. Add the server name **and the name on the load balancer** as DNS names.
4. In the **Platforms** tree, check that the server uses this certificate.
5. Click **Renew Now**, and wait until it's ready.
6. Reset IIS on this server, and check the certificate in a browser.

Read the vendor's [exact steps](https://docs.venafi.com/Docs/current/TopNav/Content/Install/t_install_replace_VOC_tpp.php) for your version first.

## Send Logs to Another System

Use a [syslog channel with TLS](../../architecture/integrations/index.md#syslog-with-tls). Set alerts for these:

- Someone becomes *Master Admin*, or rights on a high folder change
- A private key is downloaded
- Many failed sign-ins
- A policy or CA template changes
- **No events at all** for some time

## See also

- [Access control](../access-control/index.md)
- [Vendor: hardening](https://docs.venafi.com/Docs/current/TopNav/Content/Security/co-security-hardening-best-practices.php)
- [Vendor: host names in IIS](https://docs.venafi.com/Docs/current/TopNav/Content/Security/t-security-iis-hardening.php)
- [Vendor: logs with syslog](https://docs.venafi.com/Docs/current/TopNav/Content/Logging/c-logging-sysLogChannelConfig-tpp.php)
