---
tags:
  - nsx
  - nsx-4
  - operations
  - vmware
description: "Everyday NSX tasks step by step: networks, gateways, BGP, firewall rules, tags, NAT, VPN, certificates, Edge maintenance and new hosts."
---
# NSX — Standard Procedures

<div class="kb-summary">
Everyday NSX tasks, step by step, in NSX Manager. Each one says what can go wrong.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

## Before you begin

- **Access:** the *Auditor* role is enough to look. Changes need *Enterprise Admin*, or a smaller role that fits
- **Backup:** a good backup from today, and you have its passphrase
- **Time:** an approved window for everything that can interrupt traffic
- **Notes:** save how it looks before and after
- **VCF:** if VCF manages your NSX, use the VCF tools for upgrades, hosts and passwords

!!! warning "Changes work at once"
    Firewall rules wait for **Publish**. Almost everything else is active when you click **Save**. The **API has no Publish step**: a change is live as soon as it's accepted.

| I want to | Go to |
|---|---|
| Add a network for VMs | [Create a segment](#create-a-segment) |
| Connect networks | [Tier-1 gateway](#add-a-tier-1-gateway), [BGP](#connect-to-the-physical-network-with-bgp) |
| Allow or block traffic | [Tag and group](#tag-vms-and-make-a-group), [firewall rule](#add-a-firewall-rule), [undo](#undo-a-firewall-change) |
| Find out why it's blocked | [Traceflow](#test-with-traceflow) |
| Hide or publish addresses | [NAT](#add-a-nat-rule) |
| Connect another site | [VPN](#add-an-ipsec-vpn) |
| Work on an Edge node | [Maintenance mode](#put-an-edge-node-into-maintenance-mode) |
| Back up, restore or upgrade | [Backup and restore](backup-restore.md), [upgrade](install-upgrade.md) |

## Create a Segment

A segment is a network for VMs.

1. **Networking → Segments → Add Segment.** Enter a name.
2. **Connected Gateway:** choose the Tier-1 gateway. *None* makes a network with no way out.
3. **Transport Zone:** an overlay zone for VM networks, a VLAN zone for a VLAN that already exists outside.
4. **Subnets:** enter the **gateway address** with its mask, for example `10.20.30.1/24`. That's the address the VMs use as their gateway.
5. **VLAN:** only for a segment in a VLAN zone.
6. **Save.** Say *No* to the question about continuing, unless you need special ports.
7. In vCenter, connect the VMs to the new network. It has the same name.

**Check:** the status is *Success*, and a VM reaches its gateway with `ping`.

**Delete a segment** only when no VM uses it any more. Look under *Ports / Interfaces* first.

Source: [Create a segment](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/segments/add-an-nsx-segment.html).

## Add a Tier-1 Gateway

1. **Networking → Tier-1 Gateways → Add Tier-1 Gateway.** Enter a name.
2. Choose the **Tier-0 gateway** it connects to.
3. Choose an **Edge cluster only if you need NAT, VPN, a load balancer or a gateway firewall** here. With one, all traffic to the outside goes through an Edge node of that cluster.
4. **Route Advertisement:** turn on *All Connected Segments & Service Ports*. Turn on the NAT and VPN types too if you use them. **Without this, the outside can't find your networks.**
5. **Save.**

**Failover:** *Non-preemptive* is the default. After a repair, the gateway stays where it is, so there's no second interruption.

Source: [Tier-1 gateways](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/tier-1-gateways.html).

## Connect to the Physical Network with BGP

Agree with the network team first: both AS numbers, both addresses, the password, and which routes each side sends.

1. **Networking → Tier-0 Gateways.** Use the three dots, then **Edit**.
2. Open **BGP**. Enter your own AS number, turn BGP on, and **Apply**. You need this before you can add a neighbor.
3. **BGP Neighbors → Set → Add BGP Neighbor.** Enter the address and AS number of the physical router.
4. Use BFD only if the other side has it too. It notices a dead link faster.
5. Set filters for what comes in and goes out.
6. **Save**, and do the same for the second router.

**Check** on each Edge node. First find the number (VRF) of the Tier-0 service router:

```text
get logical-routers
vrf <number>
get bgp neighbor summary
```

The state must be `Established` for every neighbor.

!!! warning "If all neighbors are down, the gateway goes down"
    With BGP and no working neighbor, the gateway on that Edge node stops. Also, if the gateway firewall blocks everything by default, **add a rule that allows BGP**, and BFD if you use it.

Source: [NSX 4.2 guide, Configure BGP](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/nsx/nsx/vmware-nsx-4-2.pdf).

## Tag VMs and Make a Group

Rules with groups are easier to keep right than rules with addresses.

!!! danger "NSX tags are not vCenter tags"
    PowerCLI's `New-TagAssignment` sets a **vCenter** tag. NSX groups don't see it, so the group stays empty and **the rule protects nothing**. Older versions of this page got this wrong. Look at the members of your groups if you used it.

**Tag a VM:**

1. **Inventory → Virtual Machines.** Use the three dots next to the VM, then **Edit**.
2. Enter the tag, for example `web`, and a scope, for example `app`. Click **Add Item(s)**, then **Save**.

**Make the group:**

1. **Inventory → Groups → Add Group.** Enter a name, then click **Set**.
2. **Add Criterion:** *Virtual Machine*, *Tag*, *Equals*, and then tag and scope.
3. **Apply**, then **Save**.
4. Click **View Members**. **Every VM you expect must be in the list, and no other.**

Never give a VM the tag `Edge_NSGroup`. NSX uses it for Edge VMs, and they're left out of the firewall.

Sources: [Groups](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/inventory/add-a-group.html), [vDefend Firewall 4.2 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/security-and-load-balancing/vdefend/vdefend-firewall/vmware-vdefend-firewall-4-2.pdf).

## Add a Firewall Rule

Rules are read from top to bottom, and the categories from left to right. The first rule that fits decides.

1. **Security → Distributed Firewall.** Choose the category. Normal app rules belong in **Application**.
2. **Add Policy**, and enter a name. A policy is a folder for rules.
3. Select the policy, **Add Rule**, and enter a name.
4. Set **Sources**, **Destinations** and **Services**. *Any* in all three means all traffic.
5. **Applied To:** choose the groups the rule is for. The default is every VM. A group with only IP addresses **doesn't work** here. What you set on the policy wins over the rule.
6. **Action:** *Allow*, *Drop* (silent) or *Reject* (the sender gets an answer).
7. Use the gear icon to turn on **Logging** for the first days. It's off by default.
8. **Publish.**

!!! tip "Before you block"
    Put the allow rules in first, with logging. Look at the log for some days. Only then change the last rule to *Drop*. Make sure that vCenter, DNS and your backup still get through.

The log is on the ESX host, in `/var/log/dfwpktlogs.log`.

Source: [vDefend Firewall 4.2 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/security-and-load-balancing/vdefend/vdefend-firewall/vmware-vdefend-firewall-4-2.pdf).

## Undo a Firewall Change

NSX saves the whole rule set **every time you publish**. It keeps the last 100.

1. **Security → Distributed Firewall → Saved Drafts.** Remove all filters, and any changes you haven't published.
2. Choose the draft from before the change, then **View Details**. **Read what will change.** Rules that others made later are undone too.
3. **Load**, then **Publish**.

For one rule only, **disable** it with its switch and publish. That's safer than deleting it. Delete it some days later.

Source: [vDefend Firewall 4.2 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/security-and-load-balancing/vdefend/vdefend-firewall/vmware-vdefend-firewall-4-2.pdf).

## Test with Traceflow

Traceflow sends a test packet and shows where it stops.

1. **Plan & Troubleshoot → Traffic Analysis → Traceflow → Get Started.**
2. Choose the protocol. Use **TCP and the real port**, not only ping. A firewall can allow one and block the other.
3. Choose the source and destination VMs, and start.
4. *Delivered* is good. *Dropped* shows where, and for the firewall also **the number of the rule**.

The VM itself never gets the packet. So *Delivered* doesn't prove that the app answers. It doesn't work for networks that HCX has extended.

Source: [NSX 4.2 guide, Perform a Traceflow](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/nsx/nsx/vmware-nsx-4-2.pdf).

## Add a NAT Rule

| Type | Use |
|---|---|
| SNAT | VMs go out with another address |
| DNAT | The outside reaches a VM through another address |
| No SNAT, No DNAT | Exceptions |

On a Tier-0 in active-active mode, only *Reflexive* is possible.

1. **Networking → NAT.** Choose the gateway, then **Add NAT Rule**.
2. **SNAT:** *Source* is the inside network, *Translated IP* the outside address.
3. **DNAT:** *Destination* is the outside address, *Translated IP* the VM.
4. **Priority:** the **lower** number wins. Give exceptions a lower number than the other rules.
5. **Firewall:** choose which address the gateway firewall looks at. *Bypass* skips the firewall.
6. **Save**, and test from outside.

The Tier-1 must advertise its NAT addresses. See [Tier-1 gateway](#add-a-tier-1-gateway).

Source: [NAT](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/network-address-translation.html).

## Add an IPsec VPN

Both sides must have **exactly the same** settings: IKE version, encryption, key, and the networks.

1. **NAT first.** If you add a NAT rule after the VPN, the tunnel stays down until you restart the VPN.
2. **Networking → VPN → VPN Services → Add Service → IPSec.** Choose the gateway.
3. **Local Endpoints:** add the address that the other side connects to.
4. **IPSec Sessions → Add IPSec Session.** *Policy Based* for fixed networks. *Route Based* if you want to use BGP over the tunnel.
5. Enter the address and ID of the other side, the networks, and the key. Keep the key out of tickets and chats.
6. **Save**, and check that the status is *Up*. Then test with a real VM, in both directions.

Source: [NSX 4.2 guide, IPSec VPN](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/nsx/nsx/vmware-nsx-4-2.pdf).

## Load Balancer

**Don't build new things on the built-in NSX load balancer.** Broadcom says that general load balancing is no longer part of VCF, and points to **Avi Load Balancer**. For one you already have, look under **Networking → Load Balancing**. Check your license and plan the move.

Source: [NSX 4.2 release notes and guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/nsx/nsx/vmware-nsx-4-2.pdf).

## Replace a Certificate

1. **System → Certificates.** Look at the dates and at *Where Used*.
2. Select the certificate, then **Actions → Replace Certificates**. From 4.2.4, **Replace Expiring** selects the ones with less than 30 days left.
3. Choose where the new one comes from, for example your own CA with a request (CSR) made in NSX.
4. Check the names in it: **every manager and the virtual IP**, or a wildcard. From 4.2, one certificate can serve them all.
5. Open NSX Manager again in a new window, and look at the certificate.
6. Check other systems that saved the old one, for example vCenter, VCF and backup or monitoring tools.

Source: [Certificates](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/certificates.html).

??? note "With the API"

    ```bash
    CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
    # curl asks for the password (-u with a user name only), so it stays out of the command and history
    # Step 1: make the request (CSR) on NSX. The private key stays inside NSX
    curl -sS --fail --cacert "$CA" -u admin -H "Content-Type: application/json" -d '{
        "display_name": "nsx-api-cert",
        "subject": {"attributes": [
          {"key": "CN", "value": "nsx-manager.example.com"},
          {"key": "O",  "value": "Example Corp"},
          {"key": "OU", "value": "Infrastructure"},
          {"key": "C",  "value": "US"},
          {"key": "ST", "value": "CA"},
          {"key": "L",  "value": "Palo Alto"}
        ]},
        "key_size": "4096",
        "algorithm": "RSA",
        "is_ca": false,
        "extensions": {"subject_alt_names": {"dns_names": ["nsx-manager.example.com"]}}
      }' "https://<nsx-manager>/api/v1/trust-management/csrs" > csr.json

    jq -r .id csr.json                       # the CSR ID, needed in step 3
    jq -r .pem_encoded csr.json > nsx.csr    # send this file to your CA
    ```

    **Step 2:** your CA signs `nsx.csr`. Ask for the full chain in PEM format, with the server certificate first.

    ```bash
    CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
    # Step 3: import the signed chain for that CSR. You need no private key here
    jq -n --rawfile pem signed-chain.pem '{pem_encoded: $pem}' |
      curl -sS --fail --cacert "$CA" -u admin -H "Content-Type: application/json" -d @- \
      "https://<nsx-manager>/api/v1/trust-management/csrs/<csr-id>?action=import" |
      jq -r '.results[] | "\(.id)  \(.display_name)"'    # the certificate ID, needed in step 4

    # Step 4: check the certificate first
    curl -sS --fail --cacert "$CA" -u admin \
      "https://<nsx-manager>/api/v1/trust-management/certificates/<cert-id>?action=validate"

    # Step 5: use it for the API and web page of ONE manager node. Repeat for each node
    curl -sS --fail --cacert "$CA" -u admin -X POST \
      "https://<nsx-manager>/api/v1/trust-management/certificates/<cert-id>?action=apply_certificate&service_type=API&node_id=<node-id>"
    ```

    - **Names:** the certificate must contain the name or address of the node. A certificate for one node doesn't fit another one.
    - **Virtual IP:** its certificate has `service_type=MGMT_CLUSTER` and no `node_id`. Set the virtual IP first.
    - **Afterwards:** other systems that saved the old certificate, such as vCenter plug-ins and backup tools, can need the new one.

    ```bash
    # Step 6: check that the new certificate is used
    echo | openssl s_client -connect <nsx-manager>:443 2>/dev/null | openssl x509 -noout -dates -subject
    ```

## Put an Edge Node into Maintenance Mode

Maintenance mode **moves all gateways away from this node**. Services that keep connections, such as NAT and VPN, can be interrupted for a moment.

1. Choose the node with the **standby** gateways if you can. Then less moves. Check on the node:

    ```text
    get edge-cluster status
    get logical-routers
    vrf <number>
    get high-availability status
    ```

2. **Every other node in the cluster must be up**, with working BGP. If not, stop here.
3. **System → Fabric → Nodes → Edge Transport Nodes.** Select the node, then **Actions → NSX Maintenance Mode**.
4. Check that the gateways are active on another node, and that an app still works. Then do your work.
5. Take the node out of maintenance mode the same way.
6. Wait until `get bgp neighbor summary` shows `Established` again. **Only then do the next node.**

`get maintenance-mode` on the node shows the current state.

!!! warning "A node went into maintenance mode by itself"
    That can happen when the node has a problem, or when an upgrade on it failed. **Find the reason before you take it out.** Start with the alarms and `get edge-cluster history state`.

Source: [NSX 4.2 guide, NSX Maintenance Mode](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/nsx/nsx/vmware-nsx-4-2.pdf).

## Add a Host to NSX

If the cluster has a **transport node profile**, a new host in it gets NSX by itself. Just watch it. With VCF, add the host with VCF.

1. Before: the host is in the right vCenter cluster and on its distributed switch (VDS). The MTU is at least **1,700** on the VDS and on the physical switches.
2. Put the host in the cluster, and leave it in maintenance mode.
3. **System → Fabric → Hosts.** Wait until it shows *Success*.
4. No profile? Use **System → Quick Start → Prepare Clusters for Networking and Security**. It prepares the **whole cluster**.
5. Test the tunnel network from the host. The `-d` and the size check the MTU too:

    ```bash
    vmkping -I vmk10 -S vxlan -d -s 1572 <tunnel address of another host>
    ```

6. Move **one** test VM there. Check its network and a firewall rule, then end maintenance mode for the rest.

`vmk10` is the usual first tunnel adapter. `esxcli network ip interface list` shows yours.

Source: [NSX 4.2 guide, Prepare ESXi cluster hosts](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/nsx/nsx/vmware-nsx-4-2.pdf).

## Collect Logs for Support

1. Sign in with the **local** `admin` account: `https://<manager>/login.jsp?local=true`.
2. **System → Support Bundle.** Choose all managers, and the Edge nodes and hosts with the problem.
3. Limit the days, so that it gets smaller. Start, wait, and **Download**.

Core files and audit logs **can contain passwords or keys**. Leave them out unless support asks for them.

Source: [Collect support bundles](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/operations-and-management/collect-support-bundles.html).

## Verify

After every change:

- [ ] No new alarms in NSX Manager
- [ ] All managers, Edge nodes and hosts are up
- [ ] BGP is `Established` as before
- [ ] Traceflow gives the result you expect
- [ ] The app works, tested by someone who uses it
- [ ] What should be blocked **is** blocked

Nothing here was run on a production system.

## See also

- [NSX — Backup and Restore](backup-restore.md)
- [NSX — Install and Upgrade](install-upgrade.md)
- [NSX — Health Checks](health-checks.md)
- [NSX — Common Issues](../troubleshooting/common-issues.md)
