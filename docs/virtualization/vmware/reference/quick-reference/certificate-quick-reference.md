---
tags:
  - reference
  - vmware
description: "Find which VMware certificate expires, when, and which page fixes it."
---
# Certificate Quick Reference

<div class="kb-summary">
Which certificate is it, when does it expire, and where is the fix?

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Can you log in\nto vCenter?" {shape: diamond}
b: "Administration ->\nCertificate Management"
c: "Check the dates\nover SSH"
d: "Expires within\n6 months?" {shape: diamond}
e: "Plan the renewal"
f: "Check again\nnext month"
g: "Expired: follow the\ncertificate page"

a -> b: yes
a -> c: no
b -> d
d -> e: yes
d -> f: no
c -> g
```

## Check the dates

**In the vSphere Client:** go to **Administration → Certificates → Certificate Management**. You see the vCenter certificate, the sign-in (STS) certificate and the trusted roots ([KB 318968](https://knowledge.broadcom.com/external/article/318968)).

**With SSH on vCenter.** This only reads ([KB 343041](https://knowledge.broadcom.com/external/article/343041)):

```bash
for store in $(/usr/lib/vmware-vmafd/bin/vecs-cli store list | grep -v TRUSTED_ROOT_CRLS); do
  echo "[*] Store: $store"
  /usr/lib/vmware-vmafd/bin/vecs-cli entry list --store "$store" --text | grep -ie "Alias" -ie "Not After"
done
```

**The sign-in (STS) certificate isn't in that list.** Check it in the vSphere Client, or with Broadcom's `vCert` tool ([KB 385107](https://knowledge.broadcom.com/external/article/385107)).

**Any server, from your own computer:**

```bash
openssl s_client -connect vcenter.example.com:443 -servername vcenter.example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -enddate
```

## Which one is it?

| What you see | Look at |
|---|---|
| The browser warns about vCenter | vCenter's own (machine SSL) certificate |
| Nobody can log in, or "503" | Several, often the STS certificate |
| One product can't connect after a renewal | That product still trusts the old certificate |
| NSX or an Aria product shows a warning | The certificate of that product |

Then follow [Certificate issues](../../operations/troubleshooting/certificate-issue.md).

## Rules

- **Never delete certificates by hand** without a backup and the steps from Broadcom
- Broadcom says to replace the STS certificate if it ends within **6 months** ([KB 318968](https://knowledge.broadcom.com/external/article/318968))
- After a renewal, check the login, the hosts, backup, NSX and monitoring

## See also

- [Certificate rotation](../../operations/runbooks/certificate-rotation.md)
- [Certificate renewal planning](../../operations/runbooks/certificate-renewal-planning.md)
- [Quick reference](index.md)
