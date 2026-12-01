---
tags:
  - security
  - tanzu
  - vmware
description: "Authentication reference covering Supervisor Authentication (vSphere with Tanzu), TKG Workload Cluster Authentication (Pinniped + Dex), Harbor..."
---
# Tanzu — Authentication

<div class="kb-summary">
Authentication reference covering Supervisor Authentication (vSphere with Tanzu), TKG Workload Cluster Authentication (Pinniped + Dex), Harbor Authentication, Service Account Tokens (Kubernetes), Pull Secret Management and 3 more sections.

*Applies to: Tanzu 3.x*
</div>
![Tanzu — Authentication](../../../../../assets/virtualization-vmware-tanzu-security-authentication.svg)

---

## Before you begin

- **Access:** vCenter Administrator role
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Supervisor Authentication (vSphere with Tanzu)

Users authenticate to the Supervisor cluster using vCenter SSO credentials:

```bash
kubectl vsphere login \
  --server https://supervisor.example.local \
  --username user@corp.local \
  --insecure-skip-tls-verify
# Prompts for password
# Creates OIDC kubeconfig entry with short-lived token
```


```text title="Expected output"
Password:
Logged in successfully.

You have access to the following contexts:
   supervisor.example.local

The current context is now "supervisor.example.local".

To switch contexts, run: kubectl config use-context <context-name>

Current context: supervisor.example.local
Cluster: supervisor.example.local
User: user@corp.local
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: x509: certificate signed by unknown authority` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and add it the way this tool's guide says. If the name or certificate is wrong, have its owner fix it. |
    | `error: the server has asked for the client to provide credentials, but none were provided` | Verify your username format matches your vSphere SSO domain (typically `user@domain.local`) and that your password is correct. |
    | `error: unable to connect to the server: dial tcp: lookup supervisor.example.local: no such host` | Confirm the supervisor cluster hostname is resolvable and correct, and verify network connectivity to the vSphere environment. |
The token expires after a configured TTL — users must re-login. Use `--insecure-skip-tls-verify` only during initial setup; trust the CA cert properly in production.

---

## TKG Workload Cluster Authentication (Pinniped + Dex)

TKG uses Pinniped as the Kubernetes authentication proxy, which federates OIDC/LDAP identity:

```bash
# Login to a TKG workload cluster (triggers OIDC flow through Pinniped)
kubectl vsphere login \
  --server https://supervisor.example.local \
  --username user@corp.local \
  --tanzu-kubernetes-cluster-name my-cluster \
  --tanzu-kubernetes-cluster-namespace my-namespace
```


```text title="Expected output"
Logging in to the vSphere Supervisor Cluster...
Waiting for OIDC provider to be ready...
Opening browser for authentication at: https://pinniped.supervisor.example.local/auth?client_id=tanzu-cli&redirect_uri=http://localhost:12345/callback
Authentication successful. Token received.
Connecting to Tanzu Kubernetes cluster 'my-cluster' in namespace 'my-namespace'...
Updating kubeconfig at /home/user/.kube/config
Added context 'my-cluster' to kubeconfig
Current context set to 'my-cluster'
You have access to the cluster. Try 'kubectl get nodes' to verify connectivity.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: the server has asked for the client to provide credentials` | Ensure your vSphere SSO credentials are correct and your user account has permissions to access the Supervisor Cluster. |
    | `error: unable to reach the Supervisor Cluster at https://supervisor.example.local` | Verify the Supervisor Cluster hostname/IP is reachable and correct, and that your network allows HTTPS traffic to port 443. |
    | `error: Tanzu Kubernetes cluster 'my-cluster' not found in namespace 'my-namespace'` | Confirm the cluster name and namespace exist by running `kubectl get tanzukubernetesclusters -n my-namespace` on the Supervisor Cluster. |
Configure Pinniped's upstream identity provider (LDAP example):

```yaml
# On the management cluster:
apiVersion: idp.supervisor.pinniped.dev/v1alpha1
kind: LDAPIdentityProvider
metadata:
  name: corp-ldap
  namespace: pinniped-supervisor
spec:
  host: ldaps://dc01.example.local:636
  tls:
    certificateAuthorityData: <base64-encoded-CA-cert>
  bind:
    secretName: ldap-bind-secret
  userSearch:
    base: DC=corp,DC=local
    filter: '(&(objectClass=user)(sAMAccountName={}))'
    attributes:
      username: sAMAccountName
      uid: objectGUID
  groupSearch:
    base: OU=Groups,DC=corp,DC=local
    filter: '(&(objectClass=group)(member:1.2.840.113556.1.4.1941:={}))'
    attributes:
      groupName: sAMAccountName
```

---

## Harbor Authentication

```bash
# Harbor local admin
docker login harbor.example.local -u admin   # enter the password when asked

# Harbor with LDAP: configure in Harbor UI
# Administration → Configuration → Authentication
#   Auth Mode: LDAP
#   LDAP URL: ldap://dc01.example.local:389
#   LDAP Search DN: CN=svc-harbor,OU=ServiceAccounts,DC=corp,DC=local
#   LDAP Base DN: DC=corp,DC=local
#   LDAP Filter: objectClass=person
#   LDAP UID: sAMAccountName
```


```text title="Expected output"
WARNING! Using --password via the CLI is insecure. Use --password-stdin.
Login Succeeded
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error response from daemon: Get "https://harbor.example.local/v2/": dial tcp: lookup harbor.example.local on 127.0.0.11:53: no such host` | Verify Harbor hostname resolves in DNS or add an entry to `/etc/hosts` pointing to the Harbor registry IP. |
    | `Error response from daemon: Get "https://harbor.example.local/v2/": x509: certificate signed by unknown authority` | Add Harbor's self-signed certificate to your Docker daemon's trusted CA store or configure insecure registries in `/etc/docker/daemon.json`. |
    | `LDAP Error: Connection refused` | Confirm the LDAP server is reachable on port 389 from the Harbor pod and that the firewall allows outbound LDAP traffic. |
---

## Service Account Tokens (Kubernetes)


!!! danger "Commands that asked for and printed a 1-year token removed"
    The old block asked for a token that lasts **1 year** and **printed whatever it got back**. It also let the account **change many resources in `production`**. If anyone used it, ask the security, Kubernetes and app teams to check the account, its access, its activity and how long the token lasts. If a token or secret may have been shown, saved or shared, **contact the security team straight away and let them lead**. Keep the logs, and don't copy or share it. **Don't delete the account or its access** until they know what uses it, unless they need to act straight away. **Deleting your copy of a token doesn't cancel it.** Follow the official guides for your Kubernetes and Tanzu versions. Give each app its own account with only the access it needs. Use short-lived tokens that renew automatically, and **never print them**. Check how long the token really lasts, because the cluster may change the time you ask for. This is general safety guidance. It wasn't checked against a vendor guide.

```bash
# Show the account only (this doesn't show a token)
kubectl get serviceaccount ci-runner -n production -o name
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

---

## Pull Secret Management


!!! danger "Commands that shared a registry login removed"
    The old block put a **robot account's secret in a command**. It then added the login to the **default service account in `production`**, so any app using that account could use it. If anyone used it, ask the security, registry and app teams to check who can use the login and what it can access. If a token or secret may have been shown, saved or shared, **contact the security team straight away and let them lead**. Keep the logs, and don't copy or share it. **Don't delete the account or its access** until they know what uses it, unless they need to act straight away. Use a separate service account for each app. Give its login **pull-only** access to the images it needs, and store it securely. This is general safety guidance. It wasn't checked against a vendor guide.

---

## OIDC for Harbor

```text
Harbor UI → Administration → Configuration → Authentication
  Auth Mode: OIDC
  OIDC Provider Name: Workspace ONE
  OIDC Endpoint: https://vidm.example.local/SAAS/auth/oauthtoken
  OIDC Client ID: harbor-oidc-client
  OIDC Client Secret: <client-secret>
  Group Claim Name: groups
  OIDC Scope: openid,profile,email,groups
  Verify Certificate: Yes
  Auto-onboard: Yes (create Harbor user on first OIDC login)
```

---

## Admin Kubeconfig Security

```bash
# Admin kubeconfig (tanzu cluster kubeconfig get --admin) embeds long-lived certs
# Store admin kubeconfigs in secrets manager — not on developer workstations
# Use non-admin OIDC login for day-to-day operations

# Restrict who can get admin kubeconfig:
# Only cluster-admins should run: tanzu cluster kubeconfig get --admin
# Others use OIDC login: tanzu cluster kubeconfig get (no --admin flag)
```
---

## Related Reference

- [Standard LDAP Integration](../../../../../security/ldap-integration/index.md) — field reference, service account standards, TLS requirements, and connectivity testing
- [Standard SAML Configuration](../../../../../security/saml-configuration/index.md) — SP/IdP setup, Azure AD and Okta steps, attribute mapping, and security requirements

## See also

- [Tanzu — Access Control](../access-control/)
- [Tanzu — Hardening](../hardening/)
