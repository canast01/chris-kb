---
tags:
  - aws
  - troubleshooting
  - vmware
description: "Solve common Amazon EVS problems: failed creation, failed status checks, VMs that cannot be reached, host problems, full vSAN and HCX tunnels."
---
# Amazon EVS: Common Issues

<div class="kb-summary">
The problems that occur most often, with their usual cause. Most of them come from routes, DNS, network ACLs or a host that's newer than its cluster.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

s: "What do you see?"
a: "Creation fails"
b: "Status FAILED"
c: "VMs can't be reached"
d: "Host problem"
e: "vSAN is full"

s -> a: "DNS, routes, quota"
s -> b: "certificate, password"
s -> c: "route tables"
s -> d: "event, version"
s -> e: "space"
```

## Before you begin

- Write down the exact message and the time.
- Run the [daily routine](../operations/health-checks.md). It often shows the cause.
- **Don't stop, reboot or delete a host** to solve a problem.

## Creating the environment fails

```bash
aws evs get-environment --environment-id <env-id> --query 'environment.[environmentState,stateDetails]'
```

| Problem | Cause | Solution |
|---|---|---|
| `VcpuLimitExceeded` | EC2 quota counts vCPUs | 4 × i4i.metal need 512 |
| More hosts not possible | Quota for hosts, default 5 | Ask for more in Service Quotas |
| `InsufficientInstanceCapacity` | AWS has no free server in this zone | Capacity Reservation. The zone is fixed by your subnets |
| DNS error | Record missing, or no PTR record | Test both directions from the service access subnet |
| Route Server error | Endpoints in the wrong subnet, wrong ASN, address used twice, or a route table without a linked subnet | [Deploy, step 4](../deploy/index.md#4-route-server) |
| Licence error | Key already used, or too few cores | One key per environment. See [Licences](../architecture/design-standards.md#licences) |
| No access to images | "Allowed AMIs" is on in the account | Allow provider `amazon` and name `AmazonEVS-*` |

## An EVS status check failed

| Problem | Cause | Solution |
|---|---|---|
| `REACHABILITY` | EVS doesn't reach SDDC Manager: DNS, network ACL, expired certificate, or it's off | Check in this order. While it fails, you **can't add hosts** |
| `HOST_COUNT` | Too few hosts | Add one |
| `KEY_REUSE` | The key is used in another environment | Use another key in SDDC Manager |
| `KEY_COVERAGE` | Too few cores or too little vSAN in the licence, or no key assigned to vCenter | Add keys in SDDC Manager and assign them |
| `…_REACHABILITY` of a connector | Password changed, secret without the tag, or a name that can't be found | Update the secret. It needs the tag `EvsAccess` = `true` |
| `UNKNOWN` with VCF 9.x | No connector | [Create one](../operations/procedures.md#create-a-connector) |

If `REACHABILITY` fails, the licence checks fail too. Solve `REACHABILITY` first.

## VMs can't be reached from outside

Go from the inside to the outside, and stop at the first point that's wrong:

1. **In NSX:** can the VM ping its gateway? If not, look at the segment and the NSX firewall.
2. **BGP:** are the Route Server peers `up`? If not, compare the ASN on both sides and port 179.
3. **VPC route table:** is the VM network there, with the origin `Advertisement`? If not, look at route advertisement on Tier-1 and Tier-0, and at the propagation.
4. **VLAN subnets:** is each one **linked** to a route table? The main table alone isn't enough.
5. **Transit gateway:** is there a static route for the VM network?
6. **Direct Connect:** is the network in the allowed prefixes?
7. **Network ACL:** are both directions open?

```bash
aws ec2 describe-route-server-peers --query 'RouteServerPeers[].[PeerAddress,BgpOptions.PeerAsn,State,BgpStatus.Status]' --output table
aws ec2 describe-route-tables --filters Name=vpc-id,Values=<vpc-id> \
  --query 'RouteTables[].[RouteTableId,Associations[].SubnetId,Routes[?Origin==`Advertisement`].DestinationCidrBlock]'
```

If only the **data center** can't reach the VMs, begin with point 5. If a **new** network doesn't work but the old ones do, it's nearly always point 5 or 6.

## Large transfers hang

Ping works, but copying files stops. The packets are too large somewhere on the way.

- NSX uplink: MTU 1500. NSX tunnels: 8500. Transit gateway: at most 8500. VPN: about 1400.
- Test with `ping -M do -s 1472 <address>` on Linux, or `ping -f -l 1472 <address>` on Windows. Make the number smaller until it works. Add 28, and you have the MTU of the path.
- Set the MTU of the VMs to 1500, unless you've tested the whole path.

## A host is not responding

1. Look at the server and at planned events:

    ```bash
    aws ec2 describe-instance-status --include-all-instances --instance-ids <instance-id> \
      --query 'InstanceStatuses[].[SystemStatus.Status,InstanceStatus.Status,Events]'
    ```

2. **`SystemStatus` is `impaired`:** the hardware has a problem. [Replace the host](../operations/procedures.md#replace-a-host) and open a case with AWS.
3. **Both are `ok`:** look at DNS, the network ACL and the certificate. Then use the [serial console](diagnostics.md#a-host-without-a-network).
4. vSphere HA has started the VMs on other hosts. Check that all of them run.

Is only the display in vCenter wrong, and the VMs still run? Right-click the host → Connection → Connect.

## A new host can't join the cluster

| Problem | Cause | Solution |
|---|---|---|
| "Not compatible with the cluster image" | The new host has a newer EVS add-on | Update the cluster image first, see below |
| SDDC Manager: host validation fails | The cluster has a newer ESX than the new host | Bring the new host to the version of the cluster with vLCM, then commission it. [Steps from AWS](https://docs.aws.amazon.com/evs/latest/userguide/troubleshoot-hosts.html) |
| Host can't be found | DNS record missing | Both directions |

**Update the cluster image:**

1. In the vSphere Client, create an empty temporary cluster. Choose "Import image from an existing host" and select the new host.
2. Delete the temporary cluster. The add-on stays in Lifecycle Manager.
3. Your cluster → Updates → Image → Edit. Choose the new version of the add-on and save.
4. In SDDC Manager, start the failed task again.

This **restarts all hosts**, one after the other. Plan a time for it.

## vSAN is getting full

AWS Health reports `AWS_EVS_VSAN_CAPACITY_WARNING` at 70%. At this point, vSAN may not have enough space to rebuild data after a failure.

1. Cluster → Monitor → vSAN → Capacity: what uses the space?
2. Delete old snapshots. Often that's enough:

    ```powershell
    Get-VM | Get-Snapshot | Sort-Object SizeGB -Descending | Select-Object -First 20 VM, Name, Created, SizeGB
    ```

3. Look for VMs that nobody needs. Ask the owners before you delete them.
4. Is RAID-1 used where RAID-5 or RAID-6 would be enough? The change needs **extra** space while it runs, so do it one VM at a time.
5. Add a host, or move VMs to external storage.

Does the warning say that the space can't be read? Then the account of the connector has too few rights.

## HCX tunnel is down

1. HCX → Interconnect → Service Mesh → Run Diagnostics. It names the blocked port.
2. Private way: are route and network ACL open for the `hcx` subnet, UDP 4500 and TCP 443?
3. Internet: does every HCX appliance have its Elastic IP address, and does the `hcx` subnet use a **public** route table?
4. Did somebody change the firewall in the data center?

VMs on a stretched network lose the connection to the other side while the tunnel is down.

## Everything stopped after a new firewall rule

A distributed firewall rule can also block vCenter.

1. If NSX Manager still opens: Security → Distributed Firewall. Turn off the new rule and publish.
2. If it doesn't open, try from a server **inside** the VPC.
3. If that fails as well, open an urgent case. Don't restart appliances.
4. Afterwards, put vCenter on the [exclusion list](../security/hardening.md#2-nsx-firewall).

## Verify resolution

- `environmentStatus` is `PASSED`.
- vSAN is green, and nothing is resyncing.
- The VM can be reached from the place where the problem was reported. Ask the person.
- The cause is in the ticket, and there's an alert for the next time.

## Sources

- [Troubleshoot networking](https://docs.aws.amazon.com/evs/latest/userguide/troubleshoot-networking.html)
- [Troubleshoot hosts](https://docs.aws.amazon.com/evs/latest/userguide/troubleshoot-hosts.html)
- [Troubleshoot environment status checks](https://docs.aws.amazon.com/evs/latest/userguide/troubleshoot-status-checks.html)

## See also

- [Diagnostics](diagnostics.md)
- [Escalation](escalation.md)
