---
tags:
  - architecture
description: "How to safely connect OpenShift to vSphere, sign-in, registries, GitOps and storage."
---
# OpenShift — Integrations

<div class="kb-summary">
How to safely connect OpenShift to vSphere, sign-in, registries, GitOps and storage.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

check_the_supported_versions: "Check the supported versions" {shape: rectangle}
limit_the_account: "Limit the account" {shape: rectangle}
test_the_connection: "Test the connection" {shape: rectangle}
roll_out_one_change: "Roll out one change" {shape: rectangle}
monitor_and_review_access: "Monitor and review access" {shape: rectangle}

check_the_supported_versions -> limit_the_account
limit_the_account -> test_the_connection
test_the_connection -> roll_out_one_change
roll_out_one_change -> monitor_and_review_access
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

## vSphere IPI Integration

Use `failureDomains`, `vcenters`, `apiVIPs` and `ingressVIPs` for new installations. The
old flat fields are deprecated. See
[vSphere settings](../../deploy/index.md#install-configyaml-vsphere-ipi) for an example.

Give the vCenter account only the access Red Hat lists, and keep its password in your
vault. Check the supported vSphere versions and storage requirements before you update
either product.

```bash
oc get infrastructure cluster -o jsonpath='{.status.platform}{"\n"}'
oc get clusteroperators storage cloud-controller-manager
oc get storageclass
```

Official help: [Red Hat, preparing to install on vsphere](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_vmware_vsphere/preparing-to-install-on-vsphere).

### Failure domains

Plan regions, zones, storage and networks together. The labels alone **don't make data or
apps highly available**. See
[vSphere settings](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_vmware_vsphere/installation-config-parameters-vsphere).

## LDAP / Active Directory Identity Provider

Use the [LDAP steps](../../security/authentication/index.md#ldap-identity-provider), and
keep every existing provider. Check which groups will be synced before you use
`--confirm`. Don't give `cluster-admin` to a synced group by default. See
[LDAP group sync](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/ldap-syncing).

Only consider removing `kubeadmin` after the
[separate admin test](../../security/authentication/index.md#post-setup-remove-kubeadmin).

## Image Registry Integration

### Built-in OpenShift Registry

Check the registry's current storage before you change it. If you replace its settings,
it can lose access to the existing images.

```bash
oc get configs.imageregistry.operator.openshift.io cluster -o yaml
oc get clusteroperators image-registry
oc get pvc -n openshift-image-registry
```

Official help: [Red Hat, setting up and configuring the registry](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/registry/setting-up-and-configuring-the-registry).

- On bare metal, the registry starts as `Removed`. Set up storage when you switch it to
  `Managed`. Allow at least **100 Gi**
- To run two or more replicas, you need storage that supports `ReadWriteMany`. Block
  storage with one replica isn't highly available
- With `emptyDir`, restarting the registry **deletes every image**. It isn't for production
- Use encryption for outside storage, and keep its keys in your vault

### Air-Gap Mirror with oc mirror

Use [oc-mirror v2](../../deploy/index.md#air-gap-mirror-setup), which creates
`ImageDigestMirrorSet` and `ImageTagMirrorSet` files. If TLS fails, add the right CA.
**Don't turn off TLS checks.**

## cert-manager Integration

Use Red Hat's Operator and
[its guide](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/cert-manager-operator-for-red-hat-openshift).
Test it with a separate app first, then use the
[ingress certificate steps](../../security/encryption/index.md#custom-ingress-wildcard-certificate).
Keep CA private keys safe.

## Argo CD / OpenShift GitOps

Use Red Hat's GitOps guide for your version. Limit each project to the Git repositories,
projects and object types it needs. **Don't let one project manage every object type in
every namespace.** Preview changes and deletions before you turn on automatic sync or
pruning, and test this away from production. Use single sign-on. Don't print the admin
password or put API tokens in commands.

## Advanced Cluster Management (ACM)

Check which ACM versions work with each cluster, and follow Red Hat's guide for your
version. Before you import a cluster, find out **what access the hub will have**. Test each
policy on a few clusters before you enforce it more widely.

## ODF (OpenShift Data Foundation) Storage

Follow Red Hat's ODF guide for your OpenShift and ODF versions. Plan for capacity, failed
nodes and backups. Copies within one cluster **aren't a separate backup**. Start with the
read-only checks below. Don't change Ceph unless Red Hat's guide or Support tells you to.

```bash
oc get storagecluster -n openshift-storage
oc get cephcluster -n openshift-storage
oc get pvc -A
```

Official help: [Red Hat, openshift cli oc](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc).

If the first two commands fail, ODF might not be installed, or you might not have access.

---

## See also

- [OpenShift — How It Works](../how-it-works/)
- [OpenShift — Deploy](../../deploy/)
