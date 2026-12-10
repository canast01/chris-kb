---
description: "vSphere Supervisor and vSphere Kubernetes Service (formerly vSphere with Tanzu and TKG Service): namespaces, clusters, networking and lifecycle, from Broadcom's documentation."
tags:
  - tanzu
  - vmware

---
# vSphere Supervisor and VKS (Tanzu)

<div class="kb-summary">
vSphere Supervisor (formerly vSphere with Tanzu) turns vSphere clusters into a Kubernetes platform: vSphere Namespaces give teams resources, and vSphere Kubernetes Service (VKS, formerly TKG Service) provisions Kubernetes clusters with the Cluster API. From vSphere 9 it ships only as part of VCF and vSphere Foundation.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

<!-- b1-tz -->
These pages are based on Broadcom's **vSphere Supervisor 8.0** documentation. Earlier versions of this section mixed
three different products (Supervisor, standalone TKG and Tanzu Application Platform), used the TanzuKubernetesCluster
v1alpha3 API that newer VKS versions no longer support, and had an invented release table; they've been rewritten.

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="architecture/"><strong>Architecture</strong><span>Supervisor, namespaces, networking and storage.</span></a>
<a class="kb-card" href="deploy/"><strong>Deploy</strong><span>Prerequisites and enabling a Supervisor.</span></a>
<a class="kb-card" href="operations/"><strong>Operations</strong><span>Clusters, updates, backups and kubectl.</span></a>
<a class="kb-card" href="security/"><strong>Security</strong><span>SSO, namespace roles and certificates.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Logs, support bundles and known issues.</span></a>
<a class="kb-card" href="learning-path/"><strong>Learning Path</strong><span>Reading order for these pages.</span></a>
</div>
