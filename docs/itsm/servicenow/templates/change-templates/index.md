---
tags:
  - servicenow
  - templates
  - change-management
description: "Change templates to copy: server updates, certificate, firewall rule, VM resize, storage firmware and network change, each with plan, test and way back."
---
# ServiceNow — Change Templates

<div class="kb-summary">
Texts to copy for the most common infrastructure changes. Adapt what is in angle brackets.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

t: "Template"
a: "Adapt it"
c: "Change request"
s: "Often used and safe:\nstandard change"

t -> a -> c
c -> s
```

## Two kinds in ServiceNow

| Kind | Does | Where |
|---|---|---|
| Standard change template | Fills in the fields **and** replaces the approval | [Standard Changes](../../change-management/standard-changes/index.md) |
| Form template | Only fills in the fields | Form menu → **Templates** |

The texts below work for both.

## Update servers

```text
Short description:   Install updates of <month>, server group <group>
Implementation plan: 1. Check that last night's backup worked
                     2. Put the servers into maintenance in monitoring
                     3. First half: install, restart, test
                     4. Only if the first half is healthy: second half
                     5. End maintenance
Test plan:           Services run, no new errors in the log, application test by <name>
Backout plan:        Remove the update, or restore the snapshot of <time>.
                     Decision at <time> at the latest
Impact:              None with two servers per service. Otherwise <minutes> per server
```

## Renew a certificate

```text
Short description:   Renew certificate for <name>, ends on <date>
Implementation plan: 1. Compare names in the new certificate with the old one
                     2. Save the old certificate and settings
                     3. Install the new one with its chain, reload the service
Test plan:           openssl s_client -connect <name>:443 -servername <name> shows the new
                     end date and "Verify return code: 0". Test with a phone too
Backout plan:        Put the old certificate back. Works only until <end date>
Impact:              None, or a short interruption when the service is reloaded
```

## Firewall rule

```text
Short description:   Allow <source> to <destination>, port <port>
Justification:       <application>, requested by <owner>, valid until <date>
Implementation plan: 1. Save the configuration
                     2. Add the rule above the blocking rule, with this change number
Test plan:           Connection works from <source>. From another address it's still blocked
Backout plan:        Turn off the rule, 2 minutes
Impact:              None for existing connections
```

## Resize a VM

```text
Short description:   Change size of <vm> from <old> to <new>
Implementation plan: 1. Note the old size, check for snapshots
                     2. Shut down, change, start
Test plan:           System shows the new size, application test by <name>
Backout plan:        Same steps with the old size, 10 minutes
Impact:              <vm> is off for about 10 minutes
```

## Firmware of storage

```text
Short description:   Update firmware of <array> from <old> to <new>
Implementation plan: 1. Health check of the vendor without errors
                     2. Every server has working paths to BOTH controllers (list attached)
                     3. Update one controller, wait until all paths are back, then the other
Test plan:           Paths complete on all servers, response time as before
Backout plan:        Usually NOT possible after the second controller. Before that: stop and
                     call the vendor, case <number>
Impact:              None if all paths work. Higher response time for about <time>
```

## Network change

```text
Short description:   <what> on <device>
Implementation plan: 1. Save the configuration
                     2. Second way in is ready (console or management network)
                     3. Set an automatic way back, for example "commit confirmed 10" or "reload in 10"
                     4. Change, test, then make it permanent
Test plan:           Neighbors, routes and counters as before, 5 test destinations reachable
Backout plan:        Wait until the automatic way back works, or load the saved configuration
Impact:              Seconds, in the worst case until the way back is done
```

## Before you submit

- Would a colleague manage it with this text alone?
- Is the way back **tested**, or only written?
- Does the planned time include the way back?

## Sources

- [Create a change request](https://www.servicenow.com/docs/r/it-service-management/change-management/t_CreateAChange.html)
- [Change templates](https://www.servicenow.com/docs/r/it-service-management/change-management/change-templates.html)

## See also

- [Change Request (RFC)](../../change-management/change-request/index.md)
- [Change Plan Template](../change-plan-template/index.md)
