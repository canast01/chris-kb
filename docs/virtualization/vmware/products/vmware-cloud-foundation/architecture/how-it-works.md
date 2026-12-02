---
tags:
  - architecture
  - vcf
  - vmware
---
# VMware Cloud Foundation — How It Works

*Applies to: VMware vSphere 7.x / 8.x*
![VMware Cloud Foundation — How It Works](../../../../../assets/virtualization-vmware-vmware-cloud-foundation-architecture-h.svg)

```text
SDDC Manager → Security → Password Management
→ Select component → Rotate Password
```

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "Cloud Admin" as ADM
participant "SDDC Manager" as SDDC
participant "vCenter Server" as VC
participant "NSX Manager" as NSX
participant "vSAN" as VSAN
participant "Aria Suite\n(Ops / Auto)" as ARIA

ADM -> SDDC: Deploy workload domain
SDDC -> VC: Provision vCenter
SDDC -> NSX: Configure overlay network
SDDC -> VSAN: Create datastore
SDDC -> ARIA: Register management pack
VC --> SDDC: vCenter ready
NSX --> SDDC: Network ready
VSAN --> SDDC: Storage ready
SDDC --> ADM: Workload domain live
@enduml
```


```text title="Expected output"
(no output — this is a PlantUML diagram definition block, not executable bash code)
```

!!! danger "Commands that asked to change passwords and listed logins removed"
    The old block said it changed one password, but it **didn't name a host**. Its status check then printed the **full login response**. It also put a **password in the command** and skipped the certificate check. If a real password was used, tell the security team. The response **might include passwords**, even if a command only shows some of it. We haven't confirmed this, so **treat the whole response as secret**. If anyone fetched it, **contact the security team straight away**. Don't run the command again, or copy or share the output. Let them lead on any password changes with the VMware team and support. If a password change was sent, check SDDC Manager, sign-in, backups and monitoring. **Don't try again, stop it suddenly, restart SDDC Manager or update passwords by hand.** Keep any open admin session open, and contact Broadcom support. For EVS, contact AWS support too. If people or services have lost access, treat it as an outage. Follow the [safe password change plan](../operations/procedures.md#plan-a-password-change-safely). This is general safety guidance. It wasn't checked against a VMware or AWS guide.

```text
SDDC Manager → Security → Certificate Management
→ View expiry per component → Renew or Replace
```
```bash
CA=/path/to/sddc-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
## Check certificate expiry across all components (API)
curl -s --cacert "$CA" -u admin@local \
  "https://sddc-manager.example.local/v1/certificates" | \
  python3 -m json.tool | grep -E "expirationDate|resourceFqdn"
```
```text
SDDC Manager → Network Settings → Network Pools
→ Create pool → specify VLAN, subnet, gateway, IP range
```
```text
1. Rack and cable host; configure BIOS baseline
2. Install ESXi (or use Auto Deploy)
3. Set management IP, FQDN, DNS — must resolve forward and reverse
4. SDDC Manager → Inventory → Hosts → Commission
   → Provide ESXi IP and root credentials
   → SDDC Manager validates: HCL, SSH, DNS, NTP
5. Host enters "Unassigned" state — available for domain expansion
```
```text
SSH to SDDC Manager appliance (vcf user → sudo), then check:
/var/log/vmware/vcf/sddc-manager/vcfops.log     # LCM and orchestration
/var/log/vmware/vcf/sddc-manager/sddc-svc.log   # core SDDC Manager service
/var/log/vmware/vcf/lcm/lcm-debug.log           # Lifecycle Management detail
/var/log/vmware/vcf/domainmanager/dm.log        # Workload domain operations
/var/log/vmware/vcf/commonsvcs/audit.log        # Admin actions and API calls
```

![VMware Cloud Foundation — How It Works](../../../../../assets/virtualization-vmware-vmware-cloud-foundation-architecture-how-it-works-mermaid-svg.svg)

## See also

- [VMware Cloud Foundation — Design Standards](../design-standards/)
- [VMware Cloud Foundation — Deploy](../../deploy/)
- [VMware Cloud Foundation — Integrations](../integrations/)
