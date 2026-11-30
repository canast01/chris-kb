---
tags:
  - security
description: "How to encrypt etcd, replace certificates, trust a private CA and check image signatures."
---
# OpenShift — Encryption

<div class="kb-summary">
How to encrypt etcd, replace certificates, trust a private CA and check image signatures.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

choose_what_to_protect: "Choose what to protect" {shape: rectangle}
check_your_backups: "Check your backups" {shape: rectangle}
make_one_change: "Make one change" {shape: rectangle}
wait_for_the_rollout: "Wait for the rollout" {shape: rectangle}
check_that_it_worked: "Check that it worked" {shape: rectangle}

choose_what_to_protect -> check_your_backups
check_your_backups -> make_one_change
make_one_change -> wait_for_the_rollout
wait_for_the_rollout -> check_that_it_worked
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

## Encryption Options Reference

| What | How |
|---|---|
| etcd | `spec.encryption.type` on the `APIServer`. **Off by default** |
| Routes and the web console | `spec.defaultCertificate` on the Ingress Controller |
| Public API address | A named certificate on the `APIServer`. **Never for `api-int`** |
| Private CAs | `spec.trustedCA` on the cluster-wide `Proxy` |
| Image signatures | `ClusterImagePolicy` or `ImagePolicy` |
| Storage | Depends on your storage. Follow its vendor's guide |

## Enable etcd Encryption at Rest

OpenShift supports `aesgcm` and `aescbc`. Red Hat's guide doesn't recommend one over the
other. Both encrypt the **values** in secrets, config maps, routes and OAuth access and
authorize tokens. They don't encrypt resource types, namespaces or object names.

!!! warning "Don't back up etcd while encryption is in progress"
    The backup might be **only partly encrypted**. Wait until all three checks below show
    `EncryptionCompleted`. It can take 20 minutes or more.

```bash
# Set spec.encryption.type to aesgcm or aescbc
oc edit apiserver cluster

# All three must show EncryptionCompleted
oc get openshiftapiserver -o=jsonpath='{range .items[0].status.conditions[?(@.type=="Encrypted")]}{.reason}{"\n"}{.message}{"\n"}{end}'
oc get kubeapiserver -o=jsonpath='{range .items[0].status.conditions[?(@.type=="Encrypted")]}{.reason}{"\n"}{.message}{"\n"}{end}'
oc get authentication.operator.openshift.io -o=jsonpath='{range .items[0].status.conditions[?(@.type=="Encrypted")]}{.reason}{"\n"}{.message}{"\n"}{end}'
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/etcd/etcd-encrypt
```

No output isn't proof that it finished. Then take a new
[etcd backup](../../operations/backup-restore/index.md#etcd-backup-procedure). Its
`static_kuberesources` file holds the keys. **Store it separately from the snapshot, but
keep both.** You need both to restore.

### etcd Encryption Key Rotation

OpenShift changes the keys **every 7 days** and keeps up to 10 old ones. If you change the
encryption type, it re-encrypts the data automatically. `identity` **turns encryption
off** and decrypts the data. Check all three results after any change.

## Custom Ingress (Wildcard) Certificate

The certificate must cover `*.apps.<clustername>.<domain>` in its subject alternative
names. Put the wildcard certificate first in the file, then any intermediates, then the
root CA. The private key mustn't be encrypted, so protect the file.

!!! warning "Changing the trusted CA affects every node"
    Changing **only** the trusted CA doesn't reboot nodes, but it **restarts kubelet and
    CRI-O** on each one. Changing other proxy settings, such as `noProxy`, **reboots every
    node**. Plan a maintenance window.

If your CA isn't already trusted, do the [next section](#add-custom-ca-trust-bundle) first.

```bash
oc create secret tls <secret> --cert=<chain.crt> --key=<private.key> -n openshift-ingress
oc patch ingresscontroller.operator default -n openshift-ingress-operator --type=merge -p '{"spec":{"defaultCertificate":{"name":"<secret>"}}}'
oc get clusteroperators ingress
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/configuring-certificates
```

Don't edit or delete the keys in `router-certs-default` to force a new certificate. To
renew your own certificate, replace the contents of **your** secret and keep its name. The
router loads the new certificate without a rollout:

```bash
oc create secret tls <secret> --cert=<new-chain.crt> --key=<new-private.key> -n openshift-ingress --dry-run=client -o yaml | oc replace -f -
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/configuring-certificates
```

Check the new expiry date and test several routes.

## Custom API Server Certificate

!!! danger "Never use api-int"
    Don't add a named certificate for `api-int.<cluster_name>.<base_domain>`. It will
    **leave the cluster degraded**.

The first one you add starts a rollout of the API server pods, but doesn't reboot any
nodes. First, check `spec.servingCerts.namedCertificates`. Keep any existing entries,
because a merge patch **replaces the whole list**.

```bash
oc create secret tls <secret> --cert=<chain.crt> --key=<private.key> -n openshift-config
oc get apiserver cluster -o yaml

# Add your certificate and keep the others
oc edit apiserver cluster

# Wait until AVAILABLE is True and PROGRESSING is False
oc get clusteroperators kube-apiserver
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/configuring-certificates
```

If a renewed certificate comes from a different root CA, some apps may reject it until they
trust the new one. Make sure clients trust that CA **before** you switch.

## Add Custom CA Trust Bundle

`spec.trustedCA` points to **one** config map. If it's already set, add your CA to that
config map. Don't point it to a new one that leaves out the existing CAs.

```bash
oc get proxy cluster -o yaml

# Only if trustedCA isn't already set
oc create configmap custom-ca --from-file=ca-bundle.crt=<ca.crt> -n openshift-config
oc patch proxy/cluster --type=merge --patch='{"spec":{"trustedCA":{"name":"custom-ca"}}}'

# Watch the nodes and operators
oc get nodes
oc get clusteroperators
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/configuring-certificates
```

## Secret Management

OpenShift secrets are base64-encoded, which **isn't encryption**. Turn on etcd encryption
and limit who can read secrets. If you use an outside secret store, follow its vendor's
guide for your version. Never copy a pod's service account token into a command.

## Image Signature Verification

Use `config.openshift.io/v1`. This changes settings on **every node**. Test the policy on
one small scope first. If it's wrong, it can **stop images from being pulled**.

```yaml
apiVersion: config.openshift.io/v1
kind: ClusterImagePolicy
metadata:
  name: require-signed-images
spec:
  scopes:
  - registry.example.com/my-team
  policy:
    rootOfTrust:
      policyType: PublicKey
      publicKey:
        keyData: <base64-public-key>
    signedIdentity:
      matchPolicy: MatchRepoDigestOrExact
```

- Don't change the `openshift` policy, or use a name that starts with `openshift`
- Don't block the OpenShift release repositories
- If you mirror the release images, **mirror their signatures too**

See [image signatures](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/nodes/nodes-sigstore-using). For mirrors, use
`ImageDigestMirrorSet` and `ImageTagMirrorSet`. See
[disconnected installation](../../deploy/index.md#air-gap-mirror-setup).

## cert-manager Operator

Use Red Hat's cert-manager Operator and
[its guide](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/cert-manager-operator-for-red-hat-openshift) to set up
issuers. Test with a staging issuer and a separate app before you change the ingress or API
certificate. Keep CA private keys out of Git and tickets.

## Certificate Lifecycle Reference

OpenShift manages many of its own certificates. Find out what manages a certificate before
you touch it. **Don't remove annotations or secret contents to force a new one.** See
[certificate types](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/certificate-types-and-descriptions). If control plane
certificates have expired, use
[Red Hat's recovery guide](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/backup_and_restore/control-plane-backup-and-restore) and
contact Red Hat Support.

---

## See also

- [OpenShift — Hardening](../hardening/)
- [OpenShift — Health Checks](../../operations/health-checks/)
