---
description: "vSphere Supervisor authentication: vCenter SSO with kubectl vsphere login, tokens, contexts and external identity providers, from Broadcom's documentation."
tags:
  - security
  - tanzu
  - vmware

---
# Tanzu — Authentication

<div class="kb-summary">
How users sign in to vSphere Supervisor: with vCenter Single Sign-On through the vSphere Plugin for kubectl (kubectl vsphere login --vsphere-username), which writes a token to the kubeconfig, or through an external identity provider registered with the Supervisor and the Tanzu CLI.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system. Earlier versions of this page used `--username`; Broadcom's flag is `--vsphere-username`.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "User"
n_m: "Method" {shape: diamond}
n_k: "kubectl vsphere login\n(token in kubeconfig)"
n_t: "Tanzu CLI"
n_u -> n_m
n_m -> n_k: "vCenter SSO"
n_m -> n_t: "external IdP"
```

## vCenter Single Sign-On

1. Run `kubectl vsphere login --server=<supervisor-ip-or-fqdn> --vsphere-username <user>` and enter the password when
   prompted. For a VKS cluster, add `--tanzu-kubernetes-cluster-name` and `--tanzu-kubernetes-cluster-namespace`.
2. The command writes a configuration file with a JSON Web Token and lists the contexts you can use.
3. Switch with `kubectl config use-context <context>`.

## External Identity Provider

Register an external identity provider with the Supervisor so users can sign in to VKS clusters with the Tanzu CLI.

---

## See also

- [Tanzu — Access Control](../access-control/)
- [Tanzu — Hardening](../hardening/)
