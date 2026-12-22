---
tags:
  - aws
  - operations
  - scripts
  - vmware
description: "Read-only scripts for Amazon EVS: a daily status report in Python, a check for missing transit gateway routes, and a vSAN report in PowerCLI."
---
# Amazon EVS: Scripts

<div class="kb-summary">
Three scripts that only read. The first is for every day, the second finds missing transit gateway routes, and the third looks at vSAN.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

c: "Scheduler"
a: "evs_daily.py"
b: "evs_routes.py"
v: "vsan-report.ps1"
r: "Exit code\n0 good, 1 look at it,\n2 check didn't work"

c -> a -> r
c -> b -> r
c -> v -> r
```

## Before you begin

- Python 3.9 or later with a current `boto3`. Use a role, never keys in the script.
- Rights: `evs:Get*`, `evs:List*`, `ec2:Describe*` and `ec2:SearchTransitGatewayRoutes`.
- **Exit code 2 isn't good.** It means that nobody checked. Send an alert for 1 and for 2.

The two Python scripts were tested with sample data, not with a real environment. Try them by hand first.

## Daily report

```python
#!/usr/bin/env python3
"""EVS daily report. Reads only. Usage: evs_daily.py <env-id>"""
import sys
import boto3
from botocore.exceptions import BotoCoreError, ClientError


def pages(call, key, **args):
    while True:
        r = call(**args)
        yield from r.get(key, [])
        if not r.get('nextToken'):
            return
        args['nextToken'] = r['nextToken']


def main(env_id):
    evs, ec2 = boto3.client('evs'), boto3.client('ec2')
    bad = []

    env = evs.get_environment(environmentId=env_id)['environment']
    print(f"Environment {env['environmentState']}, status {env.get('environmentStatus')}")
    if env['environmentState'] != 'CREATED' or env.get('environmentStatus') != 'PASSED':
        bad.append(f"status is {env.get('environmentStatus')}")
    for c in env.get('checks', []):
        if c['result'] != 'PASSED':
            bad.append(f"check {c['type']} is {c['result']}")

    hosts = {}
    for h in pages(evs.list_environment_hosts, 'environmentHosts', environmentId=env_id):
        if h['hostState'] == 'DELETED':
            continue
        if h['hostState'] != 'CREATED':
            bad.append(f"host {h['hostName']} is {h['hostState']}")
        if h.get('ec2InstanceId'):
            hosts[h['ec2InstanceId']] = h['hostName']
    print(f"Hosts: {len(hosts)}")
    if not hosts:
        bad.append('no hosts found')
    else:
        r = ec2.describe_instance_status(InstanceIds=list(hosts), IncludeAllInstances=True)
        for s in r['InstanceStatuses']:
            name = hosts[s['InstanceId']]
            for kind in ('SystemStatus', 'InstanceStatus'):
                if s[kind]['Status'] != 'ok':
                    bad.append(f"{name}: {kind} is {s[kind]['Status']}")
            for e in s.get('Events', []):
                if not e.get('Description', '').startswith(('[Completed]', '[Canceled]')):
                    bad.append(f"{name}: {e['Code']} planned for {e.get('NotBefore')}")

    peers = [p for p in ec2.describe_route_server_peers()['RouteServerPeers']
             if p['VpcId'] == env['vpcId'] and p['State'] == 'available']
    print(f"Route Server peers: {len(peers)}")
    if len(peers) < 2:
        bad.append(f"only {len(peers)} Route Server peers")
    for p in peers:
        if p.get('BgpStatus', {}).get('Status') != 'up':
            bad.append(f"BGP to {p['PeerAddress']} isn't up")

    for b in bad:
        print('LOOK:', b)
    print('RESULT:', 'look at it' if bad else 'good')
    return 1 if bad else 0


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: evs_daily.py <env-id>')
    try:
        sys.exit(main(sys.argv[1]))
    except (BotoCoreError, ClientError) as e:
        print('CHECK DID NOT WORK:', e)
        sys.exit(2)
```

## Missing transit gateway routes

The transit gateway doesn't learn NSX networks. This script compares the VPC route tables with the transit gateway and lists the networks that your data center can't reach.

```python
#!/usr/bin/env python3
"""Finds NSX networks without a transit gateway route. Reads only.
Usage: evs_routes.py <vpc-id> <tgw-route-table-id>"""
import ipaddress
import sys
import boto3
from botocore.exceptions import BotoCoreError, ClientError


def main(vpc, table):
    ec2 = boto3.client('ec2')
    nsx = set()
    for page in ec2.get_paginator('describe_route_tables').paginate(
            Filters=[{'Name': 'vpc-id', 'Values': [vpc]}]):
        for t in page['RouteTables']:
            for r in t['Routes']:
                if r.get('Origin') == 'Advertisement' and r.get('DestinationCidrBlock'):
                    nsx.add(ipaddress.ip_network(r['DestinationCidrBlock']))
    if not nsx:
        print('No networks from NSX in this VPC. Is BGP down?')
        return 1

    missing = 0
    for net in sorted(nsx):
        found = ec2.search_transit_gateway_routes(
            TransitGatewayRouteTableId=table,
            Filters=[{'Name': 'route-search.supernet-of-match', 'Values': [str(net)]},
                     {'Name': 'state', 'Values': ['active']}])['Routes']
        # A default route usually leads to the internet, not to EVS
        good = [r for r in found if r['DestinationCidrBlock'] != '0.0.0.0/0'
                and any(a.get('ResourceId') == vpc for a in r.get('TransitGatewayAttachments', []))]
        print(f"{'ok     ' if good else 'MISSING'} {net}")
        missing += not good
    return 1 if missing else 0


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('Usage: evs_routes.py <vpc-id> <tgw-route-table-id>')
    try:
        sys.exit(main(*sys.argv[1:]))
    except (BotoCoreError, ClientError) as e:
        print('CHECK DID NOT WORK:', e)
        sys.exit(2)
```

If one large route covers all VM networks, everything shows `ok`. Direct Connect has its own list of allowed prefixes. The script doesn't check that.

## vSAN report

Run it on a computer that reaches vCenter. It uses a saved, encrypted login. Create the login once with `Get-Credential | Export-Clixml evs-cred.xml`, on Windows, with the account that later runs the script.

```powershell
param([Parameter(Mandatory)][string]$Server,
      [Parameter(Mandatory)][string]$CredentialFile,
      [int]$MaxUsedPercent = 70)

$ErrorActionPreference = 'Stop'
$bad = 0
try {
    Connect-VIServer $Server -Credential (Import-Clixml $CredentialFile) | Out-Null
    $clusters = @(Get-Cluster | Where-Object VsanEnabled)
    if (-not $clusters) { Write-Output 'No vSAN cluster found'; $bad++ }
    foreach ($c in $clusters) {
        $s = Get-VsanSpaceUsage -Cluster $c
        $used = [math]::Round(100 * (1 - $s.FreeSpaceGB / $s.CapacityGB))
        $sync = @(Get-VsanResyncingComponent -Cluster $c).Count
        $health = (Test-VsanClusterHealth -Cluster $c).OverallHealthStatus
        $away = @($c | Get-VMHost | Where-Object ConnectionState -ne 'Connected').Count
        Write-Output "$($c.Name): $used% used, health $health, $sync resyncing, $away hosts away"
        if ($used -ge $MaxUsedPercent -or "$health" -notin 'Passed', 'Green' -or $sync -or $away) { $bad++ }
    }
}
catch { Write-Output "CHECK DID NOT WORK: $_"; exit 2 }
finally { Disconnect-VIServer * -Confirm:$false -ErrorAction SilentlyContinue }
exit [int]($bad -gt 0)
```

This one wasn't tested against a real vCenter. A yellow health status also counts as "look at it", so [known harmless warnings](../troubleshooting/known-issues.md) have to be silenced in Skyline Health.

## Sources

- [EVS in boto3](https://docs.aws.amazon.com/boto3/latest/reference/services/evs.html)
- [SearchTransitGatewayRoutes](https://docs.aws.amazon.com/AWSEC2/latest/APIReference/API_SearchTransitGatewayRoutes.html)

## See also

- [Health checks](health-checks.md)
- [Commands](cli-reference.md)
