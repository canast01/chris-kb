---
tags:
  - openshift
  - kubernetes
  - networking
  - firewall
  - ports
  - containers
description: "The network ports OpenShift 4.22 needs between nodes, for load balancers and for users."
---
# OpenShift — Ports and Network Requirements

<div class="kb-summary">
The network ports OpenShift 4.22 needs between nodes, for load balancers and for users.

*Applies to: OpenShift Container Platform 4.22*
</div>
![OpenShift — Ports and Network Requirements](../../../assets/virtualization-openshift-architecture-ports.svg)

## Before you begin

- These are the ports for **bare-metal UPI** clusters in Red Hat's 4.22 guide. Check the
  guide for your platform too
- Clusters with internet access also need to reach Red Hat services. See
  [outgoing firewall rules](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installation_configuration/configuring-firewall)
- Only allow traffic between the systems that need it

---

## Between all cluster machines

| Port | Protocol | Purpose |
|---|---|---|
| — | ICMP | Network reachability tests |
| 1936 | TCP | Metrics |
| 9000–9999 | TCP and UDP | Services on each host, including node exporter on 9100–9101. Cluster Version Operator uses TCP 9099 |
| 10250–10259 | TCP | Kubernetes services, including kubelet |
| 22623 | TCP | Machine Config Server. Traffic goes to the control plane |
| 6081 | UDP | Geneve, for pod traffic between nodes |
| 500 and 4500 | UDP | IPsec |
| — | ESP | IPsec |
| 123 | UDP | NTP. If you use an external NTP server, allow access to it |
| 30000–32767 | TCP and UDP | Node ports |

Red Hat lists the IPsec ports even though you may not use it. If your firewall rules are
stricter than this table, check them against the guide for your setup.

## Control plane

| Port | Protocol | From | To | Purpose |
|---|---|---|---|---|
| 6443 | TCP | All cluster machines | Control plane | Kubernetes API |
| 2379–2380 | TCP | Control plane | Control plane | etcd |

**Don't let users or other networks reach etcd.**

## Load balancers

| Port | Protocol | Sends traffic to | Who needs access |
|---|---|---|---|
| 6443 | TCP | Bootstrap during install, and control plane | Nodes, admins and automation |
| 22623 | TCP | Bootstrap during install, and control plane | **Nodes only** |
| 443 and 80 | TCP | Nodes running the ingress pods | App users and nodes |

Remove the bootstrap machine when the bootstrap finishes. You don't need to open node
ports to users unless an app needs them.

## Verify

Keep certificate checks on. A working API doesn't prove that UDP or pod traffic works:

```bash
oc whoami --show-server
oc get nodes -o wide
oc get clusteroperators network ingress
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_bare_metal/user-provisioned-infrastructure
```

To test UDP 6081, test real pod traffic **between two nodes**. An `nc -u` command that
doesn't show an error isn't proof that UDP works. Sources:
[UPI network requirements](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_bare_metal/user-provisioned-infrastructure) and
[IPsec](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/network_security/configuring-ipsec-ovn).

---

## See also

- [OpenShift — Architecture](../how-it-works/)
- [OpenShift — Deploy](../../deploy/)
- [OpenShift — Operations](../../operations/)
- [Tanzu — Ports](../../vmware/products/tanzu/architecture/ports.md)
