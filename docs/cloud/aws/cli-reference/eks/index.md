---
tags:
  - aws
description: "AWS CLI for EKS: connect kubectl, node groups, add-ons, access entries, Fargate, and rights for pods."
---
# EKS with the AWS CLI

<div class="kb-summary">
The AWS CLI manages the cluster, its nodes and its access. Everything inside the cluster is done with `kubectl`.

*Applies to: AWS CLI v2 · Amazon EKS*
</div>

```d2
direction: right

y: "You\nIAM role"
e: "Access entry"
c: "Cluster\ncontrol plane by AWS"
n: "Node group\nyour EC2 servers"
p: "Pods"
r: "IAM role\nPod Identity"

y -> e -> c
c -> n -> p
p -> r: "gets rights"
```

## Connect

```bash
aws eks list-clusters
aws eks update-kubeconfig --name <cluster> --alias <short-name>
kubectl get nodes
```

`You must be logged in to the server` means that your role has no access entry. See below.

## Status

```bash
aws eks describe-cluster --name <cluster> --query 'cluster.[status,version,platformVersion,health.issues,resourcesVpcConfig.endpointPublicAccess]'
aws eks list-insights --cluster-name <cluster> --query 'insights[].[name,insightStatus.status]' --output table
```

If the API can be reached from the internet, limit it to your addresses with `publicAccessCidrs`.

## Node groups

```bash
aws eks list-nodegroups --cluster-name <cluster>
aws eks describe-nodegroup --cluster-name <cluster> --nodegroup-name <group> --query 'nodegroup.[status,version,releaseVersion,scalingConfig,health.issues]'
aws eks update-nodegroup-config --cluster-name <cluster> --nodegroup-name <group> --scaling-config minSize=2,maxSize=6,desiredSize=3

# New image with security updates, nodes are replaced one after the other
aws eks update-nodegroup-version --cluster-name <cluster> --nodegroup-name <group>
```

If the Cluster Autoscaler is running, it changes `desiredSize` itself.

## Who may use the cluster?

```bash
aws eks list-access-entries --cluster-name <cluster>
aws eks create-access-entry --cluster-name <cluster> --principal-arn <role-arn>
aws eks associate-access-policy --cluster-name <cluster> --principal-arn <role-arn> \
  --policy-arn arn:aws:eks::aws:cluster-access-policy/AmazonEKSViewPolicy --access-scope type=namespace,namespaces=shop
```

Other policies are `AmazonEKSEditPolicy`, `AmazonEKSAdminPolicy` and `AmazonEKSClusterAdminPolicy`. The old way with the ConfigMap `aws-auth` is deprecated. A change from `API_AND_CONFIG_MAP` to `API` can't be undone.

## Add-ons

```bash
aws eks list-addons --cluster-name <cluster>
aws eks describe-addon --cluster-name <cluster> --addon-name vpc-cni --query 'addon.[status,addonVersion,health.issues]'
aws eks describe-addon-versions --addon-name vpc-cni --kubernetes-version <version> --query 'addons[0].addonVersions[].[addonVersion,compatibilities[0].defaultVersion]' --output table
aws eks update-addon --cluster-name <cluster> --addon-name vpc-cni --addon-version <addon-version> --resolve-conflicts PRESERVE
```

`PRESERVE` keeps your own changes, and `OVERWRITE` replaces them.

## Rights for pods

See [Pods in EKS](../../security/authentication/index.md#pods-in-eks).

```bash
aws eks list-pod-identity-associations --cluster-name <cluster> --query 'associations[].[namespace,serviceAccount,associationId]' --output table
```

## Fargate

Pods without your own nodes. A profile decides which pods run there:

```bash
aws eks create-fargate-profile --cluster-name <cluster> --fargate-profile-name jobs \
  --pod-execution-role-arn <role-arn> --subnets <private-subnet> --selectors namespace=jobs
```

DaemonSets and EBS volumes don't work on Fargate.

## Errors

| Problem | Cause |
|---|---|
| Nodes don't appear | Role of the nodes has no access, or the subnet has no way to the API and to ECR |
| `NodeCreationFailure` | The same. Look at the system log of the EC2 server |
| Pod stays in `ContainerCreating`, `failed to assign an IP address` | Subnet is full, or the limit of the server type |
| Node group stays in `UPDATING` | A Pod Disruption Budget stops the replacement |

## Sources

- [aws eks](https://docs.aws.amazon.com/cli/latest/reference/eks/)
- [Access entries](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html)
- [Troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html)

## See also

- [Upgrade EKS](../../operations/install-upgrade/index.md#eks)
- [Diagnostics](../../troubleshooting/diagnostics/index.md)
