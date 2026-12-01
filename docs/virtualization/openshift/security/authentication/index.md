---
tags:
  - security
description: "How to add sign-in providers, manage tokens and safely remove the kubeadmin user."
---
# OpenShift — Authentication

<div class="kb-summary">
How to add sign-in providers, manage tokens and safely remove the kubeadmin user.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

save_the_oauth_settings: "Save the OAuth settings" {shape: rectangle}
add_the_new_provider: "Add the new provider" {shape: rectangle}
keep_every_other_provider: "Keep every other provider" {shape: rectangle}
test_a_new_admin_sign_in: "Test a new admin sign-in" {shape: rectangle}
then_consider_removing_kubeadmin: "Then consider removing kubeadmin" {shape: rectangle}

save_the_oauth_settings -> add_the_new_provider
add_the_new_provider -> keep_every_other_provider
keep_every_other_provider -> test_a_new_admin_sign_in
test_a_new_admin_sign_in -> then_consider_removing_kubeadmin
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

## Change sign-in providers safely

A cluster has **one** `OAuth` object, named `cluster`, and it holds the list of every
provider. Applying a file that lists only your new provider can **remove the others**. Keep
an admin session open, save a copy first, and add to the existing list.

```bash
# Save the current settings
oc get oauth cluster -o yaml > oauth-before.yaml

# Add your provider under spec.identityProviders. Keep the others
oc edit oauth cluster

# Wait until PROGRESSING is False, then test each provider
oc get clusteroperators authentication
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/configuring-identity-providers
```

Store secrets and CA certificates in the `openshift-config` namespace. Use a file that only
you can read for secret values. Don't type them into a command, and delete the file safely
afterwards.

## HTPasswd Identity Provider

!!! warning "Not for production"
    Red Hat says to use htpasswd **only for development environments**.

Leave out `-b`, so that `htpasswd` asks for the password. `-c` creates a **new** file and
replaces an existing one, so use it only once:

```bash
umask 077
htpasswd -c -B users.htpasswd <username>
oc create secret generic htpass-secret --from-file=htpasswd=users.htpasswd -n openshift-config
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/configuring-identity-providers
```

Add this entry to the existing list:

```yaml
- name: my_htpasswd_provider
  mappingMethod: claim
  type: HTPasswd
  htpasswd:
    fileData:
      name: htpass-secret
```

### HTPasswd Update Procedure

```bash
umask 077
oc get secret htpass-secret -n openshift-config -o jsonpath='{.data.htpasswd}' | base64 --decode > users.htpasswd

# Make sure the file lists every user you expect before you continue
cut -d: -f1 users.htpasswd

# Add a user, or remove one
htpasswd -B users.htpasswd <new-user>
htpasswd -D users.htpasswd <old-user>

# Replace the secret
oc create secret generic htpass-secret --from-file=htpasswd=users.htpasswd --dry-run=client -o yaml -n openshift-config | oc replace -f -
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/configuring-identity-providers
```

!!! danger "Protect the password file"
    **`users.htpasswd` contains password hashes, so keep it private.** Test sign-in, and make sure another administrator can sign in. Then store it in an approved, protected place or delete it safely. This is general safety guidance.

!!! warning "Removing someone takes three steps"
    After you replace the secret, also delete their `User` and `Identity` objects.
    **Otherwise, they can keep using a token until it expires.**

```bash
oc delete user <old-user>
oc delete identity my_htpasswd_provider:<old-user>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/configuring-identity-providers
```

## LDAP Identity Provider

Create a secret with the key `bindPassword` and a config map with the key `ca.crt`. Then add
this entry to the list:

```yaml
- name: ldap
  mappingMethod: claim
  type: LDAP
  ldap:
    url: "ldaps://ldap.example.com/ou=users,dc=example,dc=com?uid"
    bindDN: "<bind-dn>"
    bindPassword:
      name: ldap-secret
    ca:
      name: ca-config-map
    insecure: false
    attributes:
      id: ["dn"]
      email: ["mail"]
      name: ["cn"]
      preferredUsername: ["uid"]
```

- `insecure: true` means **no TLS**. Don't use it to get around a certificate error. Fix the
  CA config map instead
- With `insecure: false`, `ldaps://` uses TLS and `ldap://` is upgraded to TLS
- The search must find **exactly one** entry, or sign-in fails. Choose an attribute that's
  unique in your directory

To copy LDAP groups, follow [LDAP group sync](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/ldap-syncing).
Check the results before you give a group any access, especially `cluster-admin`.

## OpenID Connect (OIDC)

Create a secret with the key `clientSecret`. Your provider must allow this redirect address:
`https://oauth-openshift.apps.<cluster_name>.<cluster_domain>/oauth2callback/<idp_provider_name>`

```yaml
- name: oidcidp
  mappingMethod: claim
  type: OpenID
  openID:
    clientID: <client-id>
    clientSecret:
      name: idp-secret
    issuer: https://idp.example.com
    claims:
      preferredUsername: ["preferred_username"]
      name: ["name"]
      email: ["email"]
      groups: ["groups"]
```

## Certificate-Based Authentication

Don't create your own client certificates in the `system:masters` group. The old command
for this isn't in the 4.22 `oc adm` reference. For automation, use a service account with
only the access it needs. The installer's `kubeconfig` signs in with a certificate, so
changing `kubeadmin` **doesn't cancel it**. Protect it like an admin password.

## Token Management

To keep your password and token out of commands, sign in with your browser, or let `oc`
ask for your password. `--web` runs a temporary HTTP server on your computer, so take care
on a computer you share.

```bash
# Choose one
oc login https://api.<cluster_name>.<base_domain>:6443 --web
oc login https://api.<cluster_name>.<base_domain>:6443 -u <username>

# List your own tokens. Their names can't be used to sign in
oc get useroauthaccesstokens
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/managing-oauth-access-tokens
```

| Token | How long it lasts |
|---|---|
| OAuth access token | **24 hours** by default, with no inactivity timeout |
| Projected service account token | The setting is 1 hour by default, with a 10-minute minimum. OpenShift can extend it to **one year**. See [bound tokens](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/bound-service-account-tokens) |

When you request a service account token, set its lifetime with `--duration`. The command
**prints the token**, so don't run it where the screen or output is recorded:

```bash
oc create token <service-account> -n <namespace> --duration 10m
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

## OAuth Configuration Reference

| Field | Purpose |
|---|---|
| `spec.tokenConfig.accessTokenMaxAgeSeconds` | How long access tokens last. The default is 86400 (24 hours) |
| `spec.tokenConfig.accessTokenInactivityTimeout` | The inactivity timeout, such as `30m`. The minimum is `300s` |
| `spec.identityProviders[].mappingMethod` | How identities are linked to users, such as `claim` or `lookup` |

Change these with `oc edit oauth cluster`. After you change the inactivity timeout, wait
until `PROGRESSING` is `False` for both `authentication` and `kube-apiserver`. See
[OAuth settings](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/configuring-internal-oauth).

## Post-Setup: Remove kubeadmin

!!! danger "This can't be undone"
    If no other user has `cluster-admin` when you remove `kubeadmin`, **you must reinstall
    the cluster**. Don't count on an etcd restore to undo this.

1. Add a sign-in provider, and give one named user `cluster-admin`.
2. **In a separate terminal, sign in as that user.** Keep your current admin session open.
3. Check the username and access in the new session:

```bash
# Use a temporary kubeconfig, so this can't use your existing admin login
export KUBECONFIG="$(mktemp)"
oc login https://api.<cluster_name>.<base_domain>:6443 -u <new-admin>
oc whoami
oc auth can-i '*' '*' --all-namespaces
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/removing-kubeadmin
```

Continue only if the username is right and the answer is `yes`. Test a second admin account
as well, in case the first stops working. Get approval, then follow
[Red Hat's steps to remove kubeadmin](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/removing-kubeadmin).

## If sign-in fails

```bash
oc get clusteroperators authentication
oc describe clusteroperator authentication
oc get pods -n openshift-authentication
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

Don't give someone `cluster-admin` just to clear a sign-in error. If nobody can sign in,
use your protected admin kubeconfig, or contact Red Hat Support.

---

## See also

- [OpenShift — Access Control](../access-control/)
- [OpenShift — Hardening](../hardening/)
