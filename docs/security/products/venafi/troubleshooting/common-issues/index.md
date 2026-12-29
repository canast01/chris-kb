---
tags:
  - security
  - troubleshooting
search:
  boost: 1.5
description: "Fix common Venafi problems: a certificate is not renewed or installed, the CA gives an error, the web page is down, no logs or no emails."
---
# Venafi — Common Issues

<div class="kb-summary">
What to check when a certificate or Venafi itself has a problem.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: down
q: "One certificate,\nor all?" {shape: diamond}
o: "Read its red banner"
c: "Same CA?" {shape: diamond}
m: "Check the CA"
s: "Check servers\nand database"
q -> o: "one"
q -> c: "many"
c -> m: "yes"
c -> s: "no"
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- **Access:** *Read* on the certificate. To try again, also *Write*
- **Changes:** **don't revoke a certificate to solve an error.** If a server still uses it, that can cause an outage
- **Names:** replace anything in `<angle_brackets>` with your own value

!!! warning "It ends today?"
    Get a certificate directly from the CA, and install it by hand. Solve the problem in Venafi after that, and then import the certificate.

## A Certificate Isn't Renewed

Check in this order:

1. **Is there a red error banner?** Read it. The [stage number](../known-issues.md#stages) shows where it stopped.
2. **Which type is it?** *Monitoring* only warns. *Unassigned* doesn't even do that.
3. **Is *Processing Disabled* set?** Then nothing happens.
4. **Is automatic renewal turned off**, on the certificate or on a folder above it?
5. **Does it wait for an approval?**
6. Solve the cause, and click **Retry**.

After an upgrade from 24.3 or older, look for the event *Migration - Run Error*. It names a folder with an old locked key type. See [the upgrade page](../../operations/install-upgrade/index.md#changes-that-can-break-things).

## Renewed, but the Server Shows the Old One

1. With *Enrollment*, someone must install it. Venafi doesn't.
2. Was the service restarted or loaded again?
3. Is it on **every** server behind the load balancer, and on the load balancer itself?
4. Click **Validate Now**, and look at [the result](../known-issues.md#validation-results).

## Errors from a Microsoft CA

| Error | Cause | What to do |
|---|---|---|
| `The RPC server is unavailable 0x800706BA` | The network blocks it, or DCOM is off | Open TCP 135 and 49152–65535 to the CA. Test it as shown below |
| `Failed to launch CA communication process` | The Windows service *Secondary Logon* is disabled on the Venafi server | Set it to *Manual* |
| `Denied by policy module` | Often the template doesn't take the name from the request | Set *Supply in the request*, and [protect the template](../../operations/procedures/index.md#add-a-microsoft-ca) |
| Stage 500, `Verify 'CA certificate manager' approval is required` | The CA waits for a manual approval, or the DNS names don't match | Check the template, and the DNS names in the request |

Test from the Venafi server, as the account that Venafi uses. It only reads:

```powershell
certutil -ping -config "<ca_server>\<ca_name>"
```

## Errors from Another CA

1. Has the password or API key at the CA ended?
2. Can the Venafi server reach the CA on port 443? Is there a proxy?
3. Is the domain still validated at the CA?
4. Is there enough money or quota in the CA account?

## An Installation Fails

- Has the password of the device account changed?
- Can the Venafi server reach the device? See [the ports](../../architecture/ports.md)
- Is the disk full, or is the path wrong?
- NetScaler as a pair: in 26.2 it fails while the second one is offline
- **Windows Server 2016 or older, since 26.2:** set `PBE-SHA1-3DES` on the application

## The Web Page Doesn't Work

1. Does it work on another server? Then take the bad one out of the load balancer.
2. Is IIS running (`Get-Service W3SVC`)?
3. Can the server reach the database?
4. Is the certificate of the web page still good?

## Nobody Can Sign In

1. Use the **local** master administrator.
2. Does Active Directory or your sign-in service work?
3. After an upgrade to 26.2: check the [changed SAML and OIDC addresses](../../operations/install-upgrade/index.md#changes-that-can-break-things).

## No Logs in the Log System

1. **After an upgrade to 26.2:** with TLS, the certificate of the log server must have exactly what is in the field *Host*. See [Syslog with TLS](../../architecture/integrations/index.md#syslog-with-tls).
2. Does the service *Logging* run on at least one server?
3. Does a notification rule send the events to this channel?
4. After a database restore: is the [service broker](../../operations/backup-restore/index.md#the-database-is-lost) on?

## A Network Scan Finds Nothing

- Can the Venafi server reach the targets on these ports?
- Are the targets IPv4? IPv6 doesn't work here
- Is the target in the *Exclusions*?
- Did the job run, or is it only planned?

## Verify

- The banner is gone, and the certificate has a new end date
- The **real server** shows the new certificate
- Other certificates with the same CA work too

## See also

- [Known issues and codes](../known-issues.md)
- [Diagnostics](../diagnostics/index.md)
- [Vendor: errors explained](https://docs.venafi.com/Docs/current/TopNav/Content/Certificates/r-cert-errors-explained.php)
- [Vendor article: RPC server is unavailable](https://knowledgebase.paloaltonetworks.com/KCSArticleDetail?lang=en_US&id=kA1hj0000001XoLCAU)
- [Vendor article: CA communication process](https://knowledgebase.paloaltonetworks.com/KCSArticleDetail?lang=en_US&id=kA1hj00000019nlCAA)
- [Vendor article: stage 500](https://knowledgebase.paloaltonetworks.com/KCSArticleDetail?lang=en_US&id=kA1hj0000001IiwCAE)
