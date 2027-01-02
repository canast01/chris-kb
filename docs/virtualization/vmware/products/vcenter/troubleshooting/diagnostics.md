---
tags:
  - troubleshooting
  - vcenter
  - vmware
  - vsphere-8
search:
  boost: 1.5
description: "Find out what is wrong with vCenter: disks, services, certificates, time, names and sign-in. Every command on this page only reads."
---
# vCenter — Diagnostics

<div class="kb-summary">
Find the cause in six steps, with commands that only read. Then go to the fix.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Disks"
b: "2. Services"
c: "3. Certificates"
e: "4. Time and names"
f: "5. Sign-in"
g: "6. Logs"
a -> b -> c -> e -> f -> g
```

**Keep this order.** A full disk stops services, and a stopped service looks like a sign-in problem.

Do you know the problem already? Go to [Common Issues](common-issues.md).

## Before you begin

- **SSH** to vCenter as `root`, then type `shell`. No SSH? Use the console of the machine
- Write down the exact message, and when it started
- One user, one host, or everybody? This tells you where to look

## 1. Disks

```bash
df -h
df -i
```

| Folder | What is in it | Full means |
|---|---|---|
| `/storage/log` | Logs | The most common case |
| `/storage/seat` | Events, tasks, statistics | Often far too many events from one broken device |
| `/storage/db` | The database | Serious. Open a case |
| `/storage/core` | Memory dumps of crashes | A service crashes again and again. Look which one |
| `/storage/archive` | Database log | **Normal.** It may be 100% full |

vCenter warns at 80%. At **95%, it stops its main service by itself**, to protect the database. Sources: [KB 318953](https://knowledge.broadcom.com/external/article/318953), [KB 316438](https://knowledge.broadcom.com/external/article/316438).

## 2. Services

```bash
service-control --status --all
vmon-cli -s vpxd
```

- Good: `RunState: STARTED` and `HealthState: HEALTHY`
- Some services are normally stopped, if you don't use them: `vmcam`, `vmware-imagebuilder`, `vmware-netdumper`, `vmware-rbd-watchdog`, `vmware-vcha`

## 3. Certificates

```bash
for store in $(/usr/lib/vmware-vmafd/bin/vecs-cli store list | grep -v TRUSTED_ROOT_CRLS); do
  echo "== $store"
  /usr/lib/vmware-vmafd/bin/vecs-cli entry list --store $store --text | grep -ie "Alias" -ie "Not After"
done
```

The certificate for sign-in (STS) isn't in this list. You find it in the vSphere Client: **Administration → Certificates → Certificate Management**.

Expired? See [Certificates Expired](common-issues.md#certificates-expired).

## 4. Time and Names

```bash
timedatectl
ntpq -pn
nslookup vcenter.example.com
nslookup 192.0.2.10
```

- **Time:** one line starts with `*`, and `reach` is 377. More than 5 minutes wrong, and people from Active Directory can't sign in
- **Names:** the name gives the address, **and** the address gives the name

Set the time at `https://<vcenter>:5480` → **Time**.

## 5. Sign-In

```bash
service-control --status vmware-stsd
/usr/lib/vmware-vmafd/bin/vmafd-cli get-domain-name --server-name localhost
# Test the account that reads Active Directory. It asks for the password
ldapsearch -x -H ldaps://dc01.example.com:636 -b "DC=example,DC=com" \
  -D "svc-vcenter@example.com" -W "(sAMAccountName=jdoe)" dn
```

| Answer | Meaning |
|---|---|
| A line with `dn:` | The connection and the password are right |
| `Can't contact LDAP server` | Network, firewall, or a certificate that vCenter doesn't trust |
| `Invalid credentials` | The password of the service account is wrong or expired |

## 6. Logs

All are under `/var/log/vmware/`:

| Problem | Log |
|---|---|
| vCenter itself, hosts, tasks | `vpxd/vpxd.log` |
| Sign-in | `sso/vmware-identity-sts.log`, `sso/ssoAdminServer.log` |
| The web page | `vsphere-ui/logs/vsphere_client_virgo.log` |
| Certificates | `vmcad/certificate-manager.log` |
| Database | `vpostgres/postgresql-*.log` |
| Updates, port 5480 | `applmgmt/applmgmt.log` |
| Directory of users | `vmdird/vmdird-syslog.log` |

```bash
grep -iE "error|fatal|panic" /var/log/vmware/vpxd/vpxd.log | tail -50
# Look while you repeat the problem
tail -f /var/log/vmware/vpxd/vpxd.log
```

Search for the **time** of the problem first. Many lines with *error* are harmless.

## Look from Outside

??? info "PowerCLI: hosts, clusters, datastores, events"

    ```powershell
    Connect-VIServer -Server vcenter.example.com
    Get-VMHost | Where-Object { $_.ConnectionState -ne "Connected" } | Select-Object Name, ConnectionState
    Get-Cluster | Select-Object Name, HAEnabled, DrsEnabled, DrsAutomationLevel
    Get-Datastore | Sort-Object FreeSpaceGB | Select-Object Name, State, CapacityGB, FreeSpaceGB
    Get-VIEvent -Start (Get-Date).AddHours(-6) -Types Error -MaxSamples 500 |
      Select-Object CreatedTime, UserName, FullFormattedMessage
    $global:DefaultVIServer | Select-Object Name, Version, Build
    ```

??? info "REST API: health of vCenter"

    ```bash
    CA=/path/to/vcenter-ca.pem   # the CA that signed the certificate. Never skip this check
    # curl asks for the password, so it isn't saved in the history
    TOKEN=$(curl -s --cacert "$CA" -u administrator@vsphere.local \
      -X POST https://vcenter.example.com/api/session | tr -d '"')
    curl -s --cacert "$CA" -H "vmware-api-session-id: $TOKEN" \
      https://vcenter.example.com/api/appliance/health/system
    # Sign out
    curl -s --cacert "$CA" -H "vmware-api-session-id: $TOKEN" \
      -X DELETE https://vcenter.example.com/api/session
    ```

    Good is `"green"`. A certificate error here means: wrong address, or an expired or unknown certificate.

## Logs for Support

Any one of these:

- `https://<vcenter>:5480` → **Actions → Create Support Bundle**
- vSphere Client: right-click vCenter → **Export System Logs**
- SSH: `vc-support -l`. The file is in `/storage/log`. Copy it, then delete it, so that the disk doesn't fill up

Then open a [case](escalation.md). Source: [KB 330178](https://knowledge.broadcom.com/external/article/330178).

## Verify resolution

- [ ] No disk over 80%, except `/storage/archive`
- [ ] `vmon-cli -s vpxd` shows *HEALTHY*
- [ ] No certificate ends in the next 60 days
- [ ] You can sign out, and in again
- [ ] All hosts are *Connected*

## See also

- [vCenter Troubleshooting — Common Issues](common-issues.md)
- [vCenter — Escalation](escalation.md)
- [vCenter Is Down](../../../topics/scenarios/vcenter-down.md)
