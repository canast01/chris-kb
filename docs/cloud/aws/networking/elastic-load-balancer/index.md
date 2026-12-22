---
tags:
  - aws
  - networking
description: "AWS load balancers: ALB, NLB or GWLB, why targets are unhealthy, what 502, 503 and 504 mean, certificates and access logs."
---
# AWS Elastic Load Balancer

<div class="kb-summary">
A load balancer spreads requests over several servers and leaves out broken ones. If users see 502, 503 or 504, the number already tells you where to look.

*Applies to: Application and Network Load Balancer · AWS CLI v2*
</div>

```d2
direction: right

u: "User"
l: "Listener 443\ncertificate"
r: "Rules\nhost and path"
t1: "Target group web"
t2: "Target group api"
h: "Health check\n/health"

u -> l -> r
r -> t1: "www.example.com"
r -> t2: "/api/*"
h -> t1
h -> t2
```

## Which one?

| | Application (ALB) | Network (NLB) | Gateway (GWLB) |
|---|---|---|---|
| For | Websites and APIs | Any TCP, UDP or TLS | Firewalls from other vendors |
| Rules by host and path | Yes | No | No |
| Fixed address | No, only a name | Yes, one per zone | – |
| Address of the client | In the header `X-Forwarded-For` | Can be kept | Kept |

The *Classic Load Balancer* is old. Move to one of the others.

## Error numbers (ALB)

| Error | Meaning | Check |
|---|---|---|
| **502** | The server sent a wrong answer or closed the connection | Keep-alive of the server has to be **longer** than the idle timeout of the load balancer (60 seconds). Also: crash, TLS to the server, headers that are too large |
| **503** | No server is registered, or all are stopped | Target group |
| **504** | No connection within 10 seconds, or no answer before the idle timeout | Security group of the server, slow application |
| **403** | AWS WAF blocked it | WAF log |
| **460** | The client gave up | Slow application |

Is it the load balancer or the application? Compare the metrics `HTTPCode_ELB_5XX_Count` and `HTTPCode_Target_5XX_Count`. The second one means that the application itself sent the error.

If **all** servers are unhealthy, the load balancer sends requests to all of them anyway. So unhealthy servers alone don't cause a 503.

## Servers are unhealthy

```bash
aws elbv2 describe-target-health --target-group-arn <target-group-arn> \
  --query 'TargetHealthDescriptions[].[Target.Id,Target.Port,TargetHealth.State,TargetHealth.Reason,TargetHealth.Description]' --output table
```

| Reason | Solution |
|---|---|
| `Target.Timeout` | The security group of the server has to allow the port from the group of the load balancer. Or the application is too slow |
| `Target.ResponseCodeMismatch` | The check address answers with another number, for example 302 or 401. Use an address without a login |
| `Target.FailedHealthChecks` | No program on this port |
| `Target.NotInUse` | The zone isn't turned on at the load balancer, or no rule uses the group |

Test it from another server in the same VPC: `curl -v http://<server-ip>:<port>/health`

Use a simple address such as `/health` that shows whether **this** server works. If it also tests the database, a short problem there makes all servers unhealthy at once.

## HTTPS

- Get certificates from [Certificate Manager](../../security/certificate-manager/index.md), so they're renewed by themselves.
- Send port 80 to 443 with a redirect rule.
- Use a current security policy with TLS 1.2 and 1.3:

```bash
aws elbv2 describe-listeners --load-balancer-arn <arn> --query 'Listeners[].[Port,Protocol,SslPolicy,Certificates[0].CertificateArn]' --output table
```

## Take a server out for maintenance

```bash
aws elbv2 deregister-targets --target-group-arn <target-group-arn> --targets Id=<instance-id>
aws elbv2 wait target-deregistered --target-group-arn <target-group-arn> --targets Id=<instance-id>
# … work …
aws elbv2 register-targets --target-group-arn <target-group-arn> --targets Id=<instance-id>
```

Open requests get time to finish (300 seconds at first).

## Access logs

They're off at first. Turn them on, because you can't look back otherwise:

```bash
aws elbv2 modify-load-balancer-attributes --load-balancer-arn <arn> \
  --attributes Key=access_logs.s3.enabled,Value=true Key=access_logs.s3.bucket,Value=<bucket>
```

If all processing times are `-1`, the request never reached a server.

Also turn on deletion protection (`deletion_protection.enabled`), and use at least two zones.

## Sources

- [Troubleshoot an ALB](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html)
- [Health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
- [503 errors](https://repost.aws/knowledge-center/alb-troubleshoot-503-errors)

## See also

- [Auto Scaling](../../compute/auto-scaling/index.md)
- [Route 53](../route-53/index.md)
