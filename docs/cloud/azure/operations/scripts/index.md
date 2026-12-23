---
tags:
  - azure
  - operations
  - scripts
description: "Read-only Azure scripts for Bash: daily check, collect facts for an incident, compare before and after a change, end dates of secrets, and VMs without backup."
---
# Azure — Scripts

<div class="kb-summary">
Five short scripts for Bash. All of them only read. They change nothing in Azure.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

y: "You or a\nmanaged identity"
s: "Script"
a: "Azure"
r: "Report and\nexit code"

y -> s
s -> a: "only read"
a -> r
```

!!! note "How they were tested"
    The logic ran with a stand-in for the `az` command, and the commands and options were compared with Microsoft's reference. They haven't run against a real subscription yet. So start with a test subscription, and compare the result with the portal.

## Before you begin

- Bash, Python 3 and Azure CLI. The Cloud Shell has everything.
- `az login`, and the role **Reader**.
- `az extension add --name resource-graph` for scripts 1 and 5.
- Start: `bash <name>.sh …`.

## 1. Daily check

Asks four things at once: problems at Microsoft, sick resources, important alerts, failed backups.

```bash
#!/usr/bin/env bash
# azure-daily.sh: read-only morning check for one subscription
# Exit code: 0 = all good, 1 = look at it, 3 = a query failed
set -uo pipefail
SUB="${1:?Usage: azure-daily.sh <subscription-id>}"
bad=0; broken=0

show() {   # show "title" command...   Prints a finding for each line of output
  local title="$1" out; shift
  if ! out=$("$@" 2>/tmp/azure-daily.err); then
    echo "[ ?? ] $title: query failed: $(head -c 200 /tmp/azure-daily.err)"; broken=1; return
  fi
  if [ -z "$out" ]; then echo "[ OK ] $title"
  else echo "[LOOK] $title"; printf '%s\n' "$out" | sed 's/^/         /'; bad=1; fi
}

graph() { az graph query --subscriptions "$SUB" --first 100 -q "$1" --query "data[].line" --output tsv; }

show "Problems at Microsoft" graph "servicehealthresources
  | where type =~ 'microsoft.resourcehealth/events'
  | where properties.EventType == 'ServiceIssue' and properties.Status == 'Active'
  | project line = tostring(properties.Title)"

show "Resources that aren't healthy" graph "healthresources
  | where type =~ 'microsoft.resourcehealth/availabilitystatuses'
  | where properties.availabilityState in ('Unavailable', 'Degraded')
  | project line = strcat(tostring(properties.availabilityState), '  ', tostring(properties.targetResourceId))"

show "Open alerts, severity 0 and 1" graph "alertsmanagementresources
  | where type =~ 'microsoft.alertsmanagement/alerts'
  | extend e = properties.essentials
  | where e.monitorCondition == 'Fired' and e.severity in ('Sev0', 'Sev1')
  | project line = strcat(tostring(e.severity), '  ', name, '  ', tostring(e.targetResourceName))"

show "Failed backups, last 24 hours" graph "recoveryservicesresources
  | where type =~ 'microsoft.recoveryservices/vaults/backupjobs'
  | where todatetime(properties.startTime) > ago(1d) and properties.status == 'Failed'
  | project line = strcat(tostring(properties.entityFriendlyName), '  ', tostring(properties.operation))"

rm -f /tmp/azure-daily.err
[ "$broken" = 1 ] && exit 3
exit "$bad"
```

If a query fails, the script says so and ends with 3. An error is **never** shown as *OK*.

## 2. Collect facts for an incident

Saves activity log, VMs, rules, routes and boot logs in a folder that only you can read.

```bash
#!/usr/bin/env bash
# azure-collect.sh: collect facts about one resource group for an incident. Changes nothing
set -uo pipefail
SUB="${1:?Usage: azure-collect.sh <subscription-id> <resource-group>}"
RG="${2:?Usage: azure-collect.sh <subscription-id> <resource-group>}"
umask 077
DIR="azure-$RG-$(date -u +%Y%m%dT%H%M%SZ)"; mkdir "$DIR" || exit 1

save() {   # save file command...
  local f="$1"; shift
  if "$@" > "$DIR/$f" 2> "$DIR/$f.err"; then rm -f "$DIR/$f.err"; echo "ok      $f"
  else echo "FAILED  $f (see $f.err)"; fi
}

save activity.json   az monitor activity-log list --subscription "$SUB" --resource-group "$RG" --offset 24h --max-events 1000 --output json
save resources.txt   az resource list --subscription "$SUB" --resource-group "$RG" --query "[].{name:name, type:type, region:location}" --output table
save vms.txt         az vm list --subscription "$SUB" --resource-group "$RG" --show-details --query "[].{vm:name, state:powerState, size:hardwareProfile.vmSize, ip:privateIps, zone:zones[0]}" --output table
save nsg.json        az network nsg list --subscription "$SUB" --resource-group "$RG" --query "[].{nsg:name, rules:securityRules}" --output json
save routes.json     az network route-table list --subscription "$SUB" --resource-group "$RG" --output json
save locks.txt       az lock list --subscription "$SUB" --resource-group "$RG" --output table

for vm in $(az vm list --subscription "$SUB" --resource-group "$RG" --query "[].name" --output tsv); do
  save "boot-$vm.log" az vm boot-diagnostics get-boot-log --subscription "$SUB" --resource-group "$RG" --name "$vm"
done
echo "Done: $DIR"
```

Logs can contain secrets. Read [Escalation](../../troubleshooting/escalation/index.md) before you share the folder.

## 3. Before and after a change

Saves a list of resources, VMs and security rules, and shows the difference afterwards.

```bash
#!/usr/bin/env bash
# azure-compare.sh: state of a resource group before and after a change. Changes nothing
#   azure-compare.sh before <subscription-id> <resource-group>
#   azure-compare.sh after  <subscription-id> <resource-group>
set -euo pipefail
WHEN="${1:?before or after}"; SUB="${2:?subscription id}"; RG="${3:?resource group}"
case "$WHEN" in before|after) ;; *) echo "First word must be before or after" >&2; exit 2;; esac
F="state-$RG"

{
  az resource list --subscription "$SUB" --resource-group "$RG" --query "sort_by([].{t:type, n:name}, &n)[].join('  ', [t, n])" --output tsv | sed 's/^/resource  /'
  az vm list --subscription "$SUB" --resource-group "$RG" --show-details --query "sort_by([], &name)[].join('  ', [name, powerState, hardwareProfile.vmSize])" --output tsv | sed 's/^/vm        /'
  az network nsg list --subscription "$SUB" --resource-group "$RG" --query "sort_by([], &name)[].{g:name, r:securityRules[].join(' ', [name, direction, access, to_string(priority)])}[].r[]" --output tsv | sed 's/^/rule      /'
} > "$F.$WHEN.new"
mv "$F.$WHEN.new" "$F.$WHEN"

if [ "$WHEN" = before ]; then echo "Saved: $F.before"; exit 0; fi
[ -f "$F.before" ] || { echo "No $F.before found" >&2; exit 2; }
if diff "$F.before" "$F.after"; then echo "No difference"; else echo "Lines with < were there before, lines with > are new"; fi
```

## 4. What ends soon

Certificates and secrets in Key Vaults, and the first password of each app in Entra ID.

```bash
#!/usr/bin/env bash
# azure-expiry.sh: certificates and secrets in Key Vaults, and passwords of apps that end soon. Read-only
# Exit code: 0 = nothing, 1 = something ends soon, 3 = a query failed
set -uo pipefail
SUB="${1:?Usage: azure-expiry.sh <subscription-id> [days]}"; DAYS="${2:-30}"
LIMIT=$(python3 -c "import datetime,sys; print((datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(days=int(sys.argv[1]))).strftime('%Y-%m-%dT%H:%M:%S'))" "$DAYS") || exit 3
found=0; broken=0

report() {   # reads lines "date<TAB>name"
  local d n
  while IFS=$'\t' read -r d n; do
    [ -n "$d" ] && [ "$d" != None ] || continue
    if [[ "$d" < "$LIMIT" ]]; then printf '%s  %s: %s\n' "${d:0:10}" "$1" "$n"; found=1; fi
  done
}

vaults=$(az keyvault list --subscription "$SUB" --query "[].name" --output tsv) || exit 3
Q="[?attributes.enabled].[attributes.expires, name]"
noaccess() { echo "??          $1: no access to the list of $2" >&2; broken=1; }
for v in $vaults; do
  if out=$(az keyvault certificate list --subscription "$SUB" --vault-name "$v" --query "$Q" --output tsv 2>/dev/null)
  then report "$v, certificate" <<< "$out"; else noaccess "$v" certificates; fi
  if out=$(az keyvault secret list --subscription "$SUB" --vault-name "$v" --query "$Q" --output tsv 2>/dev/null)
  then report "$v, secret" <<< "$out"; else noaccess "$v" secrets; fi
done

if out=$(az ad app list --all --query "[].{n:displayName, p:passwordCredentials}[?p[0]].[p[0].endDateTime, n]" --output tsv)
then report "app password" <<< "$out"
else broken=1; fi

[ "$broken" = 1 ] && exit 3
exit "$found"
```

- It needs the role **Key Vault Reader**, which shows names and dates but not the contents.
- Apps with several passwords or with certificates: only the first password is checked. Look at the rest under **App registrations** → **Certificates & secrets**.
- Secrets without an end date don't show up. [Set one](../../security/key-vault/index.md).

## 5. VMs without backup

```bash
#!/usr/bin/env bash
# azure-nobackup.sh: VMs without Azure Backup, in all subscriptions you can read. Read-only
set -euo pipefail
az graph query --first 1000 --query "data[]" --output table -q "
resources
| where type =~ 'microsoft.compute/virtualmachines'
| project id = tolower(id), vm = name, resourceGroup, subscriptionId, environment = tostring(tags['environment'])
| join kind=leftouter (
    recoveryservicesresources
    | where type =~ 'microsoft.recoveryservices/vaults/backupfabrics/protectioncontainers/protecteditems'
    | where properties.backupManagementType == 'AzureIaasVM'
    | project id = tolower(tostring(properties.sourceResourceId)), protected = 'yes'
  ) on id
| where isempty(protected)
| project vm, resourceGroup, environment, subscriptionId
| order by environment asc, vm asc"
```

VMs that are protected in another way (for example with Veeam) show up too.

## Run on a schedule

Best on a small VM or in a pipeline with a **managed identity** that has only the role *Reader*:

```bash
az login --identity
bash azure-daily.sh <subscription-id> || echo "Look at it"
```

## Verify

- Stop a test VM, wait a few minutes, and run script 3 with `after`: it must show the change.
- Take the right away for a moment: script 1 must end with 3, not with 0.

## Sources

- [Resource Graph: tables](https://learn.microsoft.com/azure/governance/resource-graph/reference/supported-tables-resources)
- [Examples for queries](https://learn.microsoft.com/azure/governance/resource-graph/samples/samples-by-table)
- [Backup in Resource Graph](https://learn.microsoft.com/azure/backup/query-backups-using-azure-resource-graph)

## See also

- [Azure — Health Checks](../health-checks/index.md)
- [Azure CLI Reference](../../cli-reference/index.md)
