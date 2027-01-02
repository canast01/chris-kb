---
tags:
  - operations
  - security
search:
  boost: 1.5
description: "Renew a TLS certificate without an outage: a checklist from finding every place it is used, to testing it from another computer, and the way back."
---
# Certificate Renewal Runbook

<div class="kb-summary">
Renew a certificate without an outage. A checklist, with links to the exact commands.

*Applies to: Any TLS certificate for a server, from your own CA or a public one*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Where is\nit used?"
b: "2. New key\nand request"
c: "3. Check what\nthe CA sent"
e: "4. Save the old one,\nthen install"
f: "5. Test from\nanother computer"
a -> b -> c -> e -> f
```
!!! danger "Already expired?"
    Go to [It has expired. What now?](../../../../networking/protocols/tls/expiration/index.md#it-has-expired-what-now) Don't tell people to click the warning away.

## Before you begin

- [ ] Change is approved. Installing can interrupt the service for a moment
- [ ] You know who owns the system, and who can test it
- [ ] You have a way in **without** this certificate, such as SSH or a console

**When to start:** when a third of its time is left. Public certificates get shorter and shorter:

| Made from | Valid at most |
|---|---|
| now | 200 days |
| 15 March 2027 | 100 days |
| 15 March 2029 | 47 days |

Let's Encrypt: **64 days from 10 February 2027**. So let a program renew them: [Automatic renewal](../../../../networking/protocols/tls/expiration/index.md#automatic-renewal).

## 1. Where Is It Used?

This is the step that people forget. The same certificate can be on several servers **and** on the load balancer.

Look at the one in use now, and write down the result:

```bash
openssl s_client -connect <server>:443 -servername <name> </dev/null 2>/dev/null |
  openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```

- [ ] Every server, load balancer and backup server with this certificate
- [ ] **All** names in it. A missing one breaks that address
- [ ] Who made it: your own CA or a public one
- [ ] Does another system have this certificate saved? It needs the new one **first**

## 2. New Key and Request

Make a **new** key each time. With OpenSSL 1.1.1 or later:

```bash
umask 077
openssl req -new -newkey rsa:3072 -nodes \
  -keyout <name>.key -out <name>.csr \
  -subj "/CN=<name>" \
  -addext "subjectAltName=DNS:<name>,DNS:<second-name>"
# Are all names in it?
openssl req -in <name>.csr -noout -text | grep -A1 "Subject Alternative"
```

`umask 077` makes sure that only you can read the key. Send the **`.csr`** to the CA, and **never the key**.

Windows, and how to send it to your own CA: [Request a certificate](../../../certificates/operations/procedures/index.md#request-a-certificate-on-windows).

## 3. Check What the CA Sent

```bash
openssl x509 -in <name>.crt -noout -issuer -dates -ext subjectAltName
# Certificate and key belong together if both lines are the same
openssl x509 -in <name>.crt -noout -pubkey | openssl sha256
openssl pkey -in <name>.key -pubout | openssl sha256
```

- [ ] All names are there, and the end date is right
- [ ] Both lines are the same
- [ ] The CA also sent its **intermediate** certificate

## 4. Save the Old One, Then Install

```bash
# Example for nginx. First the copy, so that you can go back
sudo cp -p <cert-file> <cert-file>.old
sudo cp -p <key-file> <key-file>.old
```

| System | Steps |
|---|---|
| nginx, Linux | [Install on Linux](../../../certificates/operations/procedures/index.md#install-it-on-a-linux-web-server) |
| Windows IIS | [Install on IIS](../../../certificates/operations/procedures/index.md#install-it-on-iis) |
| vCenter | [Machine SSL certificate](../../../../virtualization/vmware/products/vcenter/security/encryption.md#renew-the-machine-ssl-certificate) |
| NetApp ONTAP | [Change the web certificate](../../../../storage/products/netapp/ontap/security/encryption.md#change-the-web-certificate) |
| Domain controller | [LDAPS certificates](../../../../compute/windows-server/active-directory/security/encryption.md#ldaps-certificates) |

**One server first.** Test it, and then do the others.

## 5. Test From Another Computer

[Check the real server](../../../certificates/operations/procedures/index.md#check-the-real-server), for **every** server behind a load balancer. And let somebody use the application.

## Way Back

Something is wrong, and the old certificate is still valid?

1. Put both `.old` files back, **certificate and key**
2. Test the settings: `sudo nginx -t`
3. Reload: `sudo systemctl reload nginx`

## Often Seen

| You see | Reason |
|---|---|
| Still the old end date | not reloaded, or another server answers |
| Works in the browser, not in programs | the intermediate certificate is missing |
| *Key values mismatch* | key and certificate don't belong together |
| Name doesn't match | the name isn't in the list of names |

**Never switch off the certificate check** to make an error go away.

## Verify

- [ ] Every place from step 1 shows the **new** end date
- [ ] Programs that connect to it work, not only the browser
- [ ] Monitoring knows the new date
- [ ] After some days: old key and `.old` files deleted

## See also

- [Certificate procedures](../../../certificates/operations/procedures/index.md)
- [Certificate troubleshooting](../../../certificates/troubleshooting/index.md)
- [Account Unlock](../account-unlock/index.md)
