---
tags:
  - architecture
  - security
description: "How certificates work here: an offline root CA, an issuing CA with AD CS, public CAs, and the web server for the CRLs."
---
# Certificates — Architecture

<div class="kb-summary">
How your own certificate authority is built: an offline root, an issuing CA, and a web server for the CRLs.
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>The two CAs, the way of a certificate, and how revocation works.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Autoenrollment, Certbot, cert-manager, Venafi and web servers.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Names, keys, lifetimes, and when to renew.</span>
</a>

</div>

## Overview

```d2
direction: down
r: "Root CA\nswitched off, in a safe"
i: "Issuing CA\nAD CS, always on"
c: "Servers, computers,\nusers"
w: "Web server\nfor the CRLs"
r -> i: "signs"
i -> c: "issues"
i -> w: "publishes"
c -> w: "check"
```

| Part | What it does | On the network? |
|---|---|---|
| Root CA | Signs only the certificates of the issuing CAs | **Never** |
| Issuing CA | Issues certificates each day | Yes |
| Public CA | For websites that everyone can open | At the vendor |
| Web server for CRLs | Shows which certificates are revoked | Yes, over HTTP |

More: [How it works](how-it-works/index.md).

## See also

- [Ports](ports.md)
- [Build a CA](../deploy/pki-deployment/index.md)
- [Protect the CA](../security/hardening/index.md)
