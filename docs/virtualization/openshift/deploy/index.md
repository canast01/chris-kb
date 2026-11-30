---
tags:
  - deployment
search:
  boost: 1.5
description: "How to plan, install and check an OpenShift cluster, while keeping its admin files private."
---
# OpenShift — Deploy

<div class="kb-summary">
How to plan, install and check an OpenShift cluster, while keeping its admin files private.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

choose_an_install_method: "Choose an install method" {shape: rectangle}
check_dns_ports_and_load_balancers: "Check DNS, ports and load balancers" {shape: rectangle}
create_the_install_files: "Create the install files" {shape: rectangle}
install_and_review_csrs: "Install and review CSRs" {shape: rectangle}
check_the_cluster: "Check the cluster" {shape: rectangle}

choose_an_install_method -> check_dns_ports_and_load_balancers
check_dns_ports_and_load_balancers -> create_the_install_files
create_the_install_files -> install_and_review_csrs
install_and_review_csrs -> check_the_cluster
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

## Choose an install method

| Method | Use it when |
|---|---|
| Installer-provisioned (IPI) | The installer can create the infrastructure on your platform |
| User-provisioned (UPI) | You set up the machines, DNS, load balancers and certificate approval |
| Assisted or Agent-based Installer | Your platform supports it, and its guide fits your environment |

Choose the guide for your exact **platform, version and network**. These pages don't
replace it.

## IPI Install Sequence

Check the platform, network and accounts. Then create the settings file, back it up, run
the installer and check the cluster.

## DNS Requirements

A user-provisioned cluster needs these records **before** you install it:

| Record | Who must be able to look it up |
|---|---|
| `api.<cluster_name>.<base_domain>` | Nodes and outside users |
| `api-int.<cluster_name>.<base_domain>` | Nodes |
| `*.apps.<cluster_name>.<base_domain>` | Nodes and outside users |
| The bootstrap machine and every node | Nodes |

You also need reverse (PTR) records for both API names, the bootstrap machine and every
node, but not for `*.apps`. **You don't need separate etcd records** on 4.4 or later. See
[DNS requirements](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_bare_metal/user-provisioned-infrastructure).

## Load balancers

| Port | Send traffic to | Access |
|---|---|---|
| TCP 6443 | Bootstrap and control plane, until the bootstrap finishes. Then control plane only | Nodes and outside users |
| TCP 22623 | Same as above | **Nodes only.** It provides machine settings |
| TCP 443 and 80 | Nodes running the ingress pods | Nodes and outside users |

Use layer 4 (TCP) load balancing. Use `/readyz` to check the API's health, and don't use
session persistence for the API.

## install-config.yaml (vSphere IPI)

This **isn't a complete file**. It shows the current vSphere field names. The old flat
fields, such as `apiVIP` and `vCenter`, are deprecated:

```yaml
platform:
  vsphere:
    apiVIPs:
    - <api-vip>
    ingressVIPs:
    - <ingress-vip>
    vcenters:
    - server: <vcenter-name>
      user: <install-account>
      datacenters:
      - <datacenter>
    failureDomains:
    - name: <name>
      server: <vcenter-name>
      region: <region>
      zone: <zone>
      topology:
        datacenter: <datacenter>
        computeCluster: /<datacenter>/host/<cluster>
        datastore: /<datacenter>/datastore/<datastore>
        networks:
        - <network>
```

The finished file also has a vCenter password, pull secret and SSH key. Get the passwords
from your vault, limit who can read the file, and **keep it out of Git and tickets**. Check
each field in [the vSphere settings](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_vmware_vsphere/installation-config-parameters-vsphere).

## IPI Installation Procedure

Use a **new** folder for each cluster. Back up `install-config.yaml` securely first,
because the installer **removes** it:

```bash
umask 077
mkdir <installation_directory>

# Save install-config.yaml in this folder, and back it up securely. Then run:
./openshift-install create cluster --dir <installation_directory> --log-level=info
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_vmware_vsphere/installer-provisioned-infrastructure
```

You can run `create cluster` only once for each installation. Keep the folder, because you
need it to manage or remove the cluster. If the installation fails, **save the logs and
find out why** before you delete anything or try again.

## UPI Bare-Metal Procedure

| Machine | CPU | Memory | Storage | IOPS |
|---|---|---|---|---|
| Bootstrap (temporary) | 4 | 16 GB | 100 GB | 300 |
| Control plane, 3 | 4 | 16 GB | 100 GB | 300 |
| Compute, at least 2 | 2 | 8 GB | 100 GB | 300 |

These are minimums, and your apps might need more. A three-node cluster with **no** compute
nodes is supported, but one compute node isn't. The 4.22 release notes say to use RHCOS on
**all** nodes. The bare-metal guide still lists RHEL compute nodes, so check with Red Hat
before you plan any.

### Create the Ignition files

```bash
# Create install-config.yaml in this private folder first, and back it up
./openshift-install create manifests --dir <installation_directory>

# Check manifests/cluster-scheduler-02-config.yml before you continue
./openshift-install create ignition-configs --dir <installation_directory>
sha512sum <installation_directory>/*.ign
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_bare_metal/user-provisioned-infrastructure
```

`mastersSchedulable` should be `false`, unless you're installing a three-node cluster. Use
the Ignition files **within 12 hours**, and never reuse this folder for another cluster.

!!! danger "Never run a web server in the installation folder"
    `auth/` holds the **admin kubeconfig and `kubeadmin` password**. Copy only these three
    files to a separate web server:

    - `bootstrap.ign`
    - `master.ign`
    - `worker.ign`

    Treat these as sensitive too. Let only the install network reach the server, use
    HTTPS if you can, and turn off folder listing. **Make sure nobody can open `auth/`.**
    Remove the files when you no longer need them. If you'll add nodes later, keep the
    ones you need somewhere secure.

If the installation folder was ever shared, stop the server and **treat both admin logins
as exposed**. Ask your security team to check the Ignition files too, and ask Red Hat how
to replace the kubeconfig's access. **Changing the `kubeadmin` password doesn't cancel the
kubeconfig.**

### Install the machines

Check the device name, because this **erases it**. Use the matching SHA-512 value for each
Ignition file. `--ignition-hash` is required when you use HTTP:

```bash
sudo coreos-installer install --ignition-url=https://<server>/<node-type>.ign <device> --ignition-hash=sha512-<digest>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_bare_metal/user-provisioned-infrastructure
```

If the HTTPS server uses your company's CA, add it to the live system first. Don't turn
off certificate checks.

### Finish the installation

```bash
./openshift-install --dir <installation_directory> wait-for bootstrap-complete --log-level=info
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_bare_metal/user-provisioned-infrastructure
```

When this succeeds, **remove the bootstrap machine from the load balancer**. Then check
each [certificate request](../operations/procedures/index.md#approve-certificate-requests).
Client requests come first, then serving requests. Plan how to safely approve **future**
serving requests as well.

```bash
export KUBECONFIG=<installation_directory>/auth/kubeconfig
oc whoami --show-server
oc get nodes
oc get clusteroperators

# When the operators are ready
./openshift-install --dir <installation_directory> wait-for install-complete
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_bare_metal/user-provisioned-infrastructure
```

Don't power the cluster off in the first 24 hours, before its certificates rotate.

## Agent-Based Install

Use the guide for your platform. Protect the ISO, because it may contain private settings.
For vSphere, start with
[the install options](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_vmware_vsphere/preparing-to-install-on-vsphere).

## Air-Gap Mirror Setup

Use oc-mirror **v2**. Keep TLS checks on, and add your registry's CA. Keep registry logins
in a protected file, not in commands.

```yaml
kind: ImageSetConfiguration
apiVersion: mirror.openshift.io/v2alpha1
mirror:
  platform:
    channels:
    - name: stable-4.22
      minVersion: 4.22.0
      maxVersion: 4.22.0
    graph: true
```

Replace the example versions with the exact release you need. If this computer can reach
**both** the internet and your mirror, run:

```bash
oc mirror -c imageset-config.yaml --workspace file://<full-path> docker://<registry> --v2
ls <full-path>/working-dir/cluster-resources
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/disconnected_environments/about-installing-oc-mirror-v2
```

If it can't, use Red Hat's mirror-to-disk and disk-to-mirror steps. To use this mirror for
a **new** installation, follow the settings in your install guide first. On an existing
cluster, look through the files before you apply them. Some changes
to image mirrors can **drain nodes**:

```bash
oc diff -f <full-path>/working-dir/cluster-resources
oc apply -f <full-path>/working-dir/cluster-resources

# Only if you mirrored OpenShift release images
oc apply -f <full-path>/working-dir/cluster-resources/signature-configmap.json

oc get imagedigestmirrorset
oc get imagetagmirrorset
oc get mcp
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/disconnected_environments/about-installing-oc-mirror-v2
```

`ImageContentSourcePolicy` (ICSP) is **deprecated, but still supported**. Don't delete
every ICSP, because some may not be from oc-mirror. Convert the ones you need with
`oc adm migrate icsp`. Remove an ICSP only **after** its replacement has rolled out. See
[converting ICSP](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/images/image-configuration-classic) and
[moving to oc-mirror v2](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/disconnected_environments/oc-mirror-migration-v1-to-v2).

## Post-Install Validation Checklist

- [ ] [openshift_health.py](../operations/scripts/index.md#openshift_healthpy) returns `0`
      with the right node count
- [ ] DNS, a test app and its route all work, with certificate checks on
- [ ] Persistent storage works, and the registry has suitable storage if you use it. On
      bare metal, the registry starts as `Removed`
- [ ] The installation folder is stored securely, and only the right people can read it
- [ ] Two named admins can sign in. Only then, consider
      [removing kubeadmin](../security/authentication/index.md#post-setup-remove-kubeadmin)
- [ ] Serving certificate requests have a safe approval method
- [ ] After the first certificate rotation, you have a checked
      [etcd backup](../operations/backup-restore/index.md#etcd-backup-procedure)

## Verify

```bash
oc whoami --show-server
oc get clusterversion
oc get nodes
oc get clusteroperators
oc get mcp
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/validation_and_troubleshooting/validating-an-installation
```

All of these must work and list everything you expect. An empty or failed result **isn't a
pass**.

---

## See also

- [OpenShift — How It Works](../architecture/how-it-works/)
- [OpenShift — Health Checks](../operations/health-checks/)
- [OpenShift — Common Issues](../troubleshooting/common-issues/)
