---
description: "Pure1 initial setup: telemetry, access, notifications, VM Analytics and API registration, from Everpure's public documentation."
tags:
  - deployment
  - pure
search:
  boost: 1.5

---
# Pure1 — Initial Setup

<div class="kb-summary">
Setting up Pure1: arrays appear once phone home is on; give people access through Everpure IAM, set alert notifications, add VM Analytics if needed, and register an application with a public key for API access.

*Applies to: Everpure (formerly Pure Storage) Pure1 Manage, SaaS (public REST API 1.x, documented through 1.7)*
</div>

## Before you begin

<!-- b1-p1 -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com), the Everpure Certified Pure1 Professional exam objectives, the official Pure1 REST API 1.7 specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)) and Everpure's Python client ([py-pure-client](https://github.com/PureStorage-OpenConnect/py-pure-client)). Pure1 Manage screens change often; check the in-product help for your view. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_t: "Phone home"
n_a: "IAM access"
n_n: "Notifications"
n_k: "API registration"
n_t -> n_a
n_a -> n_n
n_n -> n_k
```

- Pure1 is a cloud service; there's nothing to install for the portal itself.

## Steps

1. Make sure each array has phone home enabled; it then appears in Pure1 Manage.
2. Give users access with Everpure IAM roles.
3. Set alert notification recipients.
4. For VMware visibility, deploy the VM Analytics collector on the Everpure VMware appliance.
5. For the API, create a key pair and register the public key in Pure1 Manage (API Registration) to get an Application ID.

```bash
openssl genrsa -aes256 -out pure1-private.pem 2048
openssl rsa -in pure1-private.pem -outform PEM -pubout -out pure1-public.pem
```

```text title="What to look for"
Two files: the encrypted private key (keep it secret) and the public key you paste into Pure1 Manage.
Commands from Everpure's [key pair guide](https://support.everpuredata.com/r/pure1-manage-rest-api/generate-a-privatepublic-rsa-key-pair).
```

## Verify

- Arrays appear, users can sign in, and the API returns data

---

## See also

- [Pure1 — How It Works](../architecture/how-it-works/)
