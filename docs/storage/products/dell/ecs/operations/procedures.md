---
description: "ObjectScale (formerly ECS) administration procedures."
tags:
  - dell
  - operations

---
# ObjectScale (formerly ECS) — Procedures

<div class="kb-summary">
Common ObjectScale (formerly ECS) tasks from Dell's Data Access Guide: create a namespace, give a user an S3 secret key, create a bucket, add a lifecycle expiration rule, and add a namespace retention policy.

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
n_n: "Namespace"
n_k: "Secret key"
n_b: "Bucket"
n_l: "Lifecycle rule"
n_n -> n_k
n_k -> n_b
n_b -> n_l
```

- Earlier versions of this page used an `ecscli` tool.
- Decide compliance, encryption and replication group first ([Design Standards](../architecture/design-standards.md)); compliance can't be added later.

## Create a namespace

```bash
ECS=ecs.example.com     # a node or the management load balancer
CA=ecs-ca.pem             # the CA that signed the ECS management certificate
( umask 077
  curl -s --cacert "$CA" -u admin_user -D - -o /dev/null "https://$ECS:4443/login" \
    | awk -F': ' 'tolower($1)=="x-sds-auth-token"{print $2}' | tr -d '\r' > ~/.ecs-token )
test -s ~/.ecs-token || echo "Login failed: no token returned"
curl -s --cacert "$CA" -X POST -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" -H "Accept: application/json" -H 'Content-Type: application/json' -d '{"namespace": "app1", "default_data_services_vpool": "urn:REPLICATION_GROUP_ID", "is_encryption_enabled": "true", "compliance_enabled": "false", "is_stale_allowed": "false"}' "https://$ECS:4443/object/namespaces/namespace"
curl -s --cacert "$CA" -H "X-SDS-AUTH-TOKEN: $(cat ~/.ecs-token)" "https://$ECS:4443/logout"; rm -f ~/.ecs-token
```

```text title="What to look for"
The new namespace in the response. Get the replication group ID from /data/data-service/vpools first.
```

`is_stale_allowed` turns on Access During Outage for the namespace.

## Give an object user an S3 secret key

1. In the portal, go to **Manage > Users**.
2. In **Object Users**, select **New Object User**, or **Edit** for an existing user.
3. For S3, select **Generate & Add Password**, then copy the key and send it to the user securely.

To rotate a key, generate a second key and set when the first one expires.

## Create a bucket and an expiration rule

```bash
read -rs AWS_SECRET_ACCESS_KEY        # the object user's S3 secret key
export AWS_SECRET_ACCESS_KEY AWS_ACCESS_KEY_ID=app1_user AWS_CA_BUNDLE=ecs-ca.pem
EP=https://ecs.example.com:9021
aws s3api create-bucket --bucket app1-data --endpoint-url "$EP"
aws s3api put-bucket-versioning --bucket app1-data --versioning-configuration Status=Enabled --endpoint-url "$EP"
aws s3api put-bucket-lifecycle-configuration --bucket app1-data --endpoint-url "$EP" \
  --lifecycle-configuration '{"Rules":[{"ID":"expire-old-versions","Status":"Enabled","Filter":{"Prefix":""},"NoncurrentVersionExpiration":{"NoncurrentDays":30}}]}'
```

```text title="What to look for"
No output means success. Errors use the S3 error codes in Known Issues and Error Codes.
```

ECS supports expiration rules only (no archive transitions), up to 1,000 rules per bucket, and none
on file-system-enabled buckets. Expiry waits for any retention period to end.

## Add a namespace retention policy (CAS)

1. In the portal, go to **Manage > Namespace** and select **Edit** for the namespace.
2. Under **Retention Policies**, select **Add**, enter a name and the period, or select **Infinite**.

Changing a policy changes the retention period of every object that uses it.

## Verify

- `aws s3api get-bucket-lifecycle-configuration --bucket app1-data --endpoint-url "$EP"` shows the rule
- The user can list the bucket with their own key

---

## See also

- [Ecs — Health Checks](../health-checks/)
- [Ecs — CLI Reference](../cli-reference/)
- [Ecs — Common Issues](../../troubleshooting/common-issues/)
