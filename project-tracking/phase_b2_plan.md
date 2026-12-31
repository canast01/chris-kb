# Phase B2 plan

Drafted 2026-12-30 from the Phase A gap notes in `cert_kb_queue.md`. Phase B1 fixed wrong content. **Phase B2 adds the missing pages.** Started 2026-12-30, in the order below. Decision 1 is done (2026-12-30). The other decisions below are still open, so nothing else is merged or moved.

Done: Veeam and NetBackup (2026-12-30), without NetBackup appliances (guides not found). Commvault and SnapMirror (2026-12-31). Data Domain waits for Dell's guides.

Each row lists only new pages. The full gap notes and exam sources stay in the queue. Page topics came from research done in July to November 2026, so check the exam page again before starting a section.

## Rules for every section

- Check each fact against a vendor document. If there's no document, leave the topic out and note it
- Cite the source on the page. Never invent commands, output, versions or limits
- Add one page that maps each exam objective to a KB page
- Pass the full audit, then publish one section at a time

## Decisions to make first

| # | Question | Suggestion |
|---|---|---|
| 1 | Merge `cloudiq` into `dell-aiops`? It's the same product under its new name | **Done** (2026-12-30) |
| 2 | Move `insightiq` and `superna-eyeglass` from NetApp to Dell? They work with PowerScale | Yes, with redirects |
| 3 | Merge `cod` into `fod`? They cover the same Dell program | Yes |
| 4 | Remove the second Evergreen//One section inside `evergreen`? | Yes, keep `evergreen-one` |
| 5 | Keep `cisco-dcnm`? Cisco ended support on April 30, 2026 | Keep as legacy, add only a migration page |
| 6 | Which exams do you plan to take? | Do those sections first. The order below is only a guess |

## Wave 1: the systems that protect data

| Section | Target | New pages |
|---|---|---|
| storage/products/dell/data-domain | D-PDD-OE-01, D-PDD-DY-01 | Secure Multitenancy; DD Management Center; Cloud Tier data movement; retention lock modes; hardware setup and network groups; replication types. **Needs Dell's guides** |
| backup/products/veeam | VMCE v13 | Backup methods and job settings; Veeam ONE; Recovery Orchestrator and DataLabs; NAS, agents and plug-ins |
| backup/products/netbackup | COH-284, COH-285 | Policies and storage lifecycle policies; job control and images; security and isolated recovery; tuning; appliances |
| backup/products/commvault | Vendor learning path; check objectives first | Plans; cyber resilience; protection for each workload |
| security/products/cyberark | PAM Self-Hosted Engineer | CPM; PSM and HTML5 Gateway; PSMP; PVWA and REST API; Vault install and hardening; sign-in integration; tuning. **Needs vendor access** |
| storage/products/netapp/snapmirror | NS0-165 data protection, NCIE-DP | Policy types; fan-out and cascade; SVM disaster recovery; active sync; SnapMirror to cloud and S3 |
| storage/products/netapp/snapcenter | NCIE-DP, SnapCenter 6.2 | Linux server; high availability and server recovery; one page for each plug-in; comparison with NetApp Backup and Recovery |

## Wave 2: VMware Cloud Foundation 9

Do `vmware-cloud-foundation` first, because the others link to it.

| Section | Target | New pages |
|---|---|---|
| virtualization/vmware/products/vmware-cloud-foundation | 2V0-17.25 | VCF Installer; fleet management; Identity Broker; storage; networking; import an existing vCenter |
| virtualization/vmware/products/esxi | 2V0-16.25 | vLCM images; Configuration Profiles; host and VM encryption; content libraries; storage policies |
| virtualization/vmware/products/vcenter | 2V0-16.25 | Reduced Downtime Update; Identity Broker; Linked Mode changes; import into VCF; Supervisor basics |
| virtualization/vmware/products/vsan | 3V0-23.25 | ESA and storage pools; principal and supplemental storage; storage clusters; vSAN data protection |
| virtualization/vmware/products/nsx | 3V0-25.25 | VPC and Transit Gateway; Projects; Federation; stateful services; packet walk; failover cases |
| virtualization/vmware/products/aria-operations | 3V0-22.25 | Capacity and rightsizing; What-If; cost; policies; application monitoring; alerts; management packs |
| virtualization/vmware/products/aria-operations-for-logs | 3V0-22.25 objective 4.12 | Logs in VCF 9; Cloud Proxy collection; move from 8.18; management packs |
| virtualization/vmware/products/aria-operations-for-networks | 3V0-22.25 objectives 4.1 and 4.13 | Scaling; flow collection; paths and dashboards; alerts and intents |
| virtualization/vmware/products/aria-automation | 3V0-21.25 | Provider portal; organizations; networking and quotas; blueprints and catalog; move from 8.18 |
| virtualization/vmware/products/aria-suite-lifecycle | 2V0-17.25 objective 4.2 | Move to VCF fleet management; certificates, passwords and licenses |
| virtualization/vmware/products/tanzu | 3V0-24.25 | Supervisor networking; zones; VKS clusters; Supervisor Services; offline setup |
| virtualization/vmware/products/srm | No exam; vendor guide | IP customization; reprotect; shared recovery site; stretched storage; offline mode |
| virtualization/vmware/products/vsphere-replication | No exam; vendor guide | Enhanced replication; retention and recovery points; extra servers; move to the unified appliance |
| virtualization/vmware/products/powercli | No exam; vendor guide | VCF modules; Image Builder; guest operations; content libraries |
| virtualization/vmware/products/vxrail | D-VXR-OE-02 | Add, replace and remove nodes; lifecycle; current hardware; VCF 9 on VxRail |
| virtualization/vmware/products/horizon | 1H0_25 | App Volumes; Dynamic Environment Manager; image optimization; help desk tools; Linux desktops |
| virtualization/vmware/topics | 2V0-15.25 | VCF 9 troubleshooting cases; licensing; logs and diagnostics |

## Wave 3: storage arrays

| Section | Target | New pages |
|---|---|---|
| storage/products/dell/powerstore | D-PST-OE-23 | Thin clones; file quotas and NDMP; VMware storage; replication types; migration; Gen 3 hardware |
| storage/products/dell/powermax | D-PVM-OE-01 | Data Mobility; SnapVX in depth; Unisphere planning; provisioning; PowerMax File |
| storage/products/dell/srdf-a | D-PVM-OE-01, D-PVM-DS-01 | Cycles and multi-session consistency; delta set extension and write pacing; three-site setups |
| storage/products/dell/srdf-s | D-PVM-OE-01, D-PVM-DS-01 | Modes and states; Metro, bias and witness; Star and cascaded |
| storage/products/dell/powerscale | D-PSC-DY-01 | Cluster setup; SmartConnect; access zones and ID mapping; job engine; antivirus; SmartLock; protection levels |
| storage/products/dell/unity | D-UN-OE-01 | File retention; I/O limits; quotas; LUN and NAS moves; thin clones; pool types |
| storage/products/dell/ecs | D-ECS-OE-23 | Access during an outage; Cloud Tier and CloudPools; setup; sizing. **Needs Dell's admin guide** |
| storage/products/dell/vplex | D-VPX-DY-A-24 | Metadata and logging volumes; detach rules and Witness; data migration; performance monitors |
| storage/products/dell/recoverpoint | D-RP-OE-A-24, D-RPVM-A-01 | Deployment Manager; splitters; distributed groups; copy and link policies; RP4VMs |
| storage/products/dell/powerpath | No exam; vendor guide | Load-balancing policies; path states; boot from SAN; licensing; Management Appliance 4.0 |
| storage/products/netapp/ontap | NS0-165 | System types; ransomware protection and multi-admin approval; S3; FlexGroup and FlexCache; networking; tiering; monitoring |
| storage/products/pure/flasharray | FASP | FlashArray File; SafeMode and policies; capacity planning; self-service upgrade; Fusion |
| storage/products/pure/flashblade | FBSP | Hardware and erasure coding; Fusion and Servers; tiering; quotas and QoS; replication types |
| storage/products/pure/pure1 | P1P | Dashboards; VM Analytics; assessments; access and API keys; subscriptions; log export |
| storage/products/ceph | EX260 objectives (retired) | A lab for each objective: users, pools, block, object, file; stretch mode; NVMe-oF |
| storage/products/netapp/insightiq | D-PSC-DY-01 monitoring | Simple and Scale installs; file system analytics; alerts; anomaly detection; access |
| storage/products/netapp/superna-eyeglass | No exam; vendor guide | Failover types; DNS and SPNs; readiness; failback; three sites; sizing |

## Wave 4: SAN and compute

| Section | Target | New pages |
|---|---|---|
| san/brocade/fabric-os | SAN Administrator | Gen 7 and Gen 8 hardware; TruFOS certificates; traffic tools; Access Gateway; FC routing; extension |
| san/brocade/sannav | SANnav Administrator | Install types; move from 2.x to 3.x; policy and flow management; disaster recovery; certificates |
| san/cisco/mds | 350-601 domains 3.0 and 5.3 | Fabric start-up; NPV and NPIV; device aliases; storage security; upgrades; congestion; automation |
| san/cisco/nexus-dashboard | 350-601, DCIT | SAN fabrics and zoning; SAN Insights; automation |
| san/cisco/cisco-dcnm | Legacy | Move from DCNM to Nexus Dashboard |
| compute/linux | EX200 (RHEL 10) | Shell scripting; storage lab; SELinux; scheduling; boot recovery; packages; tuning |
| compute/linux/mysql | 1Z0-918 | Query tuning; ClusterSet and Router; security features; backup and cloning; partitioning |
| compute/linux/postgresql | PostgreSQL 18 manual, chapters 16 to 30 | Roles and row security; vacuum internals; query tuning; replication lab; backup lab; upgrades |
| compute/windows-server | AZ-802 | Hyper-V; file and storage services; DNS and DHCP; hybrid management; monitoring |
| compute/windows-server/active-directory | AZ-802, SC-300 | Read-only domain controllers; service accounts; trusts; hybrid identity; recovery lab |
| compute/windows-server/sql-server | DP-300 | Performance; security features; high availability choices; hybrid and Azure |

## Wave 5: cloud, automation, ITSM and security

| Section | Target | New pages |
|---|---|---|
| cloud/aws | SAA-C03 | Disaster recovery patterns; messaging and Step Functions; data transfer; databases and analytics; security services; cost |
| cloud/aws/evs | 2V0-17.25 | VCF 9 on EVS; connectivity; host types and licenses |
| cloud/azure | AZ-104 | ARM and Bicep; storage tools and protection; containers; App Service; moving and placing VMs |
| virtualization/openshift | EX280 | Kustomize; Helm; routes; sign-in; quotas; operators; security contexts; jobs and probes |
| automation/ansible | EX374 | Collections; execution environments; filters and lookups; Git workflow |
| automation/github-actions | GH-200 | Writing actions; OIDC; attestations; enterprise rules |
| automation/powershell | AZ-040T00 | CIM; providers; jobs; pipeline binding; Azure; Microsoft 365; classes and linting |
| automation/python | PCPP1-32-102 | Decorators and descriptors; abstract classes and metaclasses; type hints and dataclasses; context managers; serialization; safe regex and templates |
| automation/terraform | Associate 004, Professional 002 | Meta-arguments; functions; provider aliases; validation; import and moved blocks; tests |
| itsm/git | GH-900 | GitHub accounts and repos; collaboration; Copilot and Codespaces; security; deeper Git |
| itsm/jira | ACP-120 | Cloud admin roles; permissions; field and screen schemes; project types; backup |
| itsm/confluence | ACP-220 | Cloud permissions; site settings; space and content management |
| itsm/servicenow | CSA, CIS-ITSM | Forms and lists; data tables; users and roles; update sets; catalog and flows; Problem; Request |
| security/certificates | SY0-801 objective 1.3 | Public certificate rules; cryptography basics; key management; AD CS attacks |
| security/products/venafi | No exam; vendor guide | Discovery; enrollment protocols; application objects; key storage; Server Agent; disaster recovery |

## Wave 6: services and subscriptions

| Section | Target | New pages |
|---|---|---|
| storage/products/dell/dell-aiops | No exam; vendor guide | Cybersecurity; Assistant; Collector; reports and tags; energy |
| storage/products/dell/cloudiq | See decision 1 | None. Merged into dell-aiops |
| storage/products/dell/apex-storage-as-a-service | No exam; vendor guide | Who does what; remote access; public cloud storage |
| storage/products/dell/fod | No exam; program terms | Committed and buffer capacity; metering and billing; reviewing an invoice |
| storage/products/dell/cod | See decision 3 | None. Merge |
| storage/products/netapp/keystone | No exam; vendor guide | Billing; capacity changes; add-ons; service levels; private mode |
| storage/products/pure/evergreen | No exam; vendor terms | Plan comparison; Flex billing and pooling |
| storage/products/pure/evergreen-one | No exam; vendor terms | Tiers; service levels and credits; billing; onboarding |

## Left over from B1

- **Need vendor guides:** Data Domain, ECS, CyberArk
- **Open command checks:** PowerMax `symstat` options, RecoverPoint batch `rp2`
- **Unity:** 371 procedure images that say "0 steps"
- **Untested:** many pages say nothing was run on a real system
