---
description: "vSphere Supervisor procedures: create namespaces, set permissions, storage and VM classes, and provision a v1beta1 cluster with kubectl, from Broadcom's documentation."
tags:
  - operations
  - tanzu
  - vmware

---
# Tanzu — Procedures

<div class="kb-summary">
Procedures for vSphere Supervisor from Broadcom's guide: create a vSphere Namespace in the vSphere Client, give users Can view, Can edit or Owner, add storage policies and VM classes, and create a VKS cluster with a v1beta1 Cluster object.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system. Earlier versions of this page used the v1alpha3 TanzuKubernetesCluster API and an invalid version
field; they've been replaced with Broadcom's v1beta1 workflow. Namespace Owners can also
create namespaces with kubectl.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "New Namespace\n(vSphere Client)"
n_b: "Permissions,\nstorage, VM classes"
n_c: "kubectl apply\nCluster v1beta1"
n_d: "kubectl get cluster"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

**Create a vSphere Namespace**

In the vSphere Client, **Workload Management > Namespaces > New Namespace**: pick the Supervisor and a name. Then on
the namespace, add permissions (Can view, Can edit or Owner), storage policies, VM classes and, if needed, CPU,
memory and storage limits.

**Create a VKS cluster**

Sign in to the Supervisor, switch to the namespace context, list releases and VM classes with `kubectl get tkr` and
`kubectl get virtualmachineclass`, then apply a Cluster like this (based on Broadcom's example; fill in your values):

```yaml
apiVersion: cluster.x-k8s.io/v1beta1
kind: Cluster
metadata:
  name: cluster-1
  namespace: <vsphere-namespace>
spec:
  clusterNetwork:
    services:
      cidrBlocks: ["10.96.0.0/12"]     # must not overlap Supervisor networks
    pods:
      cidrBlocks: ["192.168.0.0/16"]
    serviceDomain: "cluster.local"
  topology:
    class: tanzukubernetescluster
    version: <release name from kubectl get tkr>
    controlPlane:
      replicas: 3                     # production needs 3
    workers:
      machineDeployments:
        - class: node-pool
          name: node-pool-1
          replicas: 3
    variables:
      - name: vmClass
        value: <vm class>
      - name: storageClass
        value: <storage policy>
```

Run `kubectl apply -f cluster-1.yaml`, then `kubectl get cluster` until READY is True.

## Verify

- The namespace shows the right permissions and the cluster is READY

---

## See also

- [Tanzu — Health Checks](../health-checks/)
- [Virtualization Vmware Tanzu — Common Issues](../../troubleshooting/common-issues/)
- [Tanzu — CLI Reference](../cli-reference/)
