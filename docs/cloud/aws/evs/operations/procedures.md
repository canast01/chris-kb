---
tags:
  - aws
  - operations
  - procedures
  - vmware
description: "How to add, replace and remove Amazon EVS hosts, change passwords, create connectors, add NSX networks, and delete an environment."
---
# Amazon EVS: Procedures

<div class="kb-summary">
Step-by-step tasks for hosts, passwords, connectors and networks. The order matters: with hosts, a wrong order can cost you data.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: down

n: "Create the new host in EVS"
c: "Commission it and\nadd it to the cluster"
q: "vSAN healthy,\nnothing resyncing?" {shape: diamond}
r: "Remove the old host from\nthe cluster (move all data)"
d: "Decommission it\nin VCF"
x: "Delete it in EVS"
s: "Stop and get help"

n -> c -> q
q -> r: "yes"
q -> s: "no"
r -> d -> x
```

## Before you begin

- **Never** use the EC2 console to stop, start or terminate a host.
- Check that vSAN is green and nothing is resyncing.
- Check that last night's backups are good.
- Change one host at a time.

## Add a host

1. Check the quotas for hosts and vCPUs, and that your licence covers the new cores.
2. Create the A and PTR records.
3. Find the ESX versions that you can choose. Take the version of your cluster:

    ```bash
    aws evs get-versions
    ```

4. Create the host. Use the same server type as in the cluster:

    ```bash
    aws evs create-environment-host --environment-id <env-id> \
      --host hostName=esx05,keyName=<key-pair>,instanceType=i4i.metal \
      --esx-version <version>
    aws evs list-environment-hosts --environment-id <env-id> \
      --query 'environmentHosts[?hostName==`esx05`].[hostState,stateDetails]'
    ```

5. Wait for `CREATED`. Billing starts now.
6. Get the root password. EVS puts it into Secrets Manager. Open it in the console.
7. Add the host to VCF:
    - **VCF 5.2.x:** in SDDC Manager, commission the host, then add it to the cluster.
    - **VCF 9.x:** do the same in VCF Operations.
8. Check vSAN health, NSX status and the alarms of the new host.
9. Create the [CloudWatch alarm](health-checks.md#alert-a-server-fails) for it.

If you use placement groups, add `placementGroupId` to `--host`. You can't change that later.

If step 7 fails, see [A new host can't join](../troubleshooting/common-issues.md#a-new-host-cant-join-the-cluster).

## Replace a host

Do this when a host fails, or **before** the date of a `system-maintenance` or `instance-retirement` event. AWS doesn't do it for you.

1. Find out which host it is:

    ```bash
    aws evs list-environment-hosts --environment-id <env-id> \
      --query 'environmentHosts[?ec2InstanceId==`<instance-id>`].hostName' --output text
    ```

2. [Add a new host](#add-a-host) to the same cluster.
3. Wait until vSAN is healthy and nothing is resyncing.
4. [Remove the old host](#remove-a-host).

Is there no time before the event? You can move the date in the EC2 console under **Events**, up to a deadline. Moving the event is safe. Rebooting the host yourself isn't.

If the host is already dead, do step 2 first anyway. vSAN then has space to rebuild the missing copies.

Hosts without local disks (r7i) don't lose VM data in a reboot. For them, maintenance mode before a planned reboot is enough.

## Remove a host

!!! danger "This order protects your data"
    First out of the cluster, then decommission, and **only then** delete. If you delete first, vSAN loses a copy of the data, and vCenter and SDDC Manager keep a host that doesn't exist.

1. Count: are enough hosts left for your [vSAN policy](../architecture/design-standards.md#vsan-policies), and enough free space?
2. In the vSphere Client, put the host into maintenance mode with **Full data migration**. This can take hours.
3. Check that vSAN is healthy, nothing is resyncing, and no VM is on the host.
4. Remove the host from the cluster, then decommission it. For 5.2.x in SDDC Manager, for 9.x in VCF Operations.
5. Compare the host name with a second person. Then:

    ```bash
    aws evs delete-environment-host --environment-id <env-id> --host-name esx02
    ```

6. Check that the host is gone from EVS, vCenter and VCF.
7. Delete its CloudWatch alarm and DNS records.

## Change a password

EVS doesn't change passwords by itself. The copy in Secrets Manager is only a copy. **You** keep it up to date.

1. Check that a second administrator can sign in with another account.
2. Check that no upgrade or other task is running, and that SDDC Manager has a good backup.
3. List what uses the account: backup, monitoring, connectors, scripts.
4. Change the password:
    - **VCF 5.2.x:** SDDC Manager → Security → Password Management. Choose **one** account and rotate it.
    - **VCF 9.x:** in VCF Operations, in the password management of the fleet.
5. Test the sign-in.
6. Update the secret in the Secrets Manager console.
7. Update everything from step 3, then change the next account.

If a password has leaked, don't wait. Call the security team first.

## Create a connector

The connector lets EVS check your environment. VCF 5.2.x has one for SDDC Manager from the start. For VCF 9.x, you create it for VCF Operations.

1. Create an account with **read-only** rights in the appliance. Not an administrator.
2. Save it as a secret. For VCF Operations and vCenter, the fields are `username` and `password`. For SDDC Manager, it's `apiKey`.
3. Give the secret the tag `EvsAccess` = `true`. If you use your own KMS key, the key needs the same tag.
4. Create the connector:

    ```bash
    aws evs create-environment-connector --environment-id <env-id> \
      --type OPERATIONS_MANAGER --appliance-fqdn ops.evs.example.com \
      --secret-identifier <secret-arn>
    aws evs list-environment-connectors --environment-id <env-id>
    ```

5. Within 10 minutes, the check should show `PASSED`.

Types: `OPERATIONS_MANAGER` (VCF 9.x), `SDDC_MANAGER` (5.2.x), and `VCENTER` (for Windows Server licences). One of each type per environment.

## Add a network for VMs

1. Choose a range that's free everywhere. Best is a part of the large range that already has a route.
2. In NSX Manager: Networking → Segments → Add Segment. Connect it to a Tier-1 gateway and enter the gateway address.
3. On the Tier-1 gateway, route advertisement for connected segments has to be on.
4. Check that the VPC route table shows the range with the origin `Advertisement`:

    ```bash
    aws ec2 describe-route-tables --route-table-ids <rtb-id> \
      --query 'RouteTables[].Routes[?Origin==`Advertisement`].DestinationCidrBlock'
    ```

5. Is the range new for your data center? Add the static route in the transit gateway and the prefix in Direct Connect. See [Integrations](../architecture/integrations.md#connect-the-data-center).
6. Add the firewall rules in NSX.
7. Test with one VM, from inside and outside.

## Move VMs with HCX

1. Check in HCX that all tunnels are up, and that vSAN has space for the VMs plus 30%.
2. Move one test VM first. Test the application with its owner.
3. Move the others in small groups. Keep VMs that work together in one group.
4. After each group, check the backup and the vSAN policy of the VMs.
5. When the last VM of a network has moved, change the gateway to EVS and remove the network extension.

## Delete an environment

This deletes everything, including the VMs. There's no way back.

1. Get written approval from every owner. Compare the environment ID with a second person.
2. Restore one VM elsewhere, to prove that the backups work without EVS.
3. Save the passwords that you still need. **EVS deletes its own secrets too.**
4. Delete the connectors, then the hosts one by one, then the environment. AWS's steps: [VCF 5.2.x](https://docs.aws.amazon.com/evs/latest/userguide/getting-started-cleanup-env-hosts.html), [VCF 9.x](https://docs.aws.amazon.com/evs/latest/userguide/self-deployed-cleanup.html).
5. Cancel the Capacity Reservations. You pay for them until you do.
6. Remove Route Server, NAT gateway, transit gateway attachment, external storage and DNS records, if nothing else uses them.

## Verify

After every task:

- `environmentStatus` is `PASSED`.
- vSAN is green, and nothing is resyncing.
- All hosts are `Success` in NSX.
- No new alarms in vCenter.

## Sources

- [Replace a host (EVS-deployed)](https://docs.aws.amazon.com/evs/latest/userguide/host-replace-evs-deployed.html)
- [Replace a failed host (Self-deployed)](https://docs.aws.amazon.com/evs/latest/userguide/host-replace.html)
- [Manage secrets](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-secret-rotation.html)
- [Host maintenance and retirement events](https://docs.aws.amazon.com/evs/latest/userguide/evs-host-maintenance.html)
- [create-environment-host](https://docs.aws.amazon.com/cli/latest/reference/evs/create-environment-host.html)

## See also

- [Health checks](health-checks.md)
- [Common issues](../troubleshooting/common-issues.md)
