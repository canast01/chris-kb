---
tags:
  - aws
  - operations
description: "Upgrade AWS services safely: EKS clusters, Lambda runtimes, RDS databases with blue/green, operating systems, and find versions that end soon."
---
# AWS: Upgrades

<div class="kb-summary">
AWS updates its own platform, but you have to upgrade the versions of Kubernetes, databases and runtimes. If you wait too long, AWS charges extra or does the upgrade at a time you didn't choose.

*Applies to: Amazon EKS · AWS Lambda · Amazon RDS · AWS CLI v2*
</div>

```d2
direction: right

l: "List of versions\nwith their end"
t: "Test environment"
b: "Backup"
u: "Upgrade"
c: "Check"

l -> t -> b -> u -> c
```

## Before you begin

- The same upgrade was done in a test environment.
- A snapshot exists. A database **can't go back** to an older major version. An EKS cluster can, but only for 7 days.
- The add-ons and drivers support the new version.

## What ends soon?

```bash
aws eks list-clusters --query clusters --output text | tr '\t' '\n' | while read C; do
  aws eks describe-cluster --name "$C" --query 'cluster.[name,version,upgradePolicy.supportType]' --output text; done
aws lambda list-functions --query 'Functions[].[Runtime,FunctionName]' --output text | sort
aws rds describe-db-instances --query 'DBInstances[].[Engine,EngineVersion,DBInstanceIdentifier,AutoMinorVersionUpgrade]' --output text | sort
aws ssm describe-instance-information --query 'InstanceInformationList[].[PlatformName,PlatformVersion,InstanceId]' --output text | sort
```

Compare the lists with [EKS versions](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html), [Lambda runtimes](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html) and the RDS calendars. AWS also reports many ends in [AWS Health](../../monitoring/aws-health/index.md).

## EKS

One minor version at a time:

1. Look at the *upgrade insights*. They show old APIs that are still used:

```bash
aws eks list-insights --cluster-name <cluster> --query 'insights[].[name,insightStatus.status,kubernetesVersion]' --output table
```

2. Upgrade the control plane. That takes about 10 minutes, and your pods go on working:

```bash
aws eks update-cluster-version --name <cluster> --kubernetes-version <next-version>
aws eks wait cluster-active --name <cluster>
```

3. Upgrade the add-ons (`vpc-cni`, `coredns`, `kube-proxy`, `aws-ebs-csi-driver`).
4. Upgrade the nodes. They're replaced one after the other:

```bash
aws eks update-nodegroup-version --cluster-name <cluster> --nodegroup-name <group>
```

If the nodes don't become empty, a *Pod Disruption Budget* usually doesn't allow it. Look at `kubectl get pdb -A`. Don't use `--force` before you know what will be interrupted.

**Go back:** within 7 days, EKS can return the control plane to the version before. Nodes and add-ons have to fit the old version first. See [Roll back a cluster](https://docs.aws.amazon.com/eks/latest/userguide/rollback-cluster.html).

After 14 months of normal support, a cluster costs about six times as much (extended support).

## Lambda

```bash
aws lambda publish-version --function-name <function>        # keep the old state
aws lambda update-function-configuration --function-name <function> --runtime <new-runtime>
aws lambda wait function-updated-v2 --function-name <function>
```

Libraries and layers have to fit the new runtime too. Use an [alias](../../cli-reference/lambda/index.md#versions-and-aliases) to go back quickly.

## RDS and Aurora

| Kind | Example | Risk |
|---|---|---|
| Minor | MySQL 8.4.6 to 8.4.7 | Low. Can run by itself in the maintenance window |
| Major | PostgreSQL 16 to 17 | High. Test the application first |

For major versions, use a **blue/green deployment**. AWS builds a copy with the new version, keeps it up to date, and you switch when everything is tested. The interruption is usually below one minute.

```bash
aws rds create-blue-green-deployment --blue-green-deployment-name shop-upgrade \
  --source <db-arn> --target-engine-version <new-version> --target-db-parameter-group-name <new-parameter-group>
aws rds describe-blue-green-deployments --query 'BlueGreenDeployments[].[BlueGreenDeploymentIdentifier,Status,SwitchoverDetails[].Status]'
aws rds switchover-blue-green-deployment --blue-green-deployment-identifier <id> --switchover-timeout 300
```

The old database stays under a new name (`-old1`). Changes made after the switch aren't copied back to it.

## Operating system

Don't upgrade a server in place. Build a [new image](../../compute/amis/index.md), start new servers, and move the load balancer to them. For servers that can't be replaced, make an image first and test the upgrade with a copy.

## Verify

- The new version is shown by the commands above.
- The application was tested by a user, with its most important actions.
- Errors and response times are the same as the day before.

## Sources

- [Upgrade EKS](https://docs.aws.amazon.com/eks/latest/userguide/update-cluster.html)
- [Lambda runtimes](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html)
- [Blue/green for RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/blue-green-deployments.html)

## See also

- [Patch Manager](../../compute/patch-manager/index.md)
- [EKS commands](../../cli-reference/eks/index.md)
