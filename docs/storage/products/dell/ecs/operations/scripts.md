---
description: "Read-only ObjectScale (formerly ECS) health snapshot script."
tags:
  - dell
  - operations

---
# ObjectScale (formerly ECS) — Scripts

<div class="kb-summary">
A read-only script that saves ObjectScale (formerly ECS) health data from the Management REST API to a dated folder and reports UNKNOWN if a call fails.

*Applies to: Dell ObjectScale (formerly ECS): ECS 3.8.x and ObjectScale 4.x (checked against the ECS 3.8.x Data Access Guide)*
</div>

## Before you begin

<!-- b1-ecs -->
Facts come from Dell's *ECS 3.8.x Data Access Guide* (Rev 1.3, June 2025) and Dell KB 000296965 (ECS rebranding to ObjectScale). Dell's ECS Administration Guide and the ObjectScale 4.x guides were not available for this rewrite, so administration steps that only those guides cover are left out; use Dell's documentation for them. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "ecs-health.sh"
n_m: "Management REST API :4443"
n_f: "Dated JSON files"
n_s -> n_m: "GET only"
n_m -> n_f
```

- Earlier versions of this page used an `ecscli` tool.
- Use a management user that can read the dashboard, alerts and capacity.

## ecs-health.sh

```bash
#!/usr/bin/env bash
# Read-only ECS health snapshot: logs in, saves five Management REST API responses, logs out.
# Usage: ECS=ecs.example.com CA=ecs-ca.pem ECS_USER=monitor_user ./ecs-health.sh
set -u
: "${ECS:?set ECS}" "${CA:?set CA}" "${ECS_USER:?set ECS_USER}"
OUT="ecs-health-$(date +%Y%m%d-%H%M%S)"; mkdir -p "$OUT"; umask 077
TOKEN=$(curl -s --cacert "$CA" -u "$ECS_USER" -D - -o /dev/null "https://$ECS:4443/login" \
  | awk -F': ' 'tolower($1)=="x-sds-auth-token"{print $2}' | tr -d '\r')
[ -n "$TOKEN" ] || { echo "UNKNOWN: login failed"; exit 3; }
rc=0
for p in /dashboard/zones/localzone /vdc/alerts /object/capacity /tempfailedzone/ /vdc/nodes; do
  f="$OUT/$(echo "$p" | tr -c 'a-z0-9\n' '_' | sed 's/^_//;s/_$//').json"
  code=$(curl -s --cacert "$CA" -o "$f" -w '%{http_code}' -H "X-SDS-AUTH-TOKEN: $TOKEN" \
         -H "Accept: application/json" "https://$ECS:4443$p")
  if [ "$code" = 200 ]; then echo "OK      $p -> $f"; else echo "UNKNOWN $p (HTTP $code)"; rc=3; fi
done
curl -s --cacert "$CA" -o /dev/null -H "X-SDS-AUTH-TOKEN: $TOKEN" "https://$ECS:4443/logout"
echo "Review the files in $OUT"; exit $rc
```

```text title="What to look for"
OK lines name each saved file. UNKNOWN (exit 3) means a login or call failed; nothing was changed.
```

The script only reads. `curl -u` prompts for the password, and the files are readable only by you.
It was tested with a fake `curl`: a good run, a failed login and a failing call. It hasn't been run against a real system.

---

## See also

- [Ecs — Procedures](../procedures/)
- [Ecs — CLI Reference](../cli-reference/)
- [Ecs — Health Checks](../health-checks/)
