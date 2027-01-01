---
description: "Pure1 security: IAM, API keys, assessments, anomalies and audit."
tags:
  - pure
  - security

---
# Pure1 — Security

<div class="kb-summary">
Pure1 security: access through Everpure IAM roles, API access through registered applications with RSA key pairs, the Security Assessment, CVE and anomaly data, and audit records.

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
n_i: "Everpure IAM"
n_a: "API apps,\nkey pairs"
n_s: "Security Assessment"
n_n: "Anomalies"
n_i -> n_a
n_a -> n_s
n_s -> n_n
```

- Earlier versions of this page used the wrong token type and JWT claims; Pure1 needs `iss`
  (Application ID), `iat` and `exp` only. Unverified claims about SCIM and role names were removed.

## Controls

| Area | Detail |
|---|---|
| People | Everpure IAM roles |
| API | Registered application, RSA key pair; keep the private key encrypted |
| Assessment | Security Assessment (`/assessment/security/insights/arrays`), CVEs (`/assessment/security/cves`) |
| Anomalies | `/assessment/security/anomalies` |
| Audit | `/audits` |

See Everpure's [Pure1 Security](https://support.everpuredata.com/r/pure1-security/pure1-security) documents.

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_assessment_security_cves()
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for x in r.items:
    print(x)
EOF
```

```text title="What to look for"
CVEs that apply to your arrays. Plan upgrades for the ones that matter.
```
