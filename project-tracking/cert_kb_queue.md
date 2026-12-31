# Certification-Grade KB — Daily Queue

Not part of the published site (excluded from mkdocs nav / not in `docs/`). This is the
working task queue for `[[project-certification-grade-kb]]` in Claude's memory system.

**Daily workflow for whoever picks up the next item** (per user instruction 2026-07-09):
1. Audit current state relevant to this item.
2. Prechecks — validate assumptions before doing the work.
3. Do ONE trial/item from the list below.
4. Test it for errors.
5. Commit it.
6. Run the full `site_audit.py` — 100%.
7. If clean: proceed to mark this item done, stop for the day.
8. If a bug is found: add a permanent check for it to `site_audit.py`, script the fix,
   fix it, re-audit, THEN mark this item done, stop for the day.
9. Do not start a second queue item in the same run — one per day, bounded token usage.

Check off `[x]` as items complete. Leave a one-line result note after each.

## Phase A — cert-blueprint research (one section per day)

For each: does a real, named, published certification exam exist for this product? If
yes — name it, find its official objectives/blueprint. If no — define the fallback
"expert-level" bar (vendor's own official training curriculum, or a well-regarded
community standard). Research via WebSearch, verify, don't assume from memory.

### Automation
- [x] automation/ansible
  - Audit (2026-07-09): KB has 5 top-level sections (architecture, deploy, operations,
    security, troubleshooting) plus a learning-path guide. Content is operationally
    focused (AWX/AAP admin, playbook ops, RBAC, troubleshooting) — no exam-blueprint-style
    content yet (no dedicated collections/EE authoring deep-dive, no Git-workflow-for-
    playbooks page, no filters/plugins/lookup-plugin reference).
  - Cert research (2026-07-09): Real, named, published cert exists — **Red Hat Certified
    Specialist in Developing Automation with Ansible Automation Platform (EX374)**, based
    on Ansible Automation Platform 2.5, counts toward RHCA. Official objectives (verified
    via direct fetch of the vendor page): Git repo management for playbooks; inventory
    variable structuring (host/group vars, special vars, dynamic overrides); task
    execution control (privilege escalation, selective task runs); filters/lookup/query
    plugins for external data and networking-variable manipulation; task delegation
    (`delegate_to`, fact delegation); content collections (create/install/publish);
    execution environments (build/run/upload/use in controller); advanced inventories &
    credentials (dynamic inventory from IdM/DB, machine & source-control credentials);
    automation controller operation (run playbooks, pull from Git/hub, run in an EE).
    Source (primary, vendor): https://www.redhat.com/en/services/training/red-hat-certified-specialist-developing-automation-ansible-automation-platform-exam?section=objectives
  - Gap vs blueprint: KB's `operations/` and `security/` cover controller RBAC/creds
    reasonably well already; missing dedicated coverage of collections authoring, EE
    build/publish workflow, and lookup/filter plugin usage — flagged for Phase B.
- [x] automation/github-actions
  - Audit (2026-07-09): KB has 5 top-level sections (architecture, deploy, operations,
    security, troubleshooting) plus a learning-path guide. Content covers: runner specs
    and execution model, concurrency/artifacts/platform limits (architecture); reusable
    workflows, composite actions, action version pinning, caching, matrix strategy
    (design-standards); basic pipeline setup and self-hosted runner registration (deploy);
    workflow/build/publish procedures and CLI reference (operations); hardening, access
    control, authentication (PAT/token), encryption/secrets masking (security); known
    issues, diagnostics, escalation (troubleshooting). No dedicated content yet on
    authoring/publishing custom actions (JS/Docker/composite action.yml metadata,
    Marketplace publishing), OIDC cloud federation detail, or enterprise-scale governance
    (org policies, IP allow lists, artifact attestations/SLSA provenance).
  - Cert research (2026-07-09): Real, named, published cert exists — **GitHub Actions
    Certification (exam GH-200)**, an official GitHub certification administered via
    Microsoft Learn / Pearson VUE (confirmed on GitHub's own docs.github.com
    certifications page). Intermediate level, 100 minutes, proctored. Skills measured as
    of January 2026, five domains: Author and manage workflows (20–25%) — triggers/events,
    workflow_dispatch inputs, workflow_call, jobs/steps/conditionals, service containers,
    matrix strategy, YAML anchors/aliases, contexts, expressions, caching, artifacts,
    GITHUB_STEP_SUMMARY; Consume and troubleshoot workflows (15–20%) — diagnosing failed
    runs, matrix expansion analysis, starter vs reusable workflows vs composite actions;
    Author and maintain actions (15–20%) — action types (JS/Docker/composite), metadata,
    Marketplace distribution, versioning; Manage GitHub Actions for the enterprise
    (20–25%) — org policies, runner groups/IP allow lists, encrypted secrets/variables at
    org/repo/env scope; Secure and optimize automation (10–15%) — environment protections,
    script-injection mitigation, GITHUB_TOKEN lifecycle, OIDC federation, SHA pinning,
    artifact attestations/SLSA, caching/retention for cost.
    Source (primary, GitHub's own confirmation): https://docs.github.com/en/get-started/showcase-your-expertise-with-github-certifications/about-github-certifications
    Source (official exam study guide, administered on GitHub's behalf via Microsoft
    Learn/Pearson VUE): https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/gh-200
    Source (official exam page): https://learn.microsoft.com/en-us/credentials/certifications/github-actions/
  - Gap vs blueprint: biggest gap is "Author and maintain actions" (15–20% of exam) —
    KB has no dedicated custom-action-authoring content at all. Also missing: OIDC
    federation walkthrough (mentioned only implicitly), artifact attestations/SLSA
    provenance, enterprise-level org policy/IP allow list detail, YAML anchors/aliases,
    GITHUB_STEP_SUMMARY job summaries. Flagged for Phase B.
- [x] automation/powershell
  - Audit (2026-11-23): KB has 5 top-level sections (architecture, deploy, operations,
    security, troubleshooting) plus learning-path, FAQ, release notes, known issues
    (27 pages, ~3,950 lines). Strong on: PS 7 vs 5.1 engine/runspaces/modules
    (architecture); WinRM/SSH remoting and ports; PowerCLI + AD/disk integrations;
    error handling, trace/transcript/script-block-logging diagnostics; module manifest
    creation + PSGallery publishing; scheduled tasks; JEA/execution policy/hardening;
    approved verbs and basic Pester (design-standards). Thin or missing: CIM sessions
    (`New-CimSession`), providers/PSDrives, background jobs (`Start-Job`/`Receive-Job`/
    `Start-ThreadJob`), pipeline parameter binding (ByValue/ByPropertyName), Microsoft
    Graph / Exchange Online / Az module administration (zero coverage), PowerShell
    classes, PSResourceGet, PSScriptAnalyzer as a lint gate.
  - Cert research (2026-11-23): **No formal cert.** Microsoft has no PowerShell-specific
    certification exam; PowerShell is only tested incidentally inside role exams
    (e.g. AZ-800/AZ-801 → AZ-802 Windows Server, MS-102 Microsoft 365).
    **Fallback: Microsoft's official instructor-led course AZ-040T00-A "Automate
    Administration with PowerShell"** (Advanced, 5 days, Windows Server/Administrator
    role, page updated 2025-12-04, no exam attached; the vendor page lists none).
    Its 11 modules in order: get started with Windows PowerShell; system administration
    tasks; the pipeline; providers & PowerShell drives; CIM/WMI; variables, arrays &
    hash tables; create & modify scripts; administer remote computers; manage cloud
    (Azure) resources; manage Microsoft 365 services; background jobs & scheduled jobs.
    Source (primary, vendor, verified via direct fetch): https://learn.microsoft.com/en-us/training/courses/az-040t00
    Supplementary bar for the authoring/craft side that AZ-040 doesn't cover (advanced
    functions, module layout, naming, error-handling, docs): Microsoft's own cmdlet
    development guidelines + the community PoshCode "PowerShell Practice and Style"
    guide (unofficial but the widely cited community standard, ~2.4k GitHub stars).
    Sources: https://learn.microsoft.com/en-us/powershell/scripting/developer/cmdlet/strongly-encouraged-development-guidelines
    and https://github.com/PoshCode/PowerShellPracticeAndStyle
  - Gap vs fallback bar: biggest gaps are AZ-040's cloud modules (Az for Azure
    resources, Microsoft Graph/Exchange Online for M365 — zero KB coverage), plus
    providers/PSDrives, CIM sessions, background jobs, and pipeline binding mechanics.
    Craft side: no PowerShell classes coverage; PSScriptAnalyzer/CI lint gate and
    PSResourceGet only mentioned in passing (one page each). Flagged for Phase B.
  - site_audit (2026-11-23): 59/65 clean. This run only edited this queue file
    (outside `docs/`), so none of the failures are from it. Besides Check 59's known soft
    heuristic, 5 checks fail and all predate this run: Check 6 (docs/goals,
    docs/goals-overview, docs/p, docs/p/bnl1n2i8 have no index.md; created 01:53, before
    this run), Check 35 (2,521 "See also" links flagged, e.g.
    `architecture/ports.md` → `../how-it-works/`; possibly the checker misresolving
    non-index pages, needs a look), Check 45 (vxrail cluster-software-stack.md missing
    *Applies to:*), Check 64 (confluence common-issues prose block), Check 65 (6 SVG
    vertical-overflow/occlusion; run scripts/svg_vertical_bugs_fix.py). Left for a
    dedicated fix session, not fixed here per the one-item rule.
- [x] automation/python
  - Audit (2026-11-23): KB has 5 top-level sections (architecture, deploy, operations,
    security, troubleshooting) plus learning-path, FAQ, release notes, known issues
    (27 pages, ~5,530 lines). Strongly ops-focused. Strong on: venv/pyenv install and
    upgrade, dependency pinning, pip-audit; REST/API clients with pagination/retry,
    requests/boto3/paramiko; logging and job design; pytest + pre-commit + ruff/black
    (design-standards); pdb/traceback diagnostics; secrets/Vault, `cryptography`, file
    permissions; pandas/CSV/Excel/Jinja2 reports. Thin or missing on the language itself:
    zero coverage of `yield`, context managers (`with` only in passing, no
    `__enter__`/`contextlib`), dataclasses, closures, `match-case`, properties/
    descriptors, ABCs, metaclasses, `ExceptionGroup`/`except*`, copy/deepcopy,
    pickle/shelve, `sqlite3`, PEP 257 docstrings; generators, decorators, type hints,
    classes/inheritance (only custom exception classes), PEP 8, and XML each get one or
    two passing mentions at most; comprehensions get none.
  - Cert research (2026-11-23): No vendor cert (the PSF does not certify). The
    recognised independent body is the **OpenEDG Python Institute**, whose ladder is
    PCEP → PCAP → PCPP1 → PCPP2. Both of the relevant exams were revised this month,
    so the notes below use the new versions.
    **Target bar: PCPP1-32-102 "Certified Professional Python Programmer: Software
    Development"** (blueprint v1.3, revised 2026-11-06; replaces PCPP1-32-101). 45 Qs,
    72% pass, no formal prerequisite (PCAP-level knowledge recommended). The cert page
    says 65 minutes, but the syllabus FAQ says the final blueprint doesn't set a duration.
    Seven sections: (1) Advanced OOP & core syntax 15% (special methods, function/class
    decorators, class/static methods, properties & descriptors, subclassing built-ins);
    (2) Abstract classes, metaclasses & exception groups 12% (ABCs, metaprogramming,
    exception chaining, `ExceptionGroup`/`except*`); (3) Data modelling, object mechanics
    & type systems 19% (shallow/deep copy, pickle/shelve, CSV/JSON/XML, type hints,
    dataclasses, context managers); (4) Text processing, formatting & security 12%
    (frozenset/frozen dataclasses, regex, advanced formatting, injection risks &
    templating incl. `string.Template`/t-strings); (5) Code development & maintenance 15%
    (PEPs/Zen, PEP 8, PEP 257, linters/formatters, dead code & coverage);
    (6) Services & logging 15% (networking, HTTP, REST, `sqlite3`, application and
    structured logging); (7) Collaborative engineering & AI-assisted development 12%
    (VCS strategy, technical risk, AI-assisted workflows and their governance).
    Source (primary, certifying body, verified via direct fetch): https://pythoninstitute.org/pcpp1-exam-syllabus
    (cert page: https://pythoninstitute.org/pcpp1)
    **Foundation bar: PCAP-31-04 "Certified Associate Python Programmer"** (blueprint
    v1.5, revised 2026-11-02; replaces PCAP-31-03). 42 Qs, 65 min, 72% pass. Six sections:
    modules & packages 12%, exceptions 12%, strings 9.5%, OOP 28.5%, advanced constructs &
    I/O 24% (comprehensions, `match-case`, lambda/map/filter, closures, file I/O,
    `pathlib`), testing/debugging/collaboration/AI assistance 14%.
    Source (primary, verified via direct fetch): https://pythoninstitute.org/pcap-exam-syllabus
  - Gap vs blueprint: the KB covers PCPP1 §6 (HTTP/REST/logging) and parts of §5
    (linters, pytest/coverage) well. §1–§4 are almost entirely missing (decorators,
    descriptors, ABCs/metaclasses, exception groups, dataclasses, type hints, context
    managers, copy semantics, serialization, regex/templating injection safety), as is
    §7 (AI-assisted development governance). On the PCAP side: closures, comprehensions,
    `match-case`, packages/namespaces, inheritance/MRO. Flagged for Phase B; it may
    need a new "language" subsection, since the existing tree is ops-oriented.
  - site_audit (2026-11-23): 67/67 clean (full run, no exceptions triggered). This run
    only edited this queue file.
- [x] automation/terraform
  - Audit (2026-11-24): KB has 5 top-level sections (architecture, deploy, operations,
    security, troubleshooting) plus learning-path, FAQ, release notes, known issues
    (27 pages, ~6,550 lines; *Applies to: Terraform 1.x*). Strongly ops-focused. Strong
    on: core workflow (init/plan -out/apply), remote backends and state locking
    (S3 backend, `force-unlock`), CLI state surgery (`state list/show/mv/rm/pull/push`),
    `terraform import` CLI, workspaces, `.terraform.lock.hcl` and `required_providers`,
    drift detection, TF_LOG diagnostics, tfvars, OIDC and static-analysis scanners
    (tflint/checkov/tfsec), Sentinel mentioned in hardening/escalation. Thin or missing
    on the language: zero mentions of `for_each`, `dynamic` blocks, `count.index`/
    `each.key`, provider `alias`, config-driven `import {}`/`removed {}`/`check {}`
    blocks, `precondition`/`postcondition`, `terraform test`, `templatefile`,
    `-replace`, ephemeral values, Terraform MCP server, HCP Terraform run tasks;
    `moved {}`, variable `validation`, `lifecycle`, `depends_on`, HCL functions,
    `terraform_remote_state`/`tfe_outputs`, and dynamic provider credentials get one to
    four passing mentions each.
  - Cert research (2026-11-24): Real, named, published certs exist. HashiCorp offers
    Terraform certifications "at three levels" (per its certifications overview page):
    **Foundation: Terraform Associate (004)**, 1 hr, multiple choice, online proctored,
    tests Terraform 1.12, $70.50, expires after 2 yrs. 8 domains: IaC concepts;
    Terraform fundamentals (providers, state); core workflow (init/validate/plan/apply/
    destroy/fmt); configuration (resource vs data, references, variables/outputs,
    complex types, expressions/functions, dependencies, custom conditions, sensitive
    data/Vault); modules (sourcing, variable scope, usage, versioning); state (local
    backend, locking, remote backend, drift); maintenance (import, inspect state with
    the CLI, verbose logging); HCP Terraform (runs, collaboration/governance,
    workspaces/projects, CLI integration). New vs 003: `depends_on`/
    `create_before_destroy`, custom conditions, ephemeral values/write-only arguments,
    projects.
    Sources (primary, vendor, verified via direct fetch): https://developer.hashicorp.com/certifications/terraform-associate
    and https://developer.hashicorp.com/terraform/tutorials/certification-004/associate-review-004
    **Mid tier: Terraform Infrastructure Engineer Professional (002)**, 90 min,
    multiple choice, tests Terraform 1.15, $200, expires after 2 yrs. 40 objectives in
    7 domains, no published weightings: scalable configuration design (incl. tracing
    `for_each`, predicting function output, advanced configs, providers, using the
    Terraform MCP server with AI coding agents); state & backend operations (remote
    state, drift, dependency chains before upgrades, upgrading Terraform across
    environments); lifecycle operations (plan/apply/import, multi-environment,
    troubleshooting, provider/module versions); CI/CD & automation (pipelines,
    deployment strategies, dynamic provider credentials, `.tfvars`/`auto.tfvars`
    precedence); security & governance (secrets, rotation, pipeline identities,
    policy rules, risky-change mitigation); modules & registry (when to refactor,
    module contract, registry, `terraform test` unit tests); HCP Terraform/Enterprise
    operations (usage/cost tracking, multi-env, workspace version upgrades, policy as
    code in CI/CD).
    Sources (primary, verified via direct fetch): https://developer.hashicorp.com/certifications/terraform-infrastructure-engineer-professional
    and https://developer.hashicorp.com/terraform/tutorials/certification-infra-professional/cert-pro-review
    **Top tier (target bar): Terraform Authoring & Operations Advanced**: lab-based
    scenarios plus multiple choice, 4 hrs, AWS or Azure version (same credential),
    $295 with a free retake, expires after 2 yrs, needs production experience. Its
    cert page still says it tests **Terraform 1.6**, older than the other two. 6
    domains: resource lifecycle (`init`/`plan`/`apply`/`destroy` and their options,
    state incl. import and drift); dynamic configuration (validation, data sources,
    HCL functions, meta-arguments, complex-typed variables/outputs, sensitive
    data/Vault); collaborative workflows (version constraints, remote state,
    automation, sharing data across configurations/workspaces); modules (create, use,
    refactor/version, refactor existing config into modules); providers (plugin
    architecture, aliasing/versioning/sourcing/upgrades, authentication,
    troubleshooting); HCP Terraform (run workflow, workspaces/access, provider
    credentials, policy as code; this domain is multiple choice only).
    Sources (primary, verified via direct fetch): https://developer.hashicorp.com/certifications/terraform-advanced
    and https://developer.hashicorp.com/terraform/tutorials/pro-cert/adv-review
    Overview: https://developer.hashicorp.com/certifications
    Rationale: Advanced is the highest-tier and hands-on bar, so it is the target.
    Because it pins Terraform 1.6, Phase B should also cover the newer Associate 004 /
    Professional 002 topics (custom conditions, ephemeral/write-only, `terraform test`,
    MCP server) so the KB doesn't freeze at 1.6.
  - Gap vs blueprint: the KB covers the operational side well (lifecycle CLI, remote
    state/locking, CLI state inspection, drift, TF_LOG troubleshooting, OIDC). The big
    gap is the authoring side, which carries the most weight in all three exams:
    meta-arguments (`for_each`, `dynamic` blocks, `lifecycle`, `depends_on`; `count =`
    appears in just one example),
    HCL functions and expressions, provider aliasing, variable validation and custom
    conditions, config-driven `import`/`moved`/`removed` refactoring, module authoring
    and refactoring config into modules, `terraform test`, sharing data across
    configurations (`terraform_remote_state`/`tfe_outputs`), HCP Terraform
    runs/run tasks/dynamic provider credentials/policy as code, ephemeral values, and
    the Terraform MCP server. Flagged for Phase B; it probably needs a new
    "language/authoring" subsection.
  - site_audit (2026-11-24): 70/70 clean (full run, ~14 min, no exceptions triggered).
    This run only edited this queue file.

### Backup
- [x] backup/products/commvault
  - Audit (2026-11-24): 27 pages, ~2,950 lines in the standard 5 sections plus a
    learning path. Content is CommCell-era and on-prem: CommServe/MediaAgent
    topology, storage policies (36 mentions), subclients, DDB health, CV_DIAG, ports,
    escalation. No exam-blueprint content yet.
  - Cert research (2026-11-24): Real, named certifications exist, but **Commvault
    publishes no exam objectives or blueprint**. The program was rebuilt in 2026 (blog
    dated 2026-05-11) into four "Commvault Cloud" tiers on Readiverse Academy:
    **Practitioner** ("foundational platform and resilience knowledge"; needs the
    Commvault Cloud Administrator - 2026 course and exam plus Cyber Resilience - 2026
    and one workload course), **Specialist** ("expanded operational and security
    depth"), **Professional** ("advanced recovery and workload expertise", including
    Cloud Rewind or Cleanroom Recovery coursework), and **Expert** ("full cloud
    engineering and resilience leadership": Cloud Engineer coursework, two Advanced
    Feature courses with assessments, Cloud Rewind, Cleanroom Recovery). Tiers are
    earned by coursework, hands-on labs and validated assessments. No question count,
    duration, passing score or validity is published. Expert launched around Sep 2026,
    and badges were still being issued in Nov 2026. "There is no direct progression"
    from the old tracks. The old Professional/Engineer/Expert certs (with Command
    Center and CommCell Console tracks) stay valid but reach end of life as their
    releases retire. "Commvault Certified Engineer - 2027" (launched 08 Oct 2026) is
    still in the catalog.
    Sources (verified via direct fetch): https://www.commvault.com/blogs/introducing-new-readiverse-courses-and-certification-programs
    https://community.commvault.com/readiverse-academy-60/new-readiverse-academy-certification-tiers-are-here-11844
    https://community.commvault.com/readiverse-academy-60/readiverse-academy-customer-course-catalog-10789
    Not readable: readiverse.commvault.com (JavaScript/login portal), and the
    commvault.com/download-pdf/40151 "data sheet" (a design file, no content).
  - **Fallback bar (no published blueprint):** use Commvault's own official
    curriculum. Target the **Commvault Cloud Expert** tier and the courses its tiers
    are built from in the customer catalog: Cloud Administrator - 2026, Cyber
    Resilience - 2026, Core Security, MediaAgent Advanced, Indexing Advanced, Working
    with Support, Cloud Rewind, Cleanroom Recovery, Threat Scan, Risk Analysis, Auto
    Recovery, workload courses (VMware, M365, Entra ID/AD, Kubernetes, SQL/Oracle,
    Salesforce, Clumio, cloud VMs) and Storage Accelerator.
  - Gap vs bar: the KB is built on the legacy CommCell/storage-policy model, while
    the 2026 curriculum is built on Command Center and plans. Content with zero
    coverage: cyber-resilience features (Threat Scan, Risk Analysis, Cleanroom
    Recovery, Cloud Rewind, Auto Recovery), SaaS workloads (M365, Salesforce,
    Clumio), Storage Accelerator and Arlie. Barely covered: Kubernetes (1 mention),
    Entra ID/AD, Oracle/SQL agents, KMS, immutability/air gap, multi-tenancy. Phase B
    should first reframe procedures from storage policies to plans, then add a
    "cyber resilience" subsection and per-workload protection pages. Recheck
    Readiverse (logged in) for real objectives before Phase B starts.
  - site_audit (2026-11-24): 70/70 clean (full run, no exceptions). This run only
    edited this queue file.
- [x] backup/products/netbackup
  - Audit (2026-11-25): 27 pages, ~4,160 lines in the standard 5 sections plus a
    learning path. It is strong on classic operations: three-tier topology, ports,
    MSDP (73 mentions), catalog backup/recovery, bpexpdate, VxUL logs, nbsu, error
    codes, DD Boost. It is branded Veritas throughout (0 mentions of Cohesity, which
    has owned NetBackup since Dec 2024). No exam-blueprint content yet.
  - Cert research (2026-11-25): A real, named, published cert exists: **Cohesity
    Certified Protection Professional - NetBackup, exam COH-284** (the URL slug still
    says vcs-284). 105 min, $200, 65% pass mark, valid 2 yrs, retake every 14 days,
    no prerequisites, proctored onsite or remote, 9 months' experience recommended.
    Recommended courses: NetBackup 11.0: Administration (5 days) and NetBackup 10.0:
    Advanced Administration (5 days). A sibling exam, **CCPP - NetBackup and NetBackup
    Appliances** (COH-285), is the superset. There is no Expert/Architect NetBackup
    tier. Cohesity's top tier is Security Specialist (CCSS), which covers Cohesity's
    own platform, not NetBackup.
    Domains (official prep guide 1000108-001-EN, dated 9-2025):
    **S1 Configure (31%)**: primary/media/client host properties incl. security
    certificates; disk, cloud storage and storage unit groups; backup policies and
    protection plans; synthetic backups, TIR, multiple data streams, checkpoint
    restart, disk staging, SLPs, AIR, Isolated Recovery Environment, Accelerator;
    dedup options (media-server and client-side dedup, optimized duplication, KMS,
    MSDP Cloud, WORM, Universal Shares, Snapshot Manager, storage servers); catalog
    backup config.
    **S2 Monitor and Maintain (36%)**: image management (verify, expire, import,
    manual duplicate); disk and cloud storage management; reports; job control
    (prioritize, cancel, suspend, resume, restart, retry); restores; security (RBAC,
    host ID certs); updates via VxUpdate; Anomaly and Malware Detection.
    **S3 Tune (10%)**: analyze, optimize and tune NetBackup.
    **S4 Troubleshoot (23%)**: status codes and job details; devices and media, plus
    primary/media/client connectivity; DR issues incl. catalog recovery.
    The experience list also covers appliances (CLISH, Appliance Web Console, AMS),
    NetBackup for VMware and Snapshot Manager. The sample questions show how deep it
    goes: exact paths (anomaly_detection folder), SLP defaults
    (SLP.MIN_SIZE_PER_REPLICATION_JOB), client-side dedup attribute combinations,
    stream math, status 96/2111, frozen tapes via bptm, default RBAC roles.
    Sources (primary, read in a real browser because cohesity.com returns 403 to
    plain fetches): https://www.cohesity.com/academy/certification/exam-vcs-284/
    https://www.cohesity.com/content/dam/cohesity/resource-assets/datasheets/ccpp-netbackup-certification-exam-preparation-guide-en.pdf
    https://www.cohesity.com/academy/certification/
    Target bar: COH-284 domains, plus the COH-285 appliance extras (CLISH, AMS).
  - Gap vs blueprint: the catalog, MSDP, logs and status-code basics are covered.
    Zero coverage: protection plans, synthetic backups, TIR, multiple data streams
    (and the stream/job math), checkpoint restart, disk staging, IRE, client-side
    dedup, optimized duplication, WORM/immutability, Universal Shares, Snapshot
    Manager, bpduplicate/manual duplication, VxUpdate, Anomaly Detection, CLISH, Smart
    Meter, deployment policies. Thin (1-3 mentions): host properties, SLPs (1!),
    storage unit groups, RBAC, malware scan, multiplexing, VMware transport modes,
    tuning (buffers), Accelerator, KMS, volume pools/scratch, tape daemons
    (bptm/vmd/ltid). Phase B should rebrand Veritas to Cohesity, and add a
    "policies and SLPs" deep-dive (S1 is the core), a job-control and image-management
    page, a security page (RBAC, certs, anomaly/malware, WORM, IRE), a tuning page and
    an appliances page.
  - site_audit (2026-11-25): 70/70 clean (full run, no exceptions). This run only
    edited this queue file.
- [x] backup/products/veeam
  - Audit (2026-11-25): 28 pages, ~3,360 lines in the standard 5 sections plus a
    learning path, release notes and FAQ. Pages say "Applies to: Veeam Backup &
    Replication 12.x" (1 mention of v13). It is strong on VBR VMware basics: deploy
    walkthrough (proxies, transport modes, repos, first job), SOBR/capacity tier,
    S3 Object Lock and the hardened Linux repo, SureBackup/virtual labs, Instant VM
    Recovery, CBT reset, logs and support bundle, escalation. No exam-blueprint
    content yet. The release-notes table has dates that look wrong (it lists 12.1 as
    2024-Q1 and 11.0 as 2021-Q2; 12.1 shipped Dec 2023 and v11 shipped Feb 2021).
    Re-verify those dates in Phase B.
  - Cert research (2026-11-25): A real, named, published cert exists: **Veeam
    Certified Engineer Plus (VMCE+) v13**. The exam spec says it "aligns to Veeam
    Data Platform 13 capabilities" and covers VBR, Veeam ONE and Veeam Recovery
    Orchestrator. Veeam's FAQ says the old VMCE (v12) and VMCA are retired. A
    community announcement says VMCE+ was released 2026-06-01. Format: 100
    multiple-choice items, all scored; 150 min (+30 min for non-native English
    speakers); scaled score 300-900 with a 724 pass mark; English (US) only; taken
    through Pearson Professional Assessments at a test center or online. Credentials
    do not expire. Retakes wait 24 h after the 1st fail and 14 days after attempts
    2-4, with a 12-month wait after attempts 5 and 9. You must first complete 3
    courses: VBR: Configure, Manage and Recover; Veeam Data Platform: Monitor,
    Manage, Analyze (Veeam ONE); and Veeam Data Platform: Scale, Automate, Secure
    (Recovery Orchestrator). The spec recommends 2+ years of hands-on experience.
    The next tier up is **Veeam Certified Security Expert (VMCSE)**, which needs
    VMCE+ plus the Enterprise Data Security course. The vendor page still says
    "coming soon" and one community thread claims a pass, so its status is
    unconfirmed and it is not the target here.
    Domains (official exam spec PDF, dated 5.20.2026; blueprint from a JTA by Alpine
    Testing Solutions):
    **Fundamentals, Strategy, and Design (14%)**: RPO/RTO, transport modes, ports,
    permission requirements; workload protection requirements; design to business
    requirements.
    **Deployment, Configuration, and Security (20%)**: hardened backup
    infrastructure; deploy components; initial security config; initial system
    config; secure, reliable backup infrastructure.
    **Data Protection and Maintenance (26%)**: VM backup and replication jobs;
    NAS/unstructured data and offsite copies; physical workloads, cloud machines,
    enterprise plug-ins; plan and maintain infrastructure; platform maintenance.
    **Recovery and Verification (15%)**: perform and validate restores; app-item
    restores with Veeam Explorer; SureBackup.
    **Analytics, Monitoring, and Observability (13%)**: monitor and resolve backup
    ops; environment health and remediation; reports; dashboards and alarms (Veeam
    ONE).
    **Orchestration and DR (10%)**: configure Recovery Orchestrator; recovery plans;
    Orchestrator reports; DataLabs verification.
    The weights in Veeam's own PDF add up to 98%, not 100%. That is copied exactly,
    not a typo here.
    Sources (primary, vendor): https://www.veeam.com/veeam_certified_engineer_plus_v13_exam_guide_ds.pdf
    https://www.veeam.com/vmce-certification.html
    https://www.veeam.com/support/training/vmce-training-faq.html
    Target bar: the VMCE+ v13 domains above.
  - Gap vs blueprint: The KB is pinned to 12.x, but the exam is v13. Phase B needs a
    v13 pass first (the Linux software appliance, what changed). Zero coverage:
    Veeam Recovery Orchestrator (1 passing mention), recovery plans, Orchestrator
    reports, NAS/unstructured backup (3 mentions), M365 and enterprise plug-ins
    (Oracle RMAN/SAP), backup chain formats (forever forward / reverse incremental /
    GFS, 1 mention), compact/defrag maintenance, Four-Eyes authorization, Secure
    Restore / malware detection (1 mention), the gateway server, and Cloud Connect.
    Thin: Veeam ONE dashboards (2) and reports, physical/agent workloads, cloud
    machines, Veeam Explorer (5), permissions (1), mount server (1), WAN
    accelerators (2), Archive Tier (1), CDP (3). Phase B should add a "backup
    methods and job settings" deep-dive (D3 is the biggest), a Veeam ONE
    monitoring and reporting page, a Recovery Orchestrator/DataLabs page, a
    NAS/agents/plug-ins page, and fold Four-Eyes, MFA, malware detection and Secure
    Restore into security.
  - site_audit (2026-11-25): 70/70 clean (full run, no exceptions). This run only
    edited this queue file.

### Cloud
- [x] cloud/aws
  - Audit (2026-11-25): 109 pages, ~17,600 lines (EVS sub-section excluded; it has its
    own queue item). Sections: architecture, compute, storage, networking, identity,
    security, governance, monitoring, backup, cost, deploy, operations, cli-reference,
    troubleshooting, plus a learning path, FAQ and release notes. Pages say "Applies to:
    AWS". It is strong on the infra-admin core: VPC/subnets/route tables/NAT/IGW/SGs/
    NACLs/endpoints/flow logs/Route 53/ELB, IAM (roles, policies, cross-account, access
    keys, Identity Center 7 pages, SCPs 12), KMS/Secrets Manager/ACM/GuardDuty/Security
    Hub/Inspector, S3 + lifecycle, EBS snapshots, and a deep cost section (Budgets,
    Cost Explorer, RIs, Savings Plans, tags, anomaly detection). There is no database
    sub-section and no application-integration sub-section. No exam-blueprint content.
  - Cert research (2026-11-25): AWS has a full cert ladder, so this section needs a
    chosen target. Target: **AWS Certified Solutions Architect - Associate (SAA-C03)**,
    AWS's canonical infra-design cert and the usual first associate exam. AWS has not
    announced a successor; the official guide on docs.aws.amazon.com is still SAA-C03.
    Format (official guide + cert page): 65 questions (50 scored + 15 unscored, not
    identified); multiple choice (1 of 4) and multiple response (2+ of 5+); 130 min;
    scaled score 100-1,000, 720 to pass, compensatory scoring, no guessing penalty;
    150 USD; valid 3 years; ~1 year hands-on AWS design experience recommended.
    Domains (official guide, "% of scored content"):
    **D1 Design Secure Architectures (30%)**: 1.1 secure access to AWS resources;
    1.2 secure workloads and applications; 1.3 data security controls.
    **D2 Design Resilient Architectures (26%)**: 2.1 scalable and loosely coupled
    architectures; 2.2 highly available and/or fault-tolerant architectures.
    **D3 Design High-Performing Architectures (24%)**: 3.1 storage; 3.2 elastic
    compute; 3.3 databases; 3.4 network architectures; 3.5 data ingestion and
    transformation.
    **D4 Design Cost-Optimized Architectures (20%)**: 4.1 storage; 4.2 compute;
    4.3 database; 4.4 network.
    The guide publishes a non-exhaustive in-scope service list (~130 services across
    analytics, app integration, compute, containers, database, migration, networking,
    security, storage, serverless, ML).
    Secondary target, noted for later: **AWS Certified CloudOps Engineer - Associate
    (SOA-C03)**, the renamed SysOps Administrator exam. Its domains (Monitoring/Logging/
    Remediation 22%, Reliability & BC 22%, Deployment/Provisioning/Automation 22%,
    Security & Compliance 16%, Networking & Content Delivery 18%) fit this KB's ops
    focus closely. It uses the same 50+15 question, 720-pass format. Phase B should
    cover SAA-C03 first; most SOA-C03 gaps are a subset of it plus CloudFormation/SSM
    automation depth.
    Sources (primary, vendor): https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html
    https://aws.amazon.com/certification/certified-solutions-architect-associate/
    https://docs.aws.amazon.com/aws-certification/latest/sysops-administrator-associate-03/sysops-administrator-associate-03.html
    Target bar: the SAA-C03 domains above.
  - Gap vs blueprint (pages mentioning each term, out of 109): Zero coverage: Step
    Functions, Global Accelerator, Cognito, Shield, CloudHSM, Storage Gateway,
    DataSync, Snow Family, DMS, Athena, Redshift, Spot Instances, placement groups,
    pilot light / warm standby DR strategies, Compute Optimizer. Thin: Well-Architected
    (1), RPO/RTO (1), SQS (2), SNS (3), EventBridge (3), API Gateway (1), Kinesis (3),
    ElastiCache (1), Aurora (4), DynamoDB (7), read replicas (2), Multi-AZ (5),
    CloudFront (5), WAF (2), PrivateLink (1), Site-to-Site VPN (2), Direct Connect (4),
    Auto Scaling (6), Fargate (2), FSx (4), Glacier (4), Macie (1), Cost and Usage
    Report (1). D1 is mostly covered; D2-D4 are the big gaps because the KB is written
    for operating existing infra, not choosing between services. Phase B should add a
    databases sub-section (RDS/Aurora/DynamoDB/ElastiCache, Multi-AZ vs read replicas),
    an application-integration page (SQS/SNS/EventBridge/Step Functions/API Gateway/
    Kinesis), a resilience & DR-strategies page (backup-restore -> pilot light -> warm
    standby -> multi-site, RPO/RTO, Route 53 failover, Global Accelerator), EC2
    purchasing/placement (Spot, placement groups, Auto Scaling policies), edge security
    (CloudFront, WAF, Shield), hybrid storage/migration (Storage Gateway, DataSync, Snow,
    DMS, Transfer Family), a storage-class/cost decision page, and a Well-Architected
    framing on the learning path.
  - site_audit (2026-11-25): 70/70 clean (full run). This item only edited this queue file.
- [x] cloud/aws/evs
  - Audit (2026-11-25): 27 pages, ~8,580 lines: architecture (how-it-works, design
    standards, integrations, ports), deploy, operations (procedures, health checks,
    backup-restore, install-upgrade, CLI, scripts, FAQ), security (4 pages),
    troubleshooting (5 pages), learning path, release notes. "Applies to" is written
    5 different ways (normalise in Phase B). The whole section is written for VCF
    5.2.1 on i4i.metal (EVS's GA state). Strong on HCX migration (18 pages), Direct
    Connect/Transit Gateway connectivity (12), NSX/vSAN basics, SDDC Manager.
    **Accuracy bugs found (fix in Phase B):** `operations/install-upgrade.md:290-292`
    lists VCF 5.1, 5.0 and 4.5 as EVS versions; EVS never supported them (GA was
    5.2.1). `troubleshooting/escalation.md:122-125` and `operations/cli-reference.md:
    276-278` show EVS hosts as m5.2xlarge/r5.2xlarge; EVS hosts are bare-metal only.
  - Product state (AWS What's New, verified 2026-11-25): GA 2025-08-05 with VCF 5.2.1
    on i4i.metal in 6 regions, "license portability entitlement" (bring your own VCF
    subscription), on-demand/1-yr/3-yr. 2026-01: VCF and ESX version selection (5.2.2
    added). 2026-07-06: VCF 9.0 and 9.1 supported in all EVS regions; the customer has
    "complete control of the installation, operations, and management", with a
    Solutions-for-EVS GitHub repo. 2026-11-17: r7i.metal-24xl/-48xl for VCF 9.x; these
    have no local NVMe, so EVS added VCF external principal storage (FSx for NetApp
    ONTAP); the EVS Deployment Orchestrator (EDO) automates end-to-end VCF 9.x deploy.
    KB coverage of all of this: zero (no VCF 9, r7i, EDO, licensing portability).
  - Cert research (2026-11-25): **No AWS or Broadcom certification exists for EVS
    itself** (searched AWS What's New, the EVS product page and AWS T&C; nothing found).
    EVS = AWS infrastructure + customer-operated VCF, so the expert bar is the VCF exam.
    Target: **VMware Cloud Foundation 9.0 Administrator (2V0-17.25)**, credential
    **VCP-VCF Administrator**. Format (official Broadcom exam guide, Nov 2026, read in
    full): 60 items, scaled, pass 300, 135-min appointment, proctored via Pearson VUE.
    Recommended courses: VCF: Build, Manage, and Secure; VCF: Automation and Operations.
    MQC: 1 yr IT + 6 months VCF, foundational Kubernetes, DNS/NTP/certs. Sections 1, 3
    and 5 have NO testable objectives; no weightings published. Testable objectives:
    **2.1** Modern private cloud vision; **2.2** compute (vCenter/ESX deploy, clusters,
    VMs); **2.3** storage (vSAN ESA vs OSA, deploy, storage policies, resilience, space
    efficiency); **2.4** networking (VCF networking components, fabrics, connectivity
    and routing, services); **2.5** vSphere Supervisor / VKS. **4.1** deploy and
    configure (deployment models, VCF Network Gateway, workload domains, WLD storage,
    Supervisor); **4.2** manage (Fleet Management, Identity/RBAC, license, certificate,
    password management, vCenter import, lifecycle); **4.3** operations (VCF Operations
    views/reports/dashboards/alerts/policies, logs, Health and Diagnostics, network and
    storage operations, compliance, drift); **4.4** VCF Automation (regions, multi-org
    tenancy, provider networking, content library, org governance, extensibility,
    Supervisor services).
    Sources: https://docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide
    https://aws.amazon.com/about-aws/whats-new/2025/08/aws-general-availability-amazon-elastic-evs
    https://aws.amazon.com/about-aws/whats-new/2026/07/amazon-evs-vcf9/
    https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-evs-r7i-agent-skill-support/
    Target bar: 2V0-17.25 objectives, plus the AWS-side networking/connectivity
    knowledge from SAA-C03 D1/D3 (see cloud/aws above).
  - Gap vs blueprint: The exam body overlaps almost entirely with
    `virtualization/vmware/products/vmware-cloud-foundation` (its own queue item, same
    target). Phase B for EVS should NOT duplicate that; it should (1) do a VCF 9 pass on
    the EVS pages (versions, r7i + FSx ONTAP external storage, EDO, who installs what,
    licensing portability) and fix the 3 accuracy bugs above; (2) cover the EVS-specific
    delta: VPC/VLAN-subnet underlay, Route Server, host/instance sizing, AWS-side
    shared responsibility; (3) link each 2V0-17.25 objective to the VCF section's
    pages. Zero EVS coverage today of VCF Operations, Fleet Management, VCF Automation,
    Identity Broker; 1 page mentions Supervisor/Kubernetes.
  - site_audit (2026-11-25): 70/70 clean (same full run as cloud/aws; docs/ unchanged by
    either item). The 3 accuracy bugs are content errors for Phase B, not audit-detectable
    structure bugs.
- [x] cloud/azure
  - Audit (2026-11-25): 125 pages, ~37,200 lines (the biggest cloud section): architecture,
    compute, storage, networking, identity, governance, security, monitoring, backup-dr,
    cost, deploy, operations, cli-reference, troubleshooting, learning path. "Applies to"
    is written 5 ways (119 say just "Azure"). Strong on RBAC (63 pages), Entra ID (37),
    storage accounts (43), NSGs (32), Key Vault (32), Azure Monitor/Log Analytics (28/27),
    Recovery Services/Backup vaults (23), AKS (23), App Service (22), ExpressRoute (17),
    management groups (17), Azure Policy/Private Endpoint/Load Balancer (15 each). No
    exam-blueprint content.
  - Cert research (2026-11-25): Microsoft has a full role-based ladder, so this section
    needs a chosen target. Target: **Exam AZ-104: Microsoft Azure Administrator**, which
    earns **Microsoft Certified: Azure Administrator Associate**. It matches this KB's
    implement/manage/monitor focus. Format (Microsoft Learn, verified via the official
    study guide and exam-duration pages): pass 700 (scale to 1,000); associate role-based
    exams are 100 min (120 min seat), or 120/140 min if labs are included, and Microsoft
    does not say which exams have labs; "most exams typically contain between 40-60
    questions"; certification renews every 12 months via a free online assessment. Price
    varies by country (not verified here). Skills measured as of **April 17, 2026**
    (current version; the change log shows only minor edits from the prior version):
    **Manage Azure identities and governance (20-25%)**: Entra users and groups (licenses,
    external users, SSPR); access to Azure resources (built-in roles, scopes, interpreting
    assignments); subscriptions and governance (Azure Policy, resource locks, tags,
    resource groups, subscriptions, cost alerts/budgets/Advisor, management groups).
    **Implement and manage storage (15-20%)**: storage access (firewalls and VNets, SAS,
    stored access policies, access keys, identity-based access for Azure Files); storage
    accounts (redundancy, object replication, encryption, Storage Explorer and AzCopy);
    Azure Files and Blob (file shares, containers, tiers, soft delete, Files snapshots,
    lifecycle management, versioning).
    **Deploy and manage Azure compute resources (20-25%)**: ARM/Bicep (interpret, modify,
    deploy, export, convert); VMs (encryption at host, move across RG/sub/region, sizes,
    disks, zones and availability sets, VM Scale Sets); containers (ACR, ACI, Container
    Apps, sizing and scaling); App Service (plans, scaling, TLS/certs, custom DNS, backup,
    networking, deployment slots).
    **Implement and manage virtual networking (15-20%)**: VNets/subnets, peering, public
    IPs, UDRs, troubleshoot connectivity; NSGs and ASGs, effective security rules, Bastion,
    service endpoints, private endpoints; Azure DNS, internal/public load balancer,
    troubleshoot load balancing.
    **Monitor and maintain Azure resources (10-15%)**: metrics, log settings, log queries,
    alert rules/action groups/alert processing rules, Monitor Insights, Network Watcher
    and Connection Monitor; Recovery Services vault, Backup vault, backup policies,
    backup/restore, Site Recovery config and failover, backup reports and alerts.
    Next tier up, for later: AZ-305 (Azure Solutions Architect Expert), which requires
    AZ-104.
    Sources (primary, vendor): https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-104
    https://learn.microsoft.com/en-us/credentials/certifications/azure-administrator/
    https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience
    Target bar: the AZ-104 skills measured above.
  - Gap vs blueprint (pages mentioning each term, out of 125): Zero coverage: AzCopy,
    Storage Explorer, object replication, stored access policies, encryption at host,
    App Service deployment slots, Container Apps. Thin: ARM/Bicep (4; the whole ARM/Bicep
    skill group is a real gap: interpret/modify/export/convert), external users/B2B (2),
    Entra licensing (2), SAS (6), storage firewalls (2), Azure Files (9), availability
    sets/zones (7 each), ACI (2), application security groups (1), Bastion (2),
    Connection Monitor (1), alert processing rules (1), Monitor Insights (3), effective
    rules/routes (5), UDRs (7). Phase B should add an ARM/Bicep page (read, modify,
    deploy, export, decompile), a storage data-tools and data-protection page (AzCopy,
    Storage Explorer, SAS vs stored access policy, object replication, versioning, soft
    delete), a containers page (ACR/ACI/Container Apps), App Service slots/TLS/custom
    domains, VM placement and moves (zones vs sets, encryption at host, move RG/sub/
    region), and fill Bastion/ASG/Connection Monitor/alert processing rules into the
    existing networking and monitoring pages.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered cloud/azure and
    compute/linux since neither touched docs/). This item only edited this queue file.

### Compute
- [x] compute/linux
  - Audit (2026-11-25): 34 pages, ~12,900 lines (mysql/ and postgresql/ sub-sections
    excluded; they have their own queue items): architecture, deploy, operations,
    security, troubleshooting, directory-integration, learning path. Written
    distro-neutral: "RHEL / Ubuntu LTS" (15 pages), "RHEL 8.x/9.x, Ubuntu 22.04/24.04"
    (6). **No page mentions RHEL 10.** Strong on systemd (31), dnf/yum (26), sudo (25),
    kernel (25), journalctl (19), SELinux concepts (16). Operationally focused; no
    exam-blueprint content.
  - Cert research (2026-11-25): Target: **Red Hat Certified System Administrator (RHCSA),
    exam EX200**, the standard vendor Linux admin cert. Per the official exam page
    (redhat.com, fetched 2026-11-25): "based on Red Hat Enterprise Linux 10";
    performance-based (hands-on tasks on live systems; configs "must persist after reboot
    without intervention"); no internet; product docs available. Prep: RH124 + RH134, or
    RH199 Rapid Track. Next step up: RHCE (EX294, Ansible; see automation/ansible).
    Duration, passing score and price are not on the exam page (not verified here). Red
    Hat's FAQ says the May 2026 framework changes did not change exam content,
    objectives, price or proctoring. A community thread says the RHEL 9 vs 10 version is
    chosen at scheduling (unofficial).
    Objectives (10 groups, 70 bullets, official page, paraphrased): **(1) essential
    tools** (shell syntax, redirection, grep/regex, SSH, switching users, tar/gzip/bzip2,
    editing files, file ops, hard/soft links, ugo/rwx, man/info/usr-share-doc);
    **(2) software** (RPM repos and packages, **Flatpak** repos and packages);
    **(3) simple shell scripts** (if/test/[], loops, $1.., command output);
    **(4) operate running systems** (boot/reboot/shutdown, boot into targets, interrupt
    boot to gain access, find and kill heavy processes, scheduling priority, **tuning
    profiles**, logs and journals, persistent journal, network services, secure file
    transfer); **(5) local storage** (GPT partitions, PVs/VGs/LVs, mount by UUID/label,
    non-destructive add of partitions/LVs/swap); **(6) file systems** (VFAT/ext4/XFS,
    NFS, autofs, extend LVs, fix permission problems); **(7) deploy/maintain** (at, cron,
    systemd timers, services at boot, default target, time client, packages from CDN/
    remote repo/local file, bootloader); **(8) networking** (IPv4/IPv6, hostname
    resolution, services at boot, firewalld); **(9) users and groups** (users, password
    aging, groups, privileged access); **(10) security** (firewalld, default
    permissions/umask, SSH keys, SELinux modes, contexts, restore contexts, port labels,
    booleans). Note: containers/podman are not in the RHEL 10 objectives.
    Secondary, distro-neutral, noted for the Ubuntu side: **LFCS** (Linux Foundation):
    online proctored performance-based, 2 h, valid 2 yrs, $445; domains Operations
    Deployment 25%, Networking 25%, Storage 20%, Essential Commands 20%, Users and
    Groups 10%; no distro named.
    Sources: https://www.redhat.com/en/services/training/ex200-red-hat-certified-system-administrator-rhcsa-exam
    https://www.redhat.com/en/services/training-and-certification/faq
    https://training.linuxfoundation.org/certification/linux-foundation-certified-sysadmin-lfcs/
    Target bar: the EX200 (RHEL 10) objectives above.
  - Gap vs blueprint (pages mentioning each term, out of 34): Zero coverage: RHEL 10,
    Flatpak, tuned/tuning profiles, `at` scheduling, VFAT, ACLs (setfacl), SELinux port
    labels, VDO (no longer in objectives, fine). Thin: systemd timers (1), autofs (1),
    semanage/restorecon (1), SELinux booleans (1), shell scripting (1 page with a bash
    script tutorial angle), podman (1, not needed), GPT partitioning (2), umask (2),
    IPv6 (2), man/usr-share-doc (2), NFS client (6), firewalld (9), nmcli (7). Phase B
    should do a RHEL 10 pass first, then add: shell scripting fundamentals, a storage
    lab page (GPT -> PV/VG/LV -> fs -> fstab by UUID -> extend -> swap), SELinux
    hands-on (contexts, restorecon, semanage port, booleans), scheduling (at/cron/
    timers), boot targets and root password recovery, software (dnf repos + Flatpak),
    tuned, and an exam-style "persist across reboot" checklist on each task page.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered cloud/azure and
    compute/linux since neither touched docs/). This item only edited this queue file.
- [x] compute/linux/mysql
  - Audit (2026-11-25): 27 pages, ~4,160 lines: architecture, deploy, operations,
    security, troubleshooting, learning path, release notes. Mostly written for "MySQL
    8.0" (20 mentions) with MariaDB 10.x folded in (6 pages); "Applies to" is written 7
    ways (15 say just "RHEL / Ubuntu LTS"). Only 1 mention of 8.4 LTS. Strong-ish on
    InnoDB (19), replication (17), binlog (12), users/GRANT (11), TLS (11), upgrades
    (11), slow query log and Performance Schema (9 each). No exam-blueprint content.
  - Cert research (2026-11-25): **The old target is gone.** Exam 1Z0-908 (MySQL 8.0
    Database Administrator, OCP) retired 2026-11-16; its MyLearn page now returns "We
    couldn't find the exam ... may already be retired" (checked in a rendered browser,
    2026-11-25). Current target: **Exam 1Z0-918: MySQL Database Administration
    Professional** (Oracle MyLearn page, rendered and read 2026-11-25): proctored online,
    multiple choice, 120 min, 70 questions, passing score 60 (percent, by Oracle's usual
    convention; the page shows just "60"). The page does not name a MySQL version or a
    formal credential title and gives no domain weights; price not shown (Oracle Exam
    Subscription is ~$245 per a secondary source, unverified). Audience: DBAs, sysadmins,
    DB engineers, support and ops. Exam topics (verbatim headings, official page):
    **(1) Understanding MySQL Architecture, Storage, and InnoDB Fundamentals**:
    architecture, connectivity and storage fundamentals; InnoDB storage structures and
    memory usage.
    **(2) Managing MySQL Server Installation, Startup, Configuration, Upgrade, and
    Multiple Server Instances**: install/initialize/maintain; runtime behavior and
    multiple instances.
    **(3) Administering MySQL Security, Authentication, Authorization, Encryption, and
    Firewall Controls**: identities, authentication and access control; secure server,
    host and connection environments; advanced data protection and threat prevention.
    **(4) Monitoring MySQL Activity, Analysing Operations, and Maintaining Stability**:
    monitor, audit and analyze activity; performance, capacity and stability.
    **(5) Optimizing MySQL Queries Through Analysis, Indexing, and Statistics**: query
    processing analysis; index design and index statistics.
    **(6) Managing MySQL Backup and Recovery Methods, Tools, and Strategies**: plan and
    evaluate backup strategy; implement backup and recovery with the right tools.
    **(7) Managing MySQL High Availability Using Replication, Monitoring, InnoDB
    Cluster, and Recovery**: configure/manage/monitor replication; replication and HA
    concepts; implement and recover InnoDB Cluster.
    Other current MySQL exams (secondary source only, not targets): 1Z0-909 developer,
    1Z0-922 Implementation Associate.
    Sources: https://mylearn.oracle.com/ou/exam/mysql-database-administration-professional-1z0-918/51871/164064/275183
    (client-side rendered: WebFetch returns an empty shell; use a real browser)
    https://mylearn.oracle.com/ou/exam/mysql-80-database-administrator-1z0-908/51871/110678/170386 (now "not found")
    Lead only: https://dailydebian.com/blogs/it-certification-news/mysql-certification-2026-1z0-908-1z0-918-1z0-909
    Target bar: the 1Z0-918 topics above, on MySQL 8.4 LTS (Oracle names no version;
    8.4 is the current LTS, so Phase B should verify against 8.4 docs).
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: multiple
    server instances, MySQL Enterprise Firewall, histograms/ANALYZE TABLE (index
    statistics), EXPLAIN ANALYZE/optimizer trace, data masking, connection control,
    InnoDB ClusterSet, SET PERSIST, data dictionary. Thin: redo/undo logs (3 each),
    InnoDB Cluster (3), MySQL Router/Shell (3 each), Group Replication (4), roles (4),
    sys schema (4), audit (4; Enterprise Audit 2), EXPLAIN (5), GTID (5), keyring/TDE
    (1), clone plugin (1), MySQL Enterprise Backup (2), partitioning (1). Phase B
    should: pick 8.4 LTS as the baseline and split MariaDB out (it diverges on
    auth, replication and clustering); add an InnoDB internals page (buffer pool, redo/
    undo, doublewrite, tablespaces); a query-optimization page (EXPLAIN/EXPLAIN ANALYZE,
    index design, histograms); an Enterprise security page (Firewall, Audit, TDE/
    keyring, masking, connection control, password validation); an InnoDB Cluster /
    ClusterSet / Router / Shell lab; a backup-strategy page (mysqldump vs MEB vs clone
    vs snapshots, PITR with binlogs); multiple-instance operation.
  - site_audit (2026-11-25): 70/70 clean (full run). This item only edited this queue file.
- [x] compute/linux/postgresql
  - Audit (2026-11-25): 27 pages, ~3,880 lines: architecture, deploy, operations,
    security, troubleshooting, learning path, release notes. Versions are mostly 14-16
    (PostgreSQL 15 x16, 14 x9, 16 x6, 17 x2; **no PostgreSQL 18**); "Applies to" written
    6 ways. Reasonable on pg_hba (15 pages), psql (15), WAL (14), postgresql.conf (13),
    autovacuum and pg_stat_activity (10 each). No exam-blueprint content.
  - Cert research (2026-11-25): The PostgreSQL project has no official certification.
    The vendor certs for community PostgreSQL are EDB's. Per the EDB Certification
    Exams Catalog (rendered and read 2026-11-25): **EDB Essentials for PostgreSQL**
    ("fundamental knowledge to maintain and manage a PostgreSQL server and related
    applications in a production environment"), versions **v18**, v16, v14; and **EDB
    Advanced for PostgreSQL** ("advanced responsibilities for maintaining and managing
    PostgreSQL servers"), v18, v16. Also listed, not targets: EDB Postgres AI Database
    Essentials/Advanced (EPAS, Oracle-compatible; v18/17/15), HA Essentials v6,
    WarehousePG v7, CloudNativePG v1.25. **Format and objectives are not public**: the
    catalog gives none, and exam detail pages are inside EDB's LMS behind an account
    login (training.enterprisedb.com redirects to EDB login). Third-party figures (60-80
    questions, 90 min, 70%) describe other/older exams and are NOT used here.
    Target: **EDB Essentials for PostgreSQL v18**, with EDB Advanced for PostgreSQL v18
    as the expert bar. Since the official objectives are login-gated, the published
    standard used as the blueprint is the **PostgreSQL 18 manual, Part III "Server
    Administration"** (chapters, verified at postgresql.org/docs/18/admin.html):
    16 Installation from Binaries; 17 Installation from Source; 18 Server Setup and
    Operation; 19 Server Configuration; 20 Client Authentication; 21 Database Roles;
    22 Managing Databases; 23 Localization; 24 Routine Database Maintenance Tasks;
    25 Backup and Restore; 26 High Availability, Load Balancing, and Replication;
    27 Monitoring Database Activity; 28 Reliability and the WAL; 29 Logical
    Replication; 30 JIT (31 Regression Tests: out of scope for admins).
    Sources: https://www.enterprisedb.com/training/certification-exams
    https://www.postgresql.org/docs/18/admin.html
    Target bar: PG 18 Part III chapters 16-30 (+ ops tooling the KB already uses:
    Patroni, pgBackRest, PgBouncer). If the user has an EDB account, the real exam
    objectives can replace this in Phase B.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: PostgreSQL
    18 (and its new features), SCRAM auth, localization/collations, JIT. Thin: EXPLAIN
    (3), MVCC (3), pg_stat_statements (3), row-level security (1), initdb/pg_ctl (4
    each), pg_upgrade (4), Patroni (4), work_mem (4), streaming/logical replication and
    replication slots (5 each), tablespaces and partitioning (5 each), roles/GRANT (6),
    checkpoint (6). Phase B should: do a PG 18 pass and drop pre-14 references; add a
    roles and privileges page (role attributes, GRANT/default privileges, RLS, SCRAM,
    pg_hba method order); an MVCC/VACUUM internals page (xmin/xmax, wraparound,
    freezing, autovacuum tuning); a query-tuning page (EXPLAIN ANALYZE, index types,
    pg_stat_statements); a replication lab (physical streaming + slots, logical
    publication/subscription, failover with Patroni); a backup lab (pg_dump/restore vs
    pg_basebackup vs pgBackRest, PITR with WAL archiving); an upgrade page (pg_upgrade,
    logical-replication upgrades).
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered the 12 items done
    this evening from postgresql to mds, since none touched docs/). Queue file only.
- [x] compute/windows-server
  - Audit (2026-11-25): 28 pages, ~6,080 lines (active-directory/ and sql-server/
    excluded; they have their own queue items): architecture, deploy, operations,
    security, troubleshooting, learning path, release notes. 23 pages say "Windows Server
    2019 / 2022"; **Windows Server 2025 appears once**. Strong on event logs and Windows
    Update/WSUS (16 each), DNS (15), SMB (10), Windows Firewall and Kerberos (8 each).
    Operations/troubleshooting focused; no exam-blueprint content.
  - Cert research (2026-11-25): **The old target is gone.** AZ-800 (Administering
    Windows Server Hybrid Core Infrastructure) was retired 2026-09-30 per its own study
    guide banner on Microsoft Learn; third-party coverage says AZ-801 retired the same
    day and both were replaced by one exam. Microsoft Learn confirms the successor: the
    credential page is now **Microsoft Certified: Windows Server Administrator
    Associate** (renamed; "Hybrid" dropped; last updated 01/21/2026) and its practice
    assessment link is aka.ms/AZ802-PA. Target: **Exam AZ-802: Administering Windows
    Server** (official study guide, fetched 2026-11-25). Pass 700; associate exams are
    100 min (120 with labs); renews yearly via free assessment. No product version is
    named; Windows Server 2025 is current (OSConfig, SMB over QUIC, hotpatch-era
    features in the outline imply it).
    Skills at a glance: **AD DS 20-25%** (DCs on-prem and in Azure, RODCs and RODC
    account security, FSMO; trusts, sites, replication; users/groups/service accounts;
    Group Policy and preferences). **Hybrid management 10-15%** (Windows Admin Center
    on-prem and in Azure portal; PowerShell remoting with double-hop and JEA; SSH; RDP;
    Azure Arc servers, Arc device configuration, VM extensions on non-Azure machines,
    Azure Update Manager, Automation runbooks). **VMs 10-15%** (Hyper-V: enhanced
    session, PowerShell Direct/SSH Direct, nested virtualization, memory, integration
    services, device assignment, GPU partitioning, checkpoints, HA, VHDs, network
    adapter, NIC teaming, virtual switch, **Hyper-V Replica**; Azure VMs: storage,
    resize/VMSS, sets/zones, JIT and Bastion, networking). **Networking 10-15%** (AD-
    integrated DNS, zones/records, forwarding/conditional forwarding, hybrid name
    resolution, DNS policies, DNSSEC; DHCP role, scopes, reservations, DHCP HA, IP
    troubleshooting). **Storage and file services 15-20%** (Azure Files, File Sync,
    DFS -> File Sync and share -> Azure Files migration; share access, FSRM, DFS, SMB
    over QUIC, SMB settings; disks/volumes, Storage Spaces, **Storage Spaces Direct**,
    Storage Replica, dedup, SMB Direct, Storage QoS, NTFS/ReFS, iSCSI, BitLocker and
    encrypted-volume recovery). **Secure Windows Server 10-15%** (NEW vs AZ-800: exploit
    protection, App Control for Windows, Credential Guard, SmartScreen, GPO hardening,
    OSConfig baselines, Windows LAPS, Defender for Servers, Windows Firewall/IPsec rules;
    AD DS: password policies, Entra Password Protection, Protected Users, DC hardening,
    delegation, auth protocols). **Monitor and troubleshoot 15-20%** (NEW: PerfMon, data
    collector sets, WAC alerts, System Insights, event logs, Azure Monitor DCRs, alerts,
    VM Insights; troubleshoot connectivity, name resolution, Windows Update, time
    service, performance, VM/Arc extensions, disk encryption, storage; AD Recycle Bin,
    DSRM, SYSVOL recovery, AD replication, Kerberos, secure channel).
    Dropped vs AZ-800: containers, guarded fabric/shielded VMs, IPAM, Remote Access/
    NPS/WAP/Azure Relay/Entra App Proxy, Entra Connect/Cloud Sync/Domain Services.
    Sources (primary, vendor): https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-802
    https://learn.microsoft.com/en-us/credentials/certifications/windows-server-hybrid-administrator/ (old URL; page now titled Windows Server Administrator Associate)
    https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-800 (retirement banner)
    Target bar: the AZ-802 skills above. AD DS (20-25%) and "Secure AD DS" /
    "Troubleshoot AD" overlap compute/windows-server/active-directory; that item should
    reuse AZ-802 for its AD objectives and the two sections should cross-link.
  - Gap vs blueprint (pages mentioning each term, out of 28): Zero coverage: Azure
    Automation runbooks, nested virtualization, PowerShell Direct, GPU partitioning,
    Hyper-V checkpoints, Hyper-V Replica, NIC teaming/SET, DNSSEC, DNS policies, DHCP
    failover, Azure File Sync, FSRM, SMB over QUIC, Storage Replica, Data
    Deduplication, ReFS, Defender for Servers, System Insights, VM Insights/DCRs,
    Failover Clustering. Thin: Windows Server 2025 (1), Windows Admin Center (2), JEA
    (1), double-hop (1), Azure Arc (1), Update Manager (1), DHCP (1), DFS (1), App
    Control (1), Storage Spaces Direct (2), data collector sets (2), Hyper-V (5).
    Phase B: do a Windows Server 2025 pass; add a Hyper-V section (VM config, replica,
    HA/clustering, networking/SET); a file and storage services section (FSRM, DFS,
    SMB over QUIC, Storage Spaces/S2D, Storage Replica, dedup, ReFS, Azure File Sync);
    a DNS/DHCP page (policies, DNSSEC, DHCP failover); a hybrid management page (WAC,
    remoting/JEA/double-hop, Arc, Update Manager, runbooks); a monitoring page (PerfMon/
    DCS, System Insights, Azure Monitor DCRs, VM Insights); expand security into the
    AZ-802 OS-hardening list.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered the 12 items done
    this evening from postgresql to mds, since none touched docs/). Queue file only.
- [x] compute/windows-server/active-directory
  - Audit (2026-11-25): 27 pages, ~4,700 lines: the standard 5 sections, learning path,
    release notes. All pages say "Windows Server 2019 / 2022" (written 4 ways); Windows
    Server 2025 appears once (no AD 2025 functional level, dMSA, 32k pages, etc.). This
    is a solid operational section: Kerberos (19), GPO (17), repadmin (15), FSMO (14),
    sites (13), dcdiag/delegation/SYSVOL-authoritative restore (12 each), DFSR (11),
    schema (10), LDAPS/signing and secure channel (9 each). No exam-blueprint content.
  - Cert research (2026-11-25): There is no AD-only certification. On-prem AD DS is
    examined inside **AZ-802: Administering Windows Server** (full research under
    compute/windows-server above; AZ-800/801 retired 2026-09-30). Target: the AD-related
    AZ-802 objectives: **Deploy and manage AD DS (20-25%)**: DCs on-prem and in Azure,
    RODCs and RODC account security, FSMO manage/troubleshoot; trusts, sites,
    replication; users/groups incl. multi-domain/forest, service accounts; Group Policy
    and preferences. **Secure AD DS** (part of 10-15%): password policies, Entra
    Password Protection for AD DS, Protected Users, DC hardening and access restriction,
    user-account and built-in admin group security options, AD delegation, auth
    protocols and methods. **Troubleshoot AD** (part of 15-20%): AD Recycle Bin, DSRM
    database recovery, SYSVOL recovery, AD replication, on-prem AD, Kerberos and auth,
    secure channel and computer account trust. Plus DNS integrated with AD DS (networking
    domain).
    Hybrid identity (Entra Connect Sync, Cloud Sync, PHS/PTA, seamless SSO, Connect
    Health) was dropped from the Windows Server exam and now lives in **SC-300:
    Microsoft Identity and Access Administrator** (skills measured as of 2026-10-28,
    verified on Microsoft Learn); use SC-300's hybrid-identity group as the bar for any
    AD-to-Entra content here.
    Sources: https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-802
    https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/sc-300
    Target bar: the AZ-802 AD objectives above (+ SC-300 hybrid identity subsection).
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: Password
    Replication Policy (RODC account security), selective authentication/SID filtering,
    gMSA/dMSA service accounts, Group Policy Preferences, Entra Password Protection,
    Kerberos constrained/resource-based delegation. Thin: Windows Server 2025 (1),
    Entra Connect/Cloud Sync (1), RODC (2), DSRM (2), site links/bridgeheads (2), WMI
    filters/loopback (2), DCs in Azure (3), AdminSDHolder (5), trusts (6), Recycle Bin
    (6), NTLM (6), tiered admin model/PAW (6), Protected Users (6). Phase B: Server
    2025 AD pass (2025 DFL/FFL, dMSA, LDAP/Kerberos changes); add an RODC page (PRP,
    credential caching, admin role separation); a service accounts page (gMSA, dMSA,
    sMSA); a trusts page (types, selective auth, SID filtering, quarantine); GP
    Preferences + filtering; DC-in-Azure design; a hybrid identity page aligned to
    SC-300 (Connect Sync vs Cloud Sync, PHS/PTA/SSO); expand the recovery page into a
    lab (Recycle Bin, DSRM, authoritative/non-authoritative SYSVOL restore).
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered the 12 items done
    this evening from postgresql to mds, since none touched docs/). Queue file only.
- [x] compute/windows-server/sql-server
  - Audit (2026-11-25): 27 pages, 3,295 lines; 6 subdirs (architecture 5, deploy 1,
    learning-path 1, operations 8, security 5, troubleshooting 5) + index.md and
    release-notes.md. All 27 pages carry an "Applies to:" line, but 15 of them say
    "Windows Server 2019 / 2022" (the OS, not SQL); 10 say SQL Server 2019 / 2022; 2 say
    "Windows Server 2022 · SQL Server". Version mentions: SQL Server 2019 x12, 2022 x7,
    2016 x2; SQL Server 2025 x0. Strengths: DMVs (sys.dm_*, 15 pages), SQL Server Agent/msdb
    (9), blocking (9), tempdb (9), Always On availability groups (8), Query Store (6),
    index maintenance (5), MAXDOP/max server memory (5), patching/CUs (5), TDE (4), log
    shipping (4), dbatools/SqlServer module (4). The longest pages are diagnostics (362
    lines), health-checks (360) and escalation (338). The exam/certif matches (4 pages)
    are about TLS/TDE certificates, not exams. No exam-blueprint content.
  - Cert research (2026-11-25): Target exam: DP-300 "Administering Microsoft Azure SQL
    Solutions", which leads to Microsoft Certified: Azure Database Administrator Associate
    (Intermediate). Checked by fetching the Learn study guide and the certification page.
    It is LIVE: the study guide has no retirement banner, and DP-300 is not listed under
    "Exams scheduled to retire" or "Recently retired exams" on the Learn retirement page
    (that page does list AZ-800/801 as retired 2026-09-30). The skills outline was
    refreshed "as of October 27, 2026" (the change log shows only a Minor change, to data
    at rest/in transit security). Format: pass score 700. Renewal every 12 months via a
    free online assessment. Microsoft's general exam-duration page gives 100 min for
    associate/expert exams without labs (120 min if they may contain labs) and "typically
    40-60 questions". DP-300's own question count, duration and price: not verified (the
    exam page redirects to the certification page, which doesn't show them). The audience
    profile explicitly includes "SQL Server on-premises" next to Azure SQL DB, SQL MI and
    SQL Server on Azure VMs.
    Domains: (1) Plan and implement data platform resources 15-20%: recommend an offering;
    automated deployment; Azure Arc-enabled SQL; Azure SQL DB in Fabric; plan/configure
    table partitioning and sharding; deploy hybrid SQL Server; patch hybrid/IaaS;
    configure SQL DB/MI/SQL VM for scale and performance; data compression; migration
    strategy (online/offline, to Azure, between Azure SQL services, MI database copy/move,
    troubleshoot migration). (2) Implement a secure environment 20-25%: Microsoft Entra ID
    auth for SQL DB/MI/SQL Server; security principals; least privilege; graphical
    and T-SQL permission management; troubleshoot authN/authZ; TDE; object-level
    encryption; server/DB firewall rules; Always Encrypted (incl. secure enclaves); private
    link/service endpoints; data classification; server/database audit; change data
    tracking; dynamic data masking; ledger; row-level security. (3) Monitor, configure,
    and optimize database resources 20-25%: performance baseline; metric sources; database
    watcher; Extended Events; Query Store; session blocking; DMVs; index changes; query
    construct changes; execution plans; Intelligent Insights; index and statistics
    maintenance; integrity checks; automatic tuning; server settings; Resource Governor;
    database-scoped configuration; compute/storage scaling; IQP use cases. (4) Configure
    and manage automation of tasks 15-20%: SQL Server Agent job schedules, alerts and
    notifications, troubleshooting; ARM/Bicep, Azure PowerShell and Azure CLI deployment;
    elastic jobs; Azure task automation, alerts and troubleshooting. (5) Plan and configure
    HA/DR 20-25%: HA/DR strategy from RPO/RTO; hybrid and Azure HA/DR evaluation; HA/DR test
    plan; backup/restore strategy; native and T-SQL backup/restore; point-in-time restore;
    long-term retention; backup to/restore from cloud storage (URL); active
    geo-replication; failover groups; AGs on MI and Azure VMs; FCIs on Azure VMs; log
    shipping; monitor/troubleshoot HA/DR.
    Fit: partial. About half of the objectives are engine-level and apply directly to
    on-prem SQL Server (Agent, DMVs, Query Store, XE, backup/restore, AGs, log shipping,
    TDE/AE/RLS/DDM, audit, Resource Governor). The rest are Azure-only (MI, SQL DB,
    elastic jobs, geo-replication, ARM/CLI, Entra, firewall rules, Fabric). Microsoft
    currently offers no on-prem-only SQL Server certification. On Learn I found only
    DP-300 and one adjacent Applied Skills credential, "Migrate SQL Server workloads to
    Azure SQL Database" (live page; it covers assessing/migrating instance- and
    database-scoped objects). That Applied Skills credential is the secondary/next-tier
    option. No vendor-neutral or on-prem SQL Server exam was found or verified.
    Sources (primary, vendor):
    https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/dp-300
    https://learn.microsoft.com/en-us/credentials/certifications/azure-database-administrator-associate/
    https://learn.microsoft.com/en-us/credentials/certifications/exams/dp-300/
    https://learn.microsoft.com/en-us/credentials/support/retired-certification-exams
    https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience
    https://learn.microsoft.com/en-us/credentials/applied-skills/migrate-sql-workloads-azure-sql-database/
    Target bar: DP-300 (skills as of 2026-10-27), weighted toward its on-prem/engine
    objectives, with the Azure-only objectives covered as hybrid/migration context.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: Entra ID
    auth, Always Encrypted secure enclaves, dynamic data masking, ledger, data
    classification, change data capture/tracking, backup to URL/cloud storage,
    geo-replication/failover groups, automatic tuning, Resource Governor,
    database-scoped configuration, IQP, table partitioning, data compression, sharding,
    elastic jobs, ARM/Bicep, Azure CLI/Az.Sql, migration tooling (DMS/DMA/Azure Migrate),
    Azure Arc-enabled SQL, Azure SQL MI, Azure SQL Database, SQL Server on Azure VMs,
    Fabric, SQL Server 2025. Thin: Extended Events 1, row-level security 1, RPO/RTO 1,
    contained DB/AG 1, FCI 2, point-in-time restore 2, execution plans 2, statistics
    maintenance 2, baseline 2, CHECKDB 3, Always Encrypted 3, audit 3, BACKUP DATABASE 3,
    Kerberos/SPN 3, TDE 4, log shipping 4. Solid: DMVs 15, Agent 9, blocking 9, AGs 8,
    Query Store 6, index maintenance 5. Phase B should: (1) add an exam-objective map page
    under learning-path tagging each DP-300 objective as on-prem/hybrid/Azure-only, with
    links; (2) deepen engine topics: XE sessions, perf baseline, execution plans, stats,
    Resource Governor, DB-scoped config, IQP, automatic tuning, partitioning and
    compression; (3) build out security compliance: Always Encrypted (+enclaves), RLS,
    DDM, ledger, classification, server/database audit, CDC/change tracking, and Entra
    auth for SQL Server 2022 (Arc); (4) round out HA/DR: an RPO/RTO decision page, FCI,
    log shipping, PITR walkthrough, backup to URL, contained AGs, HA/DR test plan; (5) add
    a hybrid/Azure sub-section (Arc-enabled SQL, MI/SQL DB/SQL VM offering choice,
    migration with DMS/Azure Migrate, geo-replication/failover groups, elastic jobs,
    ARM/Bicep/CLI deployment); (6) fix the "Applies to" lines (15 name the OS only) and
    add SQL Server 2025 coverage.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered the 12 items done
    this evening from postgresql to mds, since none touched docs/). Queue file only.

### ITSM
- [x] itsm/confluence
  - Audit (2026-11-25): 27 pages, 6,658 lines; subdirs architecture/{design-standards,
    how-it-works,integrations}, deploy, learning-path, operations/{backup-restore,
    cli-reference,health-checks,install-upgrade,procedures,scripts}, security/{access-control,
    authentication,encryption,hardening}, troubleshooting/{common-issues,diagnostics,
    escalation}. "Applies to:" on 17 pages (12 "Cloud / Data Center", 2 "Data Center 8.x",
    2 bare "Confluence", 1 "Data Center / Cloud"); versions named: 7.19 (x3), 8.0, 8.5, 8.8,
    8.9. Despite the Cloud labels the content is Data Center/self-managed: only 5 pages
    mention Cloud outside the Applies-to line, and those mostly in passing. Strengths are DC
    ops: backup/restore 16 pages, database (PostgreSQL/Oracle) 16, REST API 15,
    SAML/SSO/LDAP/Crowd 15, cluster/Hazelcast 14, JVM heap 12, server.xml/
    confluence.cfg.xml 12, reverse proxy 6, Synchrony 3. Hits for "automation" are
    REST-API/script automation; 0 pages cover Confluence Automation rules. No
    exam-blueprint content.
  - Cert research (2026-11-25): Target exam ACP-220 Confluence Administration for Cloud
    (Atlassian Certified Professional, role-based). The name, code and topics come from
    the certification page's embedded page data and its linked "ACP-220 Confluence
    Administration for Cloud Exam Topics" PDF (V1 July 2025). The visible "full exam
    details" panel is collapsed/JS-rendered, so WebFetch returned only a summary line.
    Format from the same page data: 61 questions, 180 minutes, pass = 41 correct, $249 +
    tax, proctored online, valid 24 months. Renewal mechanics beyond "valid for 24
    months": not verified. Status: active. No retirement notice on the page, and the
    certifications catalog lists only the Cloud slug. There is no Confluence Data Center
    certification. Atlassian's certification team (Ree Kent, community article) announced
    retirement of the two Jira DC certs in Sept 2025 and the shift of the catalog to Cloud.
    Retirement of the old ACP-200 Confluence DC/Server exam: not verified from a primary
    page (search snippets only). Domains (as published, sum 99%):
    1 Access and permissions 21%: app admin vs org admin vs space admin; anonymous access;
      guest and licence requests through org/user-access admins; unlicensed guests in one
      space; public links; space permissions (view, delete own, create, restrict, export,
      admin, add pages); copy, recover and restore default permissions; page restrictions
      and inheritance; moves across spaces; include page/excerpt permissions; admin key
      (Premium/Enterprise); additive group permissions.
    2 Site configuration 13%: landing page/company hub; date/time formats; attachment size
      and count limits; default language; recommendation email; email sending domain;
      templates vs blueprints; Create from Template macro; enable/disable global
      blueprints.
    3 Security and data management 11%: hide external links from search engines; global
      permissions (create space, personal space); default permissions for new spaces;
      public links in new spaces; analytics-tab access; macro usage; space reports;
      import/export, backup, archive, delete and restore (spaces and site backups);
      application links at site and space level; application navigator.
    4 Look and feel 8%: logos and colour schemes; themes; site header and footer; PDF
      export format; space logo; site banner; featured/promoted space templates; space
      layout and PDF export.
    5 Space setup and general settings 15%: create from template; permission options;
      space key and icon; categories and home page; content status; avatars; related-page
      suggestions; space features (blogs, automation, analytics, calendars, content
      manager, smart links, databases, whiteboards, folders, shortcuts, apps); content
      manager bulk actions; transfer ownership from deactivated accounts; auto-conversion
      to new editor; export as CSV/HTML/XML/PDF; move pages across spaces.
    6 Content administration 13%: restore from trash to the space root, then move back;
      folders; reorder (Add + View permissions); move branches; attachments list and
      labels; archive vs delete vs purge; effect of deletion on links and macros; hidden,
      archived and restricted page lists; labels for search; undefined links; pages
      outside the home hierarchy.
    7 Automation rules 11%: recommend rules (e.g. child pages on folder creation; label ->
      AI summary); import/export rules; smart buttons; triggers, conditions, actions and
      branch rules; single-space vs multi-space scope; audit log and the log action;
      transfer rule ownership; rule actor permissions; usage limits.
    8 Monitor site performance 7%: Mission Control and Analytics (view trends, spikes,
      guest access, pages without owners, top searches); audit log filtering by date,
      user, event and keyword; audit retention setting.
    The official prep collection also lists a Rovo summarisation course and an 8-lesson
    "certification prep resources" course whose lessons match the 8 domains.
    Mismatch: the exam is Cloud-only, and the KB is DC-focused.
    Sources (primary, vendor):
    https://community.atlassian.com/learning/certifications/confluence-admin-certification
    (also fetched raw with curl to read the embedded examTopics/examSpecifics data);
    https://assets.ctfassets.net/xkfunaz6zr9g/2Cli2MYrFDSsLDNG5VsZi0/c81e75cd5951f2c895745ce2a4103676/CandL-ACP-220_Confluence_Administration_for_Cloud_Exam_Topics-030625-165125.pdf;
    https://learning.atlassian.com/learning/certifications/confluence-admin-certification;
    https://community.atlassian.com/learning/landing/certification-detail/confluence-admin-certification;
    https://community.atlassian.com/learning/collection/certification-prep/confluence-administrator-for-cloud-prep;
    https://community.atlassian.com/learning/course/confluence-administration-certification-prep-resources;
    https://community.atlassian.com/learning/certifications;
    https://community.atlassian.com/forums/Training-Certification-articles/Data-Center-certifications-are-being-retired-in-the-coming/ba-p/2974579
    Target bar: ACP-220 Confluence Administration for Cloud (8 domains, V1 July 2025
    topics), with the existing DC ops content kept as a separate "Data Center operations"
    layer.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: org/app/site
    admin roles 0, public links 0, admin key 0, default space permissions 0, landing
    page/company hub 0, application navigator 0, look and feel/themes/colour scheme 0,
    site header/footer/banner 0, content manager 0, content status 0,
    whiteboards/databases/folders 0, editor conversion 0, undefined links 0, Confluence
    Automation rules 0, smart buttons 0, rule actor/usage limits 0, Mission Control 0,
    macro usage 0, space reports 0, Rovo/AI summary 0. Thin: blueprints 1, include
    page/excerpt 1, attachment size 1, PDF export layout 1, page ownership 1, anonymous
    access 2, guest access 2, global permissions 2, analytics 2, space/page archiving 2,
    page/space templates 2, space admin 3, page restrictions 3, application links 3, trash
    4, labels 5, audit log 5 (mostly DC log files, not Cloud audit log), space permissions
    6. Broad generic hits (export 13, backup 16, notification 10) are DC/admin-CLI
    context, not the Cloud admin UI. Phase B should: (1) decide scope: add Cloud admin
    pages alongside the DC ops content and fix the "Cloud / Data Center" Applies-to labels
    to match each page's real scope; (2) write a Cloud permissions model page (org vs app
    vs space admin, guests, anonymous, public links, additive permissions, restriction
    inheritance, admin key, recovering space permissions) for the 21% domain; (3) add
    pages on site configuration and look and feel (landing page/hub, limits, language,
    email, templates vs blueprints, themes, header/footer, banner, PDF export); (4) add
    space setup and content administration (space features, content manager, content
    status, folders/whiteboards/databases, trash/archive/restore flows, undefined links,
    missing pages); (5) add a Confluence Automation page (triggers, conditions, actions,
    branches, smart buttons, scope, actor, audit log, usage limits); (6) add Mission
    Control/Analytics and the Cloud audit log; (7) add a learning-path mapping of the
    ACP-220 objectives to KB pages, with exam facts (61 Q / 180 min / 41 correct / $249 /
    24 months).
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered the 12 items done
    this evening from postgresql to mds, since none touched docs/). Queue file only.
- [x] itsm/git
  - Audit (2026-11-25): 27 pages, 8,935 lines; subdirs architecture/ (how-it-works,
    integrations, design-standards, ports), deploy/, learning-path/, operations/
    (backup-restore, cli-reference, health-checks, install-upgrade, procedures, scripts,
    faq), security/ (access-control, authentication, encryption, hardening),
    troubleshooting/ (common-issues, diagnostics, escalation, known-issues), release-notes.
    "Applies to": 15 lines -- 11x "Git 2.x", 2x "Git", 1x "GitLab 16.x / 17.x
    self-managed; GitHub Enterprise", 1x "GitLab CE/EE 16.x / Bitbucket Data Center 8.x".
    Version mentions: GitLab 16 (7), git version 2.43.0 (3), GHES 3.12.5 (2), Git
    2.28/2.40 (2 each), Git 2.38/2.42/2.44/2.46 (1 each); no GitHub.com/GHEC versioning.
    Scope is plain Git CLI + self-hosted platform ops (GitHub 23 pages, GitLab 21,
    Bitbucket 8, "GitHub Enterprise" 7). Strengths: SSH keys 16 pages, rebase 10, PATs/
    GitHub Apps 9, commit signing/GPG 8, pull requests 8, credential helper 7, fsck 7,
    reflog 6, merge conflicts 6, blob/object model 6, stash 5, branch protection 5;
    17/27 pages carry a diagram. No exam-blueprint content.
  - Cert research (2026-11-25): Git itself has no vendor certification. Target exam:
    GH-900 "GitHub Foundations" (credential: GitHub Foundations, Beginner level, Microsoft
    Learn delivered, maintained by GitHub) -- the only current exam whose objectives
    include core Git. Verified by fetching the MS Learn study guide and certification
    page. Format verified only as: passing score 700; certification page (last updated
    02/19/2026) states GitHub Foundations does not require renewal (follows MS
    fundamentals policy). Question count, duration and price not verified on a GH-900
    page (MS generic page lists 45 min for Fundamentals exams; not GH-900-specific).
    Retirement: GH-900 and GH-100 absent from the MS "Exams scheduled to retire" and
    "Recently retired" tables (fetched 2026-11-25; only AZ-400 in the DevOps space retires
    2027-02-01). Skills as of January 2026 (objectives reworded Jan 2026):
    (1) Understand Git and GitHub basics 25-30%: purpose of version control, Git vs
    GitHub, repos/commits/branches; accounts/orgs/enterprise options, GitHub Flow,
    Markdown, GitHub Desktop/Mobile. (2) Work with GitHub repositories 10-15%: key files
    (README, LICENSE, CONTRIBUTING, CODEOWNERS, SECURITY), templates and branches,
    managing files, insights/stars/metrics/dependency insights, maintenance best
    practice. (3) Collaborate using GitHub 10-15%: issues, PRs, discussions; linking PRs
    to issues, templates/filters/assignments; notifications; Gists, Wikis, Pages.
    (4) Apply modern development practices 10-15%: GitHub Actions; Copilot (agents,
    Agent Mode, multi-model) and Individual/Business/Enterprise plans; Codespaces and dev
    containers; github.dev vs Codespaces. (5) Manage projects with GitHub 5-10%:
    Projects and layouts, labels/milestones/workflows, saved replies/assignees, project
    insights. (6) Privacy, security and administration 10-15%: 2FA and passkeys,
    repo/org roles and permissions, EMUs and org-wide Copilot policy, visibility and
    branch protection rules, org settings/teams/roles. (7) Explore the GitHub community
    5-10%: open source and Sponsors, following users/orgs, Marketplace, InnerSource,
    forks/templates/discoverable repos.
    Secondary: GH-100 "GitHub Enterprise Administrator" study guide (skills as of July
    2026): identities and access 15-20% (EMU vs personal, SAML SSO/2FA, SCIM/team sync,
    IdPs, roles/teams/rulesets); administer enterprise 10-15% (admin vs Support, support
    bundles, branching/review/release standards, GHEC/EMU/data residency/GHES deployment,
    licensing); secure development and compliance 25-30% (policies, audit logging,
    secret scanning, CodeQL, Dependabot, advisories, PATs, rate limits, GitHub/OAuth
    Apps); Actions 20-25% (reusable workflows, Actions policies, runner groups,
    self-hosted vs hosted, IP allow lists/private networking, secrets, external vaults);
    monitor/optimize 10-15% (audit log/API usage, metered usage, license optimization).
    Credential page is titled "GitHub Administration" (last updated 05/04/2026; a
    Microsoft Learn search snippet still showed "(beta)" but the fetched page did not).
    GitLab certifications: not verified -- about.gitlab.com/services/education and
    university.gitlab.com/pages/certifications returned no certification names (JS-
    rendered/empty to the fetcher). Expert-depth fallback for plain Git: Pro Git 2nd
    edition (git-scm.com/book), verified chapters 1-10 + appendices A-C; key bar chapters
    2 Git Basics, 3 Git Branching (incl. 3.6 Rebasing), 4 Git on the Server (protocols,
    SSH keys, Smart HTTP, GitLab), 7 Git Tools (revision selection, stash, signing,
    rewriting history, reset, advanced merging, rerere, bisect, submodules, bundling,
    credential storage), 10 Git Internals (objects, refs, packfiles, refspec, transfer
    protocols, maintenance/data recovery).
    Sources (primary, vendor):
    https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/gh-900
    https://learn.microsoft.com/en-us/credentials/certifications/github-foundations/
    https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/gh-100
    https://learn.microsoft.com/en-us/credentials/certifications/github-administration/
    https://learn.microsoft.com/en-us/credentials/support/retired-certification-exams
    https://git-scm.com/book/en/v2
    Target bar: GH-900 GitHub Foundations (all 7 domains) + Pro Git ch. 2/3/4/7/10 depth for
    the plain-Git CLI pages; GH-100 as optional stretch for the GHES admin pages.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: Markdown,
    GitHub Desktop/Mobile, README/LICENSE/CONTRIBUTING files, SECURITY.md, template
    repositories, GitHub issues, Discussions, Gists/Wikis/Pages, Copilot, Codespaces/dev
    containers, github.dev, GitHub Projects, labels/milestones, 2FA, passkeys, EMU,
    Sponsors/Marketplace, InnerSource, forks, self-hosted runners. Thin: GitHub Flow 1,
    notifications 1, repo visibility 1, org roles/teams 1, SAML/SCIM 1, Dependabot/CodeQL
    1, audit log 1, refspec 1, plumbing (cat-file/hash-object/update-ref) 1, sparse/
    partial clone 1, CODEOWNERS 2, bisect 2, hooks 2, secret scanning 3, LFS 3, GitHub
    Actions 4, cherry-pick 4, submodules 4, packfiles/gc 4, branch protection/rulesets 5.
    Phase B should: (1) add a GitHub-platform concepts page set (accounts/orgs/enterprise
    + EMU, GitHub Flow, repo key files incl. CODEOWNERS/SECURITY, templates, forks,
    visibility); (2) add a collaboration page (issues, PR-issue linking, discussions,
    notifications, Gists/Wikis/Pages, Projects/labels/milestones, Markdown); (3) add a
    modern-dev page (Actions basics, Copilot plans/agent mode, Codespaces/dev containers,
    github.dev); (4) extend security/ with 2FA/passkeys, org/repo roles, rulesets,
    SAML/SCIM, secret scanning/push protection, Dependabot/CodeQL; (5) add community/
    InnerSource/Marketplace/Sponsors coverage; (6) deepen plain-Git to Pro Git level:
    internals (plumbing, packfiles, refspec, transfer protocols), bisect, rerere,
    hooks, submodules, partial/sparse clone; (7) add a GH-900 domain-mapped exam-prep
    page with practice questions.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered the 12 items done
    this evening from postgresql to mds, since none touched docs/). Queue file only.
- [x] itsm/jira
  - Audit (2026-11-25): 27 pages, 7,584 lines; subdirs architecture/{design-standards,
    how-it-works,integrations}, deploy, learning-path, operations/{backup-restore,
    cli-reference,health-checks,install-upgrade,procedures,scripts}, security/
    {access-control,authentication,encryption,hardening}, troubleshooting/
    {common-issues,diagnostics,escalation}. 19 "Applies to:" lines on 27 pages (8 have
    none): "Jira 9.x / Cloud" x8, "Jira Cloud / Data Center" x6, "Jira" x2, "Jira Data
    Center 9.x" x1, "Jira DC 9.x / Jira Software 9.x" x1, "Jira 9.x / Data Center" x1.
    Version mentions are self-managed only: Jira Software 9.0/9.4/9.12/9.15/9.17, Jira
    8.20; nothing newer than 9.17, no Cloud release references. Focus is Data Center/self-
    managed ops: cluster/nodes 16p, REST API 16p, upgrade 12p, JVM/heap 10p, LDAP 9p,
    reindex 8p, backup 8p, SAML/SSO 7p, SMTP 7p, dbconfig.xml 2p; large pages are
    procedures (897 lines), cli-reference (811), diagnostics (667), health-checks (549).
    Jira Service Management mentioned on 6p only (incidental). No exam-blueprint
    content (no ACP-/certification references anywhere in the section).
  - Cert research (2026-11-25): Target exam: ACP-120 Jira Administration for Cloud
    (credential: Atlassian Certified Professional). The self-managed match, ACP-100
    Jira Administration for Data Center, is retired: Atlassian's prep/detail pages for
    it now return 404 and old university URLs redirect to the generic learning hub;
    the retirement date (11 Sep 2025, shared with Managing Jira Projects for DC) and a
    June 2026 community reply "all Data Center certifications have been retired" were
    seen only in search snippets of community.atlassian.com pages that fetch as
    JS-rendered empty shells, so the date is not verified by fetch. There is no
    current DC Jira exam, so the KB must pivot toward ACP-120. The ACP-120 detail page
    (fetched) confirms the exam is live, aimed at "Jira admins ... configuring and
    managing Jira Cloud", and says "A new version of this exam will be available in
    January 2027, including new exam topics that will be listed on this page". The
    collapsed "exam specifics" panel was read from the page's embedded data (curl,
    re-checked by the coordinating session 2026-11-25): 60 questions, 180 minutes,
    pass = 38 correct, $249, proctored online, products covered Jira Software Cloud,
    valid 24 months. The page's live "detailed exam topics" link is
    ACP-120_Exam_Topics_V2.pdf, so V2 IS the current topic list until the Jan 2027
    refresh. The V2 PDF (April 2021; automation added 1 June 2021) was fetched and
    read in full. It has eight domains:
    (1) User Features 10-15%: business requirements to JQL; shared filters,
    dashboards, filter subscription outcomes; bulk change results. (2) Configuring
    Global Settings and User Communications 5-10%: general config (look and feel,
    default language, user default settings, system dashboard); attachment options,
    issue links, time tracking. (3) Product and Project Access and Permissions 30-35%:
    Jira Cloud user management; admin privileges; configure and troubleshoot product
    access, groups, roles, project and global permissions; impact of removing or
    suspending access and deleting groups; user default and personal settings;
    issue-level security. (4) General Project Configuration 10-15%: project details and
    sidebar; projects from shared config or templates; versions; components and
    auto-assignment; team-managed features; company- vs team-managed choice. (5) Issue
    Types, Fields and Screens 15-20%: statuses, resolutions, priorities, translations,
    issue types, sub-tasks; issue type config (company-managed); impact of changing or
    moving active issue types and schemes; configure and troubleshoot fields via field
    context, field config (scheme), screens (schemes). (6) Workflows and Automation
    5-10%: workflow config for company-managed projects; troubleshoot workflows;
    configure and troubleshoot automation rules. (7) Notifications and Email 5-10%:
    notifications and events per requirements; troubleshoot notifications; incoming
    mail handler. (8) Administering and Extending Jira 5-10%: configure issue
    collectors; methods for backing up and restoring content. It is not confirmed
    that the 2021 V2 PDF is still the live topic list; recheck in Jan 2027 when the
    new-version topics publish. Secondary options: ACP-420 Managing Jira Service
    Projects for Cloud (JSM; its university pages redirect to the JS-rendered hub,
    so not verified; KB JSM coverage is too thin to target); Managing Jira Projects
    for Cloud (project-admin level, not verified).
    Sources (primary, vendor):
    https://community.atlassian.com/learning/certifications/jira-administration-for-cloud ;
    https://www.atlassian.com/dam/jcr:5719c724-76e1-41f8-8d44-4f3928550465/ACP-120%20Jira%20Administration%20for%20Cloud%20Exam%20Topics%20V2.pdf ;
    https://community.atlassian.com/learning/collection/certification-prep/jira-administration-for-cloud-prep ;
    https://community.atlassian.com/learning/certifications (credential levels only) ;
    https://www.atlassian.com/university/certification/badges/exam-asb-210 (301, then
    302 to the hub; ACP-100 old URL exam-acp-100 behaves the same)
    Target bar: a Jira Cloud admin who has read only this section can pass ACP-120
    (v2 topics), weighted toward permissions/access (30-35%) and
    fields/screens/issue types (15-20%), and is ready for the Jan 2027 refresh.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: look and
    feel/default language/user default settings 0, time tracking 0, org/site admin
    roles 0, components + auto-assignment 0, Cloud backup and restore (backup
    manager/site export) 0. Thin: shared filters/filter subscriptions 1, product access
    1, issue-level security 1, suspend/deactivate users 1, team-managed 1,
    company-managed 1, versions/releases 1, issue type schemes 1, priorities 1, field
    context 1, screen schemes 1, notification events 1, issue collector 1, attachment
    settings 1, field configuration 2, workflow scheme 2, incoming mail handler 2,
    issue link types 2, bulk change 3, admin.atlassian.com/user management 3,
    project templates/shared config 3, notification scheme 4. Moderate: JQL 11, groups
    12, permission scheme 9, project roles 6, global permissions 5, dashboards 5,
    automation 5, workflow post functions/validators/conditions 6 (generic word,
    inflated), resolutions 12 (inflated by "resolution" in troubleshooting text). Phase
    B should: (1) relabel the section scope: "Applies to" claims Cloud, but content is
    DC 9.x ops; add Cloud-vs-DC notes and bring DC versions current (nothing past
    9.17 is mentioned); (2) add a Cloud admin
    track: admin.atlassian.com org/site/product admin roles, product access, user
    lifecycle (suspend/remove, group deletion impact), permission and issue security
    schemes with troubleshooting (Permission Helper), at depth for the 30-35% domain;
    (3) add schemes deep-dive pages: issue types and sub-tasks, field context, field
    configuration schemes, screen and issue type screen schemes, migrating active
    schemes; (4) add company- vs team-managed projects, templates and shared config,
    versions, components and auto-assignment; (5) add workflows and Jira automation
    rule configuration and troubleshooting (audit log); (6) add user features: JQL
    scenarios, shared filters and subscriptions, dashboards, bulk change; (7) add
    global settings (look and feel, default language, user defaults, attachments,
    issue linking, time tracking), notification schemes and events, incoming mail
    handlers, issue collectors, Cloud backup and restore; (8) add an ACP-120 blueprint
    map, scenario practice questions per domain, and a recheck note for Jan 2027.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered the 12 items done
    this evening from postgresql to mds, since none touched docs/). Queue file only.
- [x] itsm/servicenow
  - Audit (2026-11-25): 79 pages, 10,624 lines, 12 top-level subdirs (architecture,
    asset-inventory [12 sub], change-management [14 sub], deploy, incident-management
    [5 sub], learning-path, lifecycle [7 sub], maintenance-windows [5 sub], operations
    [6 sub], security [4 sub], templates [4 sub], troubleshooting [3 sub]). "Applies to:"
    on 60 pages: 49 say only "ServiceNow", 10 say Washington (DC)/Xanadu, 1 "SaaS — any
    release". Release-name mentions: Xanadu 18, Washington 10 (+3 "Washington DC"),
    Yokohama 4, Vancouver/Utah/Tokyo 2 each, Zurich 1, Australia 0, so the release
    baseline is about two families behind. Focus is an operator/consumer view of ServiceNow
    as the ITSM tool: generic ITIL process pages (change approval/risk matrix, decommission
    workflows, maintenance windows), REST-API runbooks (operations/procedures 940 lines),
    MID Server/Discovery integration, CMDB. Strengths: CMDB 40 pages, change/CAB/risk 17,
    SLA/OLA 19, MID Server 17, Discovery 14, integration/REST 15, notifications 15,
    upgrade 20, business rules/client scripts 12, import sets 10, ACLs 9. Several stubs
    (templates/*, standard-changes, emergency-changes at 21-23 lines; emergency-change and
    emergency-changes are duplicate dirs). No exam-blueprint content (0 pages mention CSA,
    CIS, or blueprint).
  - Cert research (2026-11-25): Target exam: **ServiceNow Certified System Administrator
    (CSA)**, the platform-admin mainline credential and prerequisite for every CIS path.
    Blueprint: Knowledge Portal article **KB0011554 v11.0 (latest), "Updated January
    2026"**. WebFetch returns an empty JS shell; the coordinating session read it in a
    rendered headless browser on 2026-11-25. Format (verbatim from KB0011554): 90
    minutes; 60 questions; multiple choice (>=3 options) and multiple select (>=4
    options, stated count, no partial credit); one point per question; cut score "not
    publicly shared and is not always 70%"; delivered by **Pearson** (test centre or
    OnVUE online); register then schedule within 90 days; fees non-refundable;
    instructor-led training includes one free attempt. Recommended experience: 3-6
    months maintaining an instance. Recommended training: Welcome to ServiceNow;
    ServiceNow Administration Fundamentals; official practice exams via MeasureUp
    (KB0013408). Domains: **(1) Platform Overview and Navigation 7%** (platform
    overview, capabilities/services, the instance, Next Experience Unified Navigation);
    **(2) Instance Configuration 10%** (installing apps and plugins, personalizing/
    customizing, common UIs); **(3) Configuring Applications for Collaboration 20%**
    (lists/filters/tags, list and form anatomy, form configuration, form templates and
    saving options, advanced form config, task management, Visual Task Boards,
    visualizations/dashboards/Platform Analytics, notifications); **(4) Self Service &
    Automation 20%** (Knowledge Management, Service Catalog, Workflow Studio, Virtual
    Agent); **(5) Database Management and Platform Security 30%** (data schema,
    application/access control, importing data, CMDB and CSDM, Security Center, Shared
    Responsibility Model); **(6) Data Migration and Integration 13%** (UI policies,
    business rules, update sets, scripting). The article does not name the platform
    release the exam is built on; a community MVP post (2025-12-31, not staff) says
    mainline exams moved to Zurich, and a June 2026 community reply (not staff) says
    no Australia cutover date was declared. Release not verified from a vendor page.
    Superseded vendor spec (CSA, San Diego, April 2022) had 5 domains; ignore it.
    Secondary: CIS-ITSM (Implementation Specialist - ITSM). Only the 3Q2017 vendor PDF
    was fetched (prereqs CSA + ITIL; Incident, Problem, Change, CMDB, Knowledge,
    Catalog/Request); its current blueprint was not read. Also relevant later:
    CIS-Data Foundations (CMDB/CSDM) and CIS-Discovery (search titles only).
    Sources (primary, vendor): https://learning.servicenow.com/kb?id=kb_article_view&sysparm_article=KB0011554
    (rendered in a browser; WebFetch gets an empty shell)
    https://www.servicenow.com/community/s/cgfwn76974/attachments/cgfwn76974/developer-forum/714553/1/cis-itsm-blueprint.pdf (CIS-ITSM 3Q2017, superseded)
    Target bar: CSA (KB0011554 v11.0, Jan 2026 domains above); CIS-ITSM process depth
    second; re-baseline "Applies to" once the exam release is confirmed.
  - Gap vs blueprint (pages mentioning each term, out of 79): Zero coverage: CSA/CIS
    exam framing 0, list/filter/breadcrumb/condition builder 0, Virtual Agent 0, Instance
    Security Center/shared responsibility 0, Service Mapping 0. Thin: Next Experience/UI16
    navigation 1, form layout/designer/UI policy 1, tables/dictionary/schema 1, UI actions 1,
    CSDM 1, Problem mgmt 1, request fulfillment/RITM 1, Now Assist/AI 1, workspaces 1,
    IRE 2, knowledge mgmt 2, Service Portal/Employee Center 2, security_admin/elevation 2,
    app scope/studio 2, family release/Upgrade Center 3, record templates 3, users/groups/
    roles 4, update sets 4, Flow Designer 5, branding/system properties 5, service
    catalog/record producer 6. Covered: CMDB 40, upgrade 20, SLA 19, MID 17, change/CAB 17,
    REST/integration 15, notifications 15, Discovery 14, reports/dashboards 13, scripting
    12, import sets 10, ACLs 9. Phase B should: confirm the exam release (KB0010356) and the current
    CIS-ITSM blueprint in a rendered browser;
    add a CSA exam-map page; build platform-admin pages the section lacks entirely
    (navigation/lists/forms/UI policies/UI actions, data schema & dictionary, users/groups/
    roles/elevation, update sets & app scope, Service Catalog + record producers + Flow
    Designer, Knowledge, Service Portal/Employee Center, Virtual Agent, Instance Security
    Center); add Problem and Request Fulfillment pages for CIS-ITSM; add CSDM/IRE depth;
    re-baseline the "Applies to" lines from Washington/Xanadu to the current exam release;
    flesh out or merge the 21-23-line stubs and the duplicate emergency-change dirs.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered the 12 items done
    this evening from postgresql to mds, since none touched docs/). Queue file only.

### SAN
- [x] san/brocade/fabric-os
  - Audit (2026-11-25): 28 pages, 9,283 lines; subdirs architecture/ (5), deploy/ (1),
    learning-path/ (1), operations/ (9), security/ (5), troubleshooting/ (5), plus
    index.md and release-notes.md. "Applies to:" on 27/28 pages, all FOS 9.x (24 say
    "Brocade FOS 9.x"); version mentions are FOS 9.1.0/9.1.1/9.2.x (plus one each
    8.0/8.2.x); zero mentions of FOS 10.x, which Broadcom shipped as v10.0.1 (release
    notes dated 2026-06-25). Strengths: ISL 19 pages, fabric services/name server 16,
    chassis/blades 16, domain ID 15, SNMP/syslog 13, zoning 12, firmware upgrade 12,
    user accounts/RBAC 12, SSH/certificates 12, configupload/download 11, trunking 11,
    LDAP/RADIUS/TACACS+ 11, porterrshow 10, MAPS 8. Largest pages:
    operations/cli-reference.md (1,205), operations/procedures.md (940),
    troubleshooting/diagnostics.md (894). No exam-blueprint content.
  - Cert research (2026-11-25): No proctored certification exists; the legacy
    BCFA/BCFP/BCSD titles appear nowhere on the current Broadcom pages. Broadcom offers
    free, unproctored, open-book "competency exams" through the Broadcom Learning
    Portal. Target is the Brocade SAN Administrator exam. Its FAQ (FAQ-BSA-Rev0926,
    dated 2026-09-22) gives these details: based on Gen 8 and Gen 7 hardware and FOS
    v10.0.0; 60 questions from 19 subject areas; 90 min; pass mark 75% (45/60);
    unlimited retakes; open book; needs 6 months of experience and 19 free prerequisite
    classes (~14 h). The FAQ says verbatim "as a free non-proctored exam, we do not
    classify it as a certification". The 19 classes on the course catalog's exam
    playlist act as the objectives: Intro to FC SANs (FCSAN-101), FC Fundamentals
    (FC-120), Switch Install & Config (INST-122), Transceivers (HWSFP-121), Gen 7
    Switch/Director HW (HWG7S-122/HWG7D-122), Gen 8 Switch/Director HW
    (HWG8S-120/HWG8D-120), TruFOS Certificates (TruFOS-120), Firmware Mgmt (FW-222),
    Switch User Accounts (SEC-221), Zoning (Zone-220), FSPF (FSPF-121), FC Trunking
    (Trunk-120), Virtual Fabrics (VF-122), MAPS (MAPS-122), Traffic Optimizer (TO-122),
    Adaptive Traffic Optimizer (ATO-120), SANnav Mgmt Portal Overview (MPOV-122).
    Next-level and companion exams: (a) SAN Professional exam (FAQ dated 2022-02-04):
    Gen 6/Gen 7 and FOS v9.0.1a; 60 questions from 15 areas; 90 min; 70%; 16 classes
    covering Fabric Notifications, Flow Monitor/IO Insight, FPI, VF implementation,
    FCIP, Long Distance ISLs, MAPS CLI, switch security, SSL, Federated Authentication
    and SSH. Still listed on the exams page but based on older FOS. (b) Gen 8 SAN
    Specialist (FAQ dated 2026-01-26): FOS v10.0; 40 questions; 50 min; 70%; 5 classes
    covering SAN Fabric Intelligence, ATO, Gen 8 HW and Gen 8 (quantum-safe) security.
    (c) SAN Security Specialist exam: 8-class playlist on SSL, federated auth, SSH, user
    accounts, cipher suites and SANnav security. (d) Gen 7 SAN Specialist (Web Tools,
    FOS v9). (e) SANnav Administrator (out of scope, see san/brocade/sannav). The SAN
    Administrator exam playlist includes MPOV-122 (SANnav), which overlaps with the
    sannav item.
    Sources (primary, vendor): https://www.broadcom.com/support/education/brocade ;
      https://www.broadcom.com/support/education/brocade/technical/exams ;
      https://www.broadcom.com/support/education/brocade/courses ;
      https://docs.broadcom.com/doc/bsn-san-admin-exam-faq ;
      https://docs.broadcom.com/doc/bsn-san-professional-exam-faq ;
      https://docs.broadcom.com/doc/gen-8-san-specialist-exam-faq ;
      https://docs.broadcom.com/doc/FOS-1001-RN
    Target bar: Brocade SAN Administrator exam (FOS v10.0.0, Gen 7/Gen 8; 19-class
      playlist), stretched to the SAN Professional and Gen 8 SAN Specialist playlists
      for expert depth.
  - Gap vs blueprint (pages mentioning each term, out of 28): Zero coverage: FOS 10.x,
    Gen 8 hardware (X8/128G), Traffic Optimizer, Adaptive Traffic Optimizer, SAN Fabric
    Intelligence, TruFOS certificates, quantum-safe security, Fabric Notifications/FPIN,
    Access Gateway, Flow Vision/Flow Monitor, IO Insight, Fabric Vision, IP
    extension/VE_Port, EX_Port, target-driven zoning, DPS/aptpolicy, NVMe/FC, Ports on
    Demand. Thin: NPIV 1, traffic isolation/QoS 1, Web Tools 2, peer zoning 2,
    D_Port/ClearLink 2, in-flight encryption 2, REST API 2, FICON 2, cipher config 2, FC
    routing/LSAN 3, FCIP 3, FSPF 4, FC-SP/DH-CHAP 4, DCC/SCC policies 4, slow drain 4,
    virtual fabrics 5, audit log 5, supportsave 5, Gen 7 6, licensing 6, long
    distance/buffer credits 7. Phase B should: move "Applies to" and version content to
    FOS 10.0.x with a 9.x-to-10.x migration note; add a Gen 7/Gen 8 hardware page
    (switches, X7/X8 directors, blades, optics); add pages on TruFOS certificates,
    Traffic Optimizer/ATO, SAN FI, and Fabric Notifications/FPIN/FPI; deepen
    FSPF/trunking/DPS, virtual fabrics, NPIV/Access Gateway, FC routing, long distance
    and FCIP/extension, and Flow Monitor/IO Insight; add a 19-area exam-mapping page and
    practice questions keyed to the SAN Administrator playlist.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered the 12 items done
    this evening from postgresql to mds, since none touched docs/). Queue file only.
- [x] san/brocade/sannav
  - Audit (2026-11-25): 28 pages, 4,384 lines; subdirs architecture, deploy,
    learning-path, operations, security, troubleshooting (+ index, release-notes).
    "Applies to:" on 27 pages, 23 of them say "Brocade FOS 9.x" (a FOS label, not a
    SANnav one); only 4 name SANnav (2.x / 2.3.x / 2.3.x+). Version mentions stop at
    2.2.0-2.3.1; zero mentions of 2.4 or 3.x (current is 3.0.1), podman, sannavcc,
    or Rocky Linux. release-notes.md lists 2.2.0-2.3.1 only, with placeholder "#"
    links. Docker is mentioned on 1 page (operations/faq.md), but 3.0.0 replaced
    Docker with Podman. Strengths: REST API 19 pages, upgrade 18, discovery 17,
    health 17, SNMP 15, certificates 14, events/alarms 13, backup 12, AD/LDAP 11,
    firmware 11; deep troubleshooting (diagnostics 474 lines, escalation 484) and a
    605-line cli-reference. No exam-blueprint content.
  - Cert research (2026-11-25): No proctored SANnav certification exists. The current
    vendor bar is the free, unproctored "Brocade SANnav Administrator Exam" on the
    Broadcom Learning Portal; Broadcom says it covers SANnav installation,
    administration and fundamental features. Format not verified: no exam FAQ found
    (the guessed docs.broadcom.com FAQ URLs return 404). The sibling SAN
    Administrator exam FAQ (2026-09-22) gives 60 Q / 90 min / 75% / open book and
    says Broadcom does not classify these free, unproctored exams as certifications;
    expect the same model, unverified. Legacy BCFA/BCFP are retired (secondary
    sources only). Objectives = the exam's prerequisite course playlist (11
    courses): MPOV-121 Overview, MPIN-222 Installation, MPMI-222 Migration, MPDI-221
    Fabric Discovery, MPUA-222 User Accounts, MPDA-222 Dashboard, MPRP-222 Reports,
    MPTO-222 Browse Topology, MPIV-222 Inventory, MPFM-221 Fault Management,
    MPZO-223 Zoning. Expert bar = the wider "SANnav playlist" (~35 courses):
    adds OVA install/migration (MPOVA-251), Linux essentials (SILE-220), Disaster
    Recovery (MPDR-221), App Backup/Restore (MPAB-220), Switch Backup (MPSB-221),
    Firmware Mgmt (MPFW-221), Config Policy Mgmt (MPCP-221), MAPS (MPMP-220), Flow
    Mgmt (MPFL-220), Performance Monitoring (MPPM-220), NPTC Dashboard (MPNPTC-220),
    Virtual Fabric (MPVF-220), FC-FC Routing (MPFCR-221), FICON (MPFICON-220),
    Extension (MPEX-220), vCenter (MPvC-220), Call Home (MPCH-220), SupportSave
    (MPSS-221), Support Data Collection (MPDC-220), Webhooks (MPWH-220), LDAP
    (SLDAP-220), FOS Cert Mgmt (MPCM-220), Security (MPSEC-222), Scripts
    (MPSC-120), Global View (GVOV-221), v3.0.0 update (PUT-252), REST API
    (REST-330). Current version: SANnav MP v3.0.1 (RN SANnavMP-301-RN-DE-v4,
    2026-09-09). Since 3.0.0 it runs on Podman instead of Docker. The OVA is Rocky
    9.7 with SELinux enforced and is supported on vCenter 9.x. 3.0.1 adds the
    sannavcc command center, OpenLDAP auth, Config Policy Mgmt and TruFOS/POD
    licensing.
    Sources (primary, vendor): https://www.broadcom.com/support/education/brocade ;
    https://www.broadcom.com/support/education/brocade/technical/exams ;
    https://www.broadcom.com/support/education/brocade/courses ;
    https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes ;
    https://docs.broadcom.com/doc/bsn-san-admin-exam-faq
    Target bar: Brocade SANnav Administrator Exam (free, unproctored; prerequisite
    playlist of 11 courses) + SANnav playlist topics, against SANnav MP v3.0.1.
  - Gap vs blueprint (pages mentioning each term, out of 28): Zero coverage: SANnav
    3.x/2.4, Podman, sannavcc, Rocky/OVA OS patching, Config Policy Mgmt, Flow
    Mgmt beyond 1 passing mention (Flow Vision 1), IO/Traffic Insights, NPTC/top
    talkers, Virtual Fabric/logical switch, FC-FC Routing, FICON, Extension/FCIP,
    port fencing, FPIN/autonomous SAN, Kafka/streaming telemetry. Thin: Global View
    2, HA/DR 2-3, vCenter 3, webhooks 1, OVA 4, install script 1, MAPS 4,
    licensing 4, restore 5, switch/config backup 2, SupportSave 4, call home 5,
    topology 5, user accounts 2, investigation mode 1, telemetry 3. Adequate:
    discovery 17, upgrade 18, REST 19, SNMP 15, events 13, dashboard 10, zoning 10,
    reports 8, RBAC 8, LDAP 11. Phase B should: (1) re-baseline every page to
    SANnav MP 3.0.1, fixing the 23 "Applies to: Brocade FOS 9.x" labels, the
    release-notes table (add 2.4.0, 3.0.0, 3.0.1 with real links) and the
    Docker-to-Podman architecture; (2) add deploy pages for OVA (Rocky 9.7, SELinux,
    vCenter 9.x, OS-patch tarballs) vs VM/BM install, sannavcc, and migration
    2.x to 3.0.x; (3) add one page per missing playlist topic: Config Policy Mgmt,
    MAPS policies/violations, Flow Mgmt + performance monitoring/NPTC, Virtual
    Fabric, FC-FC routing, FICON, Extension, DR, App vs switch backup, vCenter,
    webhooks, Call Home/SupportSave/data collection, FOS cert mgmt, licensing
    (TruFOS/POD); (4) cover Global View (GVOV-221) on its own page; (5) add a
    learning-path map to the 11 exam-prerequisite courses. Overlap: MAPS, zoning,
    FOS licensing, Virtual Fabric, FCR and Extension concepts belong to
    san/brocade/fabric-os (researched separately). Keep SANnav pages to the
    management workflow and link to fabric-os for the concepts. The SAN Admin exam
    playlist also includes MPOV-122.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered the 12 items done
    this evening from postgresql to mds, since none touched docs/). Queue file only.
- [x] san/cisco/cisco-dcnm
  - Audit (2026-11-25): 28 pages, 4,933 lines; subdirs architecture/ deploy/
    learning-path/ operations/ security/ troubleshooting/ (+ index, release-notes).
    "Applies to:" on 27 pages: 14 "Cisco MDS / NX-OS", 9 "Cisco MDS · Nexus", 4 name
    DCNM 11.x (2 add "/ NDFC 12.x"). Version strings: "DCNM 11" x15, "NDFC 12" x5, and
    single hits for DCNM 11.4, 11.5, 11.5(x), 11.5.4.0, 12.0, 12.1, 12.1.3, 12.2.
    LIFECYCLE IS THE BIGGEST ACCURACY PROBLEM. Cisco EoL notices: DCNM 11.0.x-11.4.x had
    End-of-Sale 2022-10-14 and Last Date of Support 2025-10-31. DCNM 11.5(1)-11.5(4)
    (EoL15194, announced 2023-10-18) had End-of-Sale 2024-04-17, End of SW Maintenance
    2025-04-17, and Last Date of Support 2026-04-30, with migration to NDFC 12.x at no
    extra license. So all of DCNM is now past Last Date of Support. The KB never gives
    these dates; 0/28 pages mention "Last Date of Support"/2026-04-30. Only 2 pages
    mention EoL at all, both vaguely (how-it-works table "EoL announced"; release-notes
    glossary). 26/28 pages read as if DCNM 11.x is a current, supported product, and the
    landing page has no EoL banner. Factual errors: release-notes.md lists
    "DCNM 12.0 2022-Q4 rebrand", "DCNM 12.1 2023-Q3", and "DCNM 12.2 2024-Q2". There
    was no DCNM 12; 12.x is NDFC, and NDFC 12.0.1a's series release date on Cisco's
    support page is 28-Sep-2021. All 5 release-note links are placeholders "(#)".
    security/hardening.md shows "Welcome to Cisco DCNM 12.1.3" (should be NDFC).
    architecture/how-it-works.md says 12.0 was "(2022)" (it was 2021). Strengths:
    escalation (467 lines), CLI reference (541), and diagnostics (591) are substantial;
    SNMP 14/28, upgrade/migrate 14/28, zoning 12/28, backup 12/28, and AAA 9/28 are
    well covered. The DCNM-to-NDFC migration note is present (how-it-works, deploy,
    faq). Overlap: NDFC content belongs in the companion queue item
    san/cisco/nexus-dashboard.
  - Cert research (2026-11-25): No current exam targets DCNM. The SAN-specific exam,
    300-625 DCSAN, is retired: Cisco's retired-exams page gives its last day to test as
    2023-04-19, with no replacement listed. The current CCNP Data Center exams page
    lists core 350-601 DCCOR plus concentrations 300-610 DCID, 300-615 DCIT, 300-620
    DCACI, 300-635 DCNAUTO, and 300-640 DCAI. That page shows no versions and no
    DCSAN. Closest live targets, verified from the official exam-topics PDFs (©2024,
    downloaded and text-extracted):
    - 350-601 DCCOR v1.2: 120 minutes; English and Japanese; US$400 per the cisco.com
      exam page. Domains: Network 25%, Compute 25%, Storage Network 20%, Automation and
      AI 15%, Security 15%. 3.1 Implement Fibre Channel (a switch fabric init, b port
      channels, c FCID, d CFS, e zoning, f FCNS, g device alias, h NPV/NPIV, i VSAN);
      3.2 NFS/iSCSI; 3.3 software updates (disruptive/nondisruptive, EPLD); 3.4
      monitoring with SPAN and Cisco Nexus Dashboard; 5.3 storage security (AAA/RBAC,
      port security, fabric binding); 1.11 Nexus Dashboard capabilities; 4.2.d
      Nexus Dashboard automation.
    - 300-615 DCIT v1.2: 90 minutes. Storage Network 15% covers 3.1 FC physical
      (fabric init, buffer-credit starvation, NPV/NPIV, VSAN) and 3.2 FC services
      (FCID, zoning, device alias, CFS). Management and Operations 20% covers 5.1
      firmware upgrades, 5.2 centralized-management integration such as Nexus
      Dashboard, and 5.6 storage security (AAA/RBAC, port security, fabric binding).
    Neither blueprint names DCNM or NDFC; management is framed as "Cisco Nexus
    Dashboard". Not verified: whether v1.2 is the live version. learningnetwork's
    dccor-exam-topics page is JavaScript-rendered (it returned a CSS-error shell), and
    the cisco.com exam pages state no version.
    Sources (primary, vendor):
    cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html;
    cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-manager-11-0x-11-4x-eol.html;
    cisco.com/site/us/en/learn/training-certifications/certifications/datacenter/ccnp-data-center/exams-and-training.html;
    cisco.com/site/us/en/learn/training-certifications/exams/retired.html;
    cisco.com/site/us/en/learn/training-certifications/exams/dccor.html;
    cisco.com/c/en/us/training-events/training-certifications/exams/current-list/dccor-300-601.html;
    learningcontent.cisco.com/documents/marketing/exam-topics/350-601-DCCOR-v1.2.pdf;
    learningcontent.cisco.com/documents/marketing/exam-topics/300-615-DCIT-v1.2.pdf;
    cisco.com/c/en/us/support/cloud-systems-management/nexus-dashboard-fabric-controller-12/model.html
    Target bar: DCCOR v1.2 domain 3 + 5.3 and DCIT v1.2 domain 3 + 5.6 storage
    objectives, done on MDS/NX-OS, with DCNM framed as legacy (EoL, past LDoS 2026-04-30)
    and current management pointed at Nexus Dashboard/NDFC (companion item).
  - Gap vs blueprint (pages mentioning each term, out of 28): Zero coverage: NPIV 0,
    NPV 0, FCNS/name server 0, FSPF 0, CFS 0, fabric binding 0, port security 0,
    FC-SP/DHCHAP 0, FCoE 0, EPLD 0, buffer-credit/slow-drain/congestion 0, smart or
    enhanced zoning 0, IVR 0, FICON 0, NVMe 0, SAN Analytics/SAN Insights 0, NDFC SAN
    controller persona 0, DCNM Last Date of Support 0. Thin: FLOGI 1, FCID 1,
    trunking/TE 1, iSCSI/NFS 1, Intersight 1, performance monitor 1, zoneset 2,
    port-channel 2, EoL 2, device-alias 3, Native HA 3, telemetry 3, image
    management 3, license 4, VSAN 7, RBAC 7. Phase B should: (1) add an
    EoL/LDoS admonition to the landing page and every "Applies to" line, citing
    EoL15194 and the 11.0-11.4 notice dates, and fix release-notes.md (remove the
    invented "DCNM 12.x" rows and placeholder links; NDFC 12.0.1a is 2021) plus the
    hardening.md 12.1.3 banner and the how-it-works "(2022)" date. (2) Decide scope with
    san/cisco/nexus-dashboard: keep DCNM as a legacy/migration section (DCNM 11.5 to
    NDFC 12.x migration runbook, inventory/zone/device-alias export) and route
    blueprint learning content to NDFC/MDS pages rather than writing new DCNM content.
    (3) Wherever SAN fundamentals live, cover the DCCOR 3.1 list (fabric init, FCID,
    FCNS, CFS, NPV/NPIV, VSAN, port channels, device alias, zoning), 3.3 EPLD and
    nondisruptive upgrades, 5.3 port security and fabric binding, and DCIT buffer-credit
    starvation troubleshooting.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered the 12 items done
    this evening from postgresql to mds, since none touched docs/). Queue file only.
- [x] san/cisco/mds
  - Audit (2026-11-25): 28 pages, 9,147 lines; subdirs architecture/ (5), deploy/ (1, 754
    lines), learning-path/ (1), operations/ (9, incl. cli-reference 1,256 + scripts 861),
    security/ (5), troubleshooting/ (5), plus index + release-notes. "Applies to" on 28
    lines but generic: 12x "Cisco MDS / NX-OS", 12x "Cisco MDS · Nexus" (mis-scoped), 3x
    "NX-OS 8.x / 9.x" or "9.x"; deploy names 9132T/9148T/9396T + 9706/9710/9718. Only 6
    NX-OS version strings in the whole section (9.2(2), 9.3(1), 9.3(2), 9.4(2), 9.4(3),
    9.4(x)); release-notes.md tops out at 9.4(3) "2024-Q3" with placeholder [Release
    Notes](#) links, current is 9.4(5a) (01-Sep-2026). Strengths: VSAN 25/28 pages, zoning
    22, FLOGI 17, upgrade 15 (install all; ISSU named on 7), trunking 13, domain-id 13,
    AAA 13, FCID 12, SNMP 12, DCNM/NDFC 10, IVR 9. No exam-blueprint content (0 pages
    mention DCSAN, 300-625, DCCOR, 350-601 or CCNP).
  - Cert research (2026-11-25): No current MDS-specific exam. 300-625 DCSAN (Implementing
    Cisco Storage Area Networking) is RETIRED: Cisco retired-exams page lists "300-625
    DCSAN | April 19, 2023 | CCNP Data Center" with no replacement; the CCNP Data Center
    exams page now lists only 350-601 DCCOR core + concentrations 300-610 DCID, 300-615
    DCIT, 300-620 DCACI, 300-635 DCNAUTO, 300-640 DCAI (no SAN concentration). DCSAN
    blueprint PDF on learningcontent.cisco.com returns 403, not used. Target is therefore
    350-601 DCCOR v1.2 (CCNP + CCIE Data Center core): 120 min, English/Japanese, US$400
    (cisco.com exam page; version not stated there). v1.2 blueprint taken from the
    official exam-topics PDF (created 13-Jan-2025); learningnetwork.cisco.com exam-topics
    page is JavaScript-rendered (returned "Sorry to interrupt / CSS Error"), so the
    current version could not be confirmed there; v1.3/v2.0 PDF URLs return 403. No DCCOR
    retirement found. Domains: 1.0 Network 25% (OSPF/MP-BGP/PIM/FHRP, RSTP+/LACP/vPC,
    VXLAN EVPN, ACI, packet flow, NIST cloud models, software updates disruptive/
    nondisruptive/EPLD/patches, config mgmt, monitoring NetFlow/SPAN/Nexus Dashboard,
    streaming telemetry, Nexus Dashboard). 2.0 Compute 25% (UCS rack/blade incl. 2.2.d SAN
    connectivity, FC zoning, VSANs, WWN pools, SAN policies; UCS-X IMM; firmware; backup;
    SPAN/Intersight). 3.0 Storage Network 20% - the MDS-relevant domain: 3.1 Implement
    Fibre Channel (a switch fabric initialization, b port channels, c FCID, d CFS, e
    zoning, f FCNS, g device alias, h NPV and NPIV, i VSAN); 3.2 describe NFS and iSCSI;
    3.3 software updates disruptive/nondisruptive and EPLD; 3.4 monitoring with SPAN and
    Nexus Dashboard. 4.0 Automation and AI 15% (EEM, scheduler, Bash/Guest Shell, NX-API
    JSON/XML, on-box Python; Ansible, Python, POAP, Nexus Dashboard, PowerShell,
    Terraform, Intersight; AI DC networking). 5.0 Security 15% (5.3 storage security: AAA
    and RBAC, port security, fabric binding; plus network/compute security).
    MDS NX-OS: release-notes list tops at 9.4(5a) 01-Sep-2026; "Recommended Releases for
    Cisco MDS 9000 Series Switches" dated 06-Aug-2026 (content not fetched, guessed URL
    404 - recommended release not verified); no 10.x listed.
    Sources (primary, vendor):
    https://www.cisco.com/site/us/en/learn/training-certifications/certifications/datacenter/ccnp-data-center/exams-and-training.html
    https://www.cisco.com/site/us/en/learn/training-certifications/exams/retired.html
    https://www.cisco.com/site/us/en/learn/training-certifications/exams/dccor.html
    https://learningcontent.cisco.com/documents/marketing/exam-topics/350-601-DCCOR-v1.2.pdf
    https://www.cisco.com/c/en/us/support/storage-networking/mds-9000-nx-os-san-os-software/products-release-notes-list.html
    Target bar: Fully answer DCCOR v1.2 domain 3.0 (all 3.1.a-i) and 5.3 on MDS 9.4(x),
    plus the MDS slice of 1.7/1.9/1.10 and 4.1; keep retired-DCSAN depth (IVR, FCIP,
    analytics) as practitioner content, not exam-mapped.
  - Gap vs blueprint (pages mentioning each term, out of 28): Zero coverage: EEM 0,
    scheduler 0, POAP 0, DIRL 0, FPIN 0, FC-NVMe/NVMe 0, autozone 0, peer/target-driven
    zoning 0, exam-blueprint mapping 0. Thin: fabric binding 1, port security 1, EPLD 1,
    congestion 1, slow drain 1, FICON 1, iSCSI 1, NFS 1, Bash/Guest Shell 1, fcalias 1,
    FCIP 2, smart zoning 2, DHCHAP/FC-SP 3, NX-API/Ansible/Python 3, principal switch/
    BF/RCF 4, NPV 4, SAN analytics 4, telemetry 4, Nexus Dashboard 4, NPIV 5, FCoE 5,
    RBAC (term) 5, enhanced zoning 6, CFS 6, SPAN 6, nondisruptive 6, ISSU (term) 7,
    device-alias 8, port-channel 8, FCNS 8. Version drift: only 2 pages mention 9.4;
    release notes stop at 9.4(3). Phase B should: (1) add a DCCOR 3.0/5.3 objective map
    page; (2) write fabric-initialization (principal switch, domain ID, BF/RCF, FCID
    allocation), CFS, FCNS, device-alias (basic/enhanced mode) and NPV/NPIV deep pages;
    (3) storage security page: port security + fabric binding config/verify, AAA/RBAC on
    MDS; (4) software-update page: disruptive vs nondisruptive install all, EPLD upgrade;
    (5) monitoring: SPAN/fcanalyzer, SAN analytics/telemetry, Nexus Dashboard (SAN);
    (6) MDS automation: EEM, scheduler, Bash/Guest Shell, NX-API, on-box Python, POAP;
    (7) modern features: FC-NVMe, DIRL/FPIN congestion/slow drain, smart/auto zoning;
    (8) refresh release-notes to 9.4(5a) and fix "Cisco MDS · Nexus" Applies-to lines.
    Overlap: Nexus Dashboard/DCNM-NDFC SAN items (1.9, 1.11, 3.4, 4.2.d) are shared with
    san/cisco/cisco-dcnm (researched separately); UCS 2.2.d SAN items belong to UCS.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered the 12 items done
    this evening from postgresql to mds, since none touched docs/). Queue file only.
- [x] san/cisco/nexus-dashboard
  - Audit (2026-11-25): 31 pages, 5,275 lines, 6 subdirs (architecture, deploy,
    operations, security, troubleshooting, learning-path) + index + release-notes.
    "Applies to:" 15x "Cisco MDS / NX-OS", 12x "Cisco MDS · Nexus", 3x "Nexus
    Dashboard 3.x" (/NDFC 12.x /NDI 6.x), 1 none. Version mentions top out at ND 3.2
    and NDFC 12.2.2; ZERO pages mention ND 4.x (current line, see below). Whole
    section is one major release stale: ND 4.1.1 (GA Aug 2025) unified Fabric
    Controller + Orchestrator + Insights into a single product, no per-service
    install/upgrade; KB still teaches "install NDFC/NDI as apps on ND 3.x".
    Factual errors / stale claims found:
    - release-notes.md: table stops at 3.2 "2024-Q3"; all links are "#"; quarter
      dates not verified against Cisco; no 4.1/4.2/4.3 rows; Applies-to says MDS/NX-OS.
    - operations/faq.md:20 "ND 3.1.x with NDFC 12.2.x is the current recommendation"
      and "cluster of 3 or 5 nodes": stale (4.x; 4.1 added 1-node/3-node pND
      ND-NODE-G5S/G5L; 4.3.1 deprecates 3-node vND large and 5-node vND app
      deployments for greenfield). ND 3.0/3.1/3.2 EoS/EoL notice posted 26-Aug-2026.
    - troubleshooting/escalation.md:102 sample output "Nexus Dashboard Fabric
      Controller 2.1.4" (NDFC versions are 12.x) plus "Multi-Site Orchestrator 3.2.1"
      running alongside NDO 3.5.2 (MSO-renamed-to-NDO co-residency: not verified).
    - troubleshooting/common-issues.md:180-183 sample "dcnm 14.1.1" and "ndfc 14.1.1"
      as separate ND apps, plus "ise 3.2.1" as an ND app: invented (no DCNM/NDFC 14.x;
      ISE-as-ND-app not verified, believed wrong). operations/common-issues.md:42 node version
      "14.1.2.1" also invented.
    - Inconsistent sample versions across pages (ND CLI v2.3.1.1a, v2.3.1.4a,
      v3.2.1.4a; ND 3.1.1/3.1.2/3.2.1.1a; NDFC 12.1.3/12.2.1/12.2.2; NDI 6.2.1/6.3.1).
    - deploy/index.md:234 sends readers to "the Cisco DCNM deployment guide" for NDFC
      fabric creation (DCNM past LDoS 2026-04-30).
    - `acs ...` CLI (acs system ntp, acs backup remote, acs upgrade start --version,
      acs network test, acs system resources) used on ~17 pages: not verified against
      Cisco docs; Phase B must check each verb against the ND CLI reference.
  - Cert research (2026-11-25): No Nexus-Dashboard or SAN-specific Cisco cert exists
    (300-625 DCSAN retired 2023-04-19, per coordinator). Nexus Dashboard is named
    explicitly in DCCOR v1.2, DCID v1.2 and DCIT v1.2 blueprints (verified via PDF):
    - 350-601 DCCOR v1.2 (120 min): 1.9 infra monitoring incl. "Cisco Nexus
      Dashboard"; 1.10 network assurance / streaming telemetry; 1.11 "Describe the
      capabilities and features of Nexus Dashboard"; 3.4 storage monitoring with
      SPAN and Nexus Dashboard; 3.1 FC (FCID, zoning, FCNS, NPV/NPIV, VSAN) as the
      SAN fabric content ND manages; 3.3 software updates (disruptive/non, EPLD);
      4.2.d evaluate Nexus Dashboard as automation/orchestration tech.
    - 300-610 DCID v1.2 (90 min; 35 Net/25 Compute/20 Storage/20 Automation): 1.7.c
      centralized management and monitoring such as Nexus Dashboard; 4.4 evaluate
      automatic network deployment using Nexus Dashboard.
    - 300-615 DCIT v1.2 (90 min; 25/25/15 Storage/15 Automation/20 Mgmt&Ops): 5.2
      troubleshoot integration of centralized mgmt such as Nexus Dashboard and
      Intersight; 5.1 firmware upgrades/interoperability; 3.1-3.2 FC troubleshooting
      (buffer-credit starvation, NPV/NPIV, VSAN, FCID, zoning); 5.3 AAA/RBAC,
      fabric binding, MACsec.
    Current product: Nexus Dashboard 4.3.1 (4.3.1.175, available 2026-08-22) is the
    highest release on cisco.com; 4.2.1 (RN 2026-03-12), 4.1.1g (2025-08-13). From
    4.1.1 the platform and services are "unified into a single product"; upgrade
    paths are from ND 3.2.2 or 4.1.1. Standalone NDFC RN list tops at 12.2.1 on the
    series page (later 12.2.x patch numbers not verified).
    Sources (primary, vendor):
    https://learningcontent.cisco.com/documents/marketing/exam-topics/350-601-DCCOR-v1.2.pdf
    https://learningcontent.cisco.com/documents/marketing/exam-topics/300-610-DCID-v1.2.pdf
    https://learningcontent.cisco.com/documents/marketing/exam-topics/300-615-DCIT-v1.2.pdf
    https://www.cisco.com/c/en/us/support/data-center-analytics/nexus-dashboard/series.html
    https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/release-notes/cisco-nexus-dashboard-release-notes-431.pdf
    https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/release-notes/cisco-nexus-dashboard-release-notes-411.pdf
    Target bar: 350-601 DCCOR v1.2 ND objectives (1.9-1.11, 3.4, 4.2.d) + DCIT 5.2 +
    DCID 1.7.c/4.4, taught on Nexus Dashboard 4.x (4.3.1) unified, with 3.2 as legacy.
  - Gap vs blueprint (pages mentioning each term, out of 31): Zero coverage: ND 4.x /
    unified product (0), NPV/NPIV (0), FCID/FCNS (0), buffer credits (0), Ansible (0),
    Terraform (0), MACsec/fabric binding (0). Thin: POAP 1, Intersight 1, Connected
    TAC/tech-support 1, ISSU/EPLD/image mgmt 1, SAN Insights/Analytics 2, VXLAN EVPN 2,
    device-alias 3, templates 4, persistent IP/data vs mgmt network 4, SAN fabric 5,
    VSAN 5, RBAC 5, zoning 6, SPAN 6, NetFlow/flow telemetry 6, NDO 6. Adequate:
    telemetry 14, NDFC 17, Insights 20, backup 19, anomaly/assurance 10, REST API 8,
    AAA 8 (MDS 31 is inflated by Applies-to lines; ~9 pages discuss MDS in body).
    Phase B should: (1) rebase the section on ND 4.3.1 unified (single install,
    unified RBAC/6 roles, unified fabric types, 1/3-node pND G5, vND cluster
    types + 4.3.1 deprecations, upgrade from 3.2.2/4.1.1) with 3.x as legacy +
    EoL note; (2) rewrite release-notes.md with real 3.0-4.3.1 rows and links;
    (3) fix the invented versions (NDFC 2.1.4, dcnm/ndfc 14.1.1, ise-as-app, MSO+NDO)
    and normalise samples; (4) verify every `acs` verb against Cisco docs; (5) add SAN
    workflow pages on ND (SAN fabric create, zoning/device-alias, VSAN, NPV/NPIV
    visibility, SAN Insights, buffer-credit/slow-drain views) mapped to DCCOR 3.1/3.4
    and DCIT 3.1-3.2; (6) add automation page (ND REST API, Ansible collections (names not verified),
    Terraform, POAP) for DCCOR 4.2.d/DCID 4.4; (7) add DCIT-5.2-style integration
    troubleshooting (ND<->switch discovery, Intersight/Connected TAC); (8) fix
    Applies-to lines to "Nexus Dashboard 4.x (3.2 legacy)".
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered these 8 items, none
    touched docs/). Queue file only.

### Security
- [x] security/certificates
  - Audit (2026-11-25): 29 pages, 5,103 lines; no product subdirs (Venafi/CyberArk live
    under security/products/ and are separate queue items). Subdirs architecture/
    (how-it-works, integrations, design-standards, ports), deploy/pki-deployment,
    learning-path/, operations/ (backup-restore, certificate-trust, cli-reference,
    health-checks, install-upgrade, procedures, scripts, faq), security/ (access-control,
    authentication, encryption, hardening), troubleshooting/ (common-issues, diagnostics,
    escalation, known-issues), release-notes. Biggest: procedures 603, diagnostics 535,
    backup-restore 445, cli-reference 364. "Applies to": 6 lines -- 2x "All products
    (Security)", 1x "Windows Server 2019 / 2022 CA role", 1x "Microsoft ADCS, Let's
    Encrypt, general TLS/PKI", 1x "Microsoft ADCS / Venafi TPP / Let's Encrypt / ACME",
    1x "Linux (RHEL/Ubuntu) / Windows Server / OpenSSL 3.x / ADCS". Version mentions:
    Windows Server 2022 (2), 2019 (1), 2008 R2 (1, template compatibility), OpenSSL 3
    (1), TLS 1.3 (7), TLS 1.2 (1). Scope is enterprise/internal PKI ops: ADCS two/three-
    tier hierarchy, CDP/AIA, CRL/OCSP, auto-enrollment, openssl/certutil/keytool, ACME/
    Let's Encrypt, Venafi TPP API. Strengths: CRL 24 pages, ADCS 21, chain/intermediate
    17, OCSP 14, ACME 14, PEM/DER 14, X.509 13, autoenrollment 12, CSR 11, SAN 11,
    CDP/AIA 11, HSM 11, Let's Encrypt 11; 24/29 pages carry a diagram. No exam content.
    Factual errors spotted: (1) operations/faq.md:28 says public TLS max is "397 days
    (browser requirement since 2020)" -- wrong since 2026-03-15 (CA/B BR: 200 days now,
    100 days from 2027-03-15, 47 days from 2029-03-15, ballot SC081). (2) release-
    notes.md:24 claims "2024-Q4 -- 90-day max validity enforcement" -- no such rule
    exists; the whole version table (2022-2024 rows, links to "#") looks invented and
    should be replaced with a real WebPKI-rules timeline (SC063 OCSP-optional 2024-03-15,
    SC081 schedule). (3) troubleshooting/diagnostics/index.md:138-141 sample shows a
    Let's Encrypt "R3"-issued wildcard with "247 days remaining" -- impossible: LE
    certs are 90 days (or 6-day opt-in). (4) operations/faq.md "How do I check the
    current Certificate Management version?" answer is a cert-dates command (nonsense
    Q/A from a template). (5) learning-path/health-checks lean on OCSP; BR now makes
    OCSP optional for public CAs and requires CRLs -- revocation pages should say so.
  - Cert research (2026-11-25): No vendor-neutral exam is PKI-specialist; no current
    Microsoft exam covers AD CS. Verified AZ-802 "Administering Windows Server" study
    guide (successor to AZ-800/801): 7 domains (AD DS 20-25%, hybrid 10-15%, VMs 10-15%,
    networking 10-15%, storage 15-20%, secure WS 10-15%, monitor/troubleshoot 15-20%)
    with zero AD CS/PKI/certificate objectives -- not a fit. Exam anchor chosen:
    CompTIA Security+ SY0-801 (V8). Verified on comptia.org V8 page: launched November
    17, 2026; max 90 questions (MCQ + performance-based); 90 minutes; pass 750 on
    100-900; English; retirement "estimated 3 years after launch"; SY0-701 (V7, launched
    2023-11-07) retires June 11, 2027 (English) / Aug 13, 2027 (JA/PT/ES/TH). Domains
    (objectives PDF "Document Version 2.0"): 1.0 General Security Concepts 16%, 2.0
    Threats/Vulns/Attacks 24%, 3.0 Security Architecture 19%, 4.0 Security Operations
    27%, 5.0 Program Mgmt & Oversight 14%. PKI lives in obj. 1.3 "Explain the importance
    of using appropriate cryptographic solutions": PKI (public key, private key, key
    escrow); Certificates (CAs, CRLs, OCSP, self-signed, third-party, root of trust, CSR
    generation, wildcard); Encryption (protocols, symmetric, asymmetric, levels full-disk/
    partition/file/volume/database/record, transport, key exchange, algorithms, key
    length); digital signatures; salting; tools; obfuscation; hashing algorithms. Also
    4.1 lists code signing and 802.1X. V8 objectives do NOT list HSM, TPM, OCSP stapling,
    pinning or certificate transparency. Security+ is therefore a floor, far below the
    KB's ADCS depth. DigiCert "Digital Trust Professional" (3 free self-paced courses:
    DNS/PKI/TLS Fundamentals, no exam stated) and "Digital Trust Solutions Engineer"
    (4 product Technical Professional certs, proctored) are vendor-product credentials,
    not chosen. Keyfactor/Sectigo person-certifications: not verified (none found in
    search). (ISC)2 CISSP crypto domain: not verified (not fetched).
    Expert-depth fallback bar (verified): CA/Browser Forum TLS Baseline Requirements
    v2.3.1 (dated 4-Oct-2026): RFC 3647 structure (naming, identity/domain validation
    3.2.2, CAA, lifecycle ch.4 incl. revocation reasons/CRL/OCSP, key sizes 6.1.5 incl.
    P-256/P-384/P-521); validity schedule 398 -> 200 days (2026-03-15) -> 100 days
    (2027-03-15) -> 47 days (2029-03-15) with matching DCV-reuse cuts (SC081, adopted
    2025-04-11); SC063 made OCSP optional and CRLs mandatory (effective 2024-03-15).
    NIST SP 800-57 Part 1 Rev. 5 (May 2020; page shows no superseding notice): key
    management lifecycle, cryptoperiods, key states, protection. Microsoft AD CS docs
    (CA roles, web enrollment, Online Responder, NDES, TPM key attestation, CEP/CES,
    ML-DSA post-quantum signing support) for the internal-PKI depth.
    Sources (primary, vendor):
    https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-802
    https://www.comptia.org/en/certifications/security/
    https://www.comptia.org/en/certifications/security/v7/
    https://www.comptia.org/en/certifications/security/v8/
    https://lecbyo.files.cmp.optimizely.com/download/77f3bd3223ac11f180820e495f189928
    https://www.digicert.com/digital-trust-certification
    https://raw.githubusercontent.com/cabforum/servercert/main/docs/BR.md
    https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final
    https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/active-directory-certificate-services-overview
    https://letsencrypt.org/docs/faq/
    Target bar: Security+ SY0-801 obj. 1.3 fully covered as the floor, plus expert depth
    = CA/B BR v2.3.1 lifecycle/validity rules + NIST SP 800-57 Pt1 r5 key management +
    full AD CS role-service coverage (incl. NDES/CEP/CES, key archival, PQC).
  - Gap vs blueprint (pages mentioning each term, out of 29): Zero coverage: CAA,
    S/MIME, post-quantum/ML-DSA, ADCS attack paths (ESC1-ESC16/Certipy), name
    constraints, CLM as a discipline, cryptoperiod, key exchange/ECDHE/forward secrecy,
    salting, RFC 5280, ACME Renewal Info (ARI), SSH certificates, the 200/100/47-day
    WebPKI schedule (the 2 "47 days" hits are sample output). Thin: CEP/CES 1, key
    archival/recovery 1, key escrow 1, self-signed 1, TPM 1, CP/CPS 1, delta CRL 1,
    RFC 8555 1, NDES/SCEP 2, DV/OV/EV 2, JKS 2, digital signatures 2, TLS 1.3 2,
    PKINIT/smart card 2, CA/B Forum BR 3, NIST 3, ECC/ECDSA 3, cert-manager 3, symmetric/
    AES 3, root of trust 3, key usage/EKU 4, certbot 4, PKCS#12 4, wildcard 4, Vault 4,
    CRL reason codes 4, CT logs 5, mTLS 5, code signing 5, key ceremony 5.
    Phase B should: (1) fix the 5 factual errors above (FAQ 397-day claim, invented
    release-notes table, impossible LE sample, nonsense version Q/A, OCSP-optional
    note); (2) add a WebPKI rules page: BR structure, DV/OV/EV, CAA, CT, SC081 validity/
    DCV-reuse schedule, SC063 CRL-vs-OCSP, and the automation implications (ACME, ARI,
    6-day LE certs); (3) add crypto-fundamentals page mapped to Sec+ 1.3: symmetric vs
    asymmetric, key exchange/ECDHE/PFS, hashing/salting, digital signatures, key length,
    encryption levels, key escrow, self-signed vs third-party, root of trust; (4) add
    NIST SP 800-57 key-management page (key states, cryptoperiods, HSM/TPM protection,
    archival/recovery, compromise handling); (5) deepen ADCS: CEP/CES, NDES/SCEP, key
    archival/KRA, CP/CPS, name constraints, template security and ESC attack-path
    hardening, PKINIT/smart-card logon, ML-DSA PQC; (6) add S/MIME, SSH-certificate and
    code-signing coverage; (7) add a Security+ obj.-1.3-mapped exam-prep page with
    practice questions plus a BR/800-57 expert self-check.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered these 8 items, none
    touched docs/). Queue file only.
- [x] security/products/cyberark
  - Audit (2026-11-25): 27 pages, 3,885 lines, 21 subdirs (architecture/{how-it-works,
    integrations,design-standards}, deploy, learning-path, operations/{backup-restore,
    cli-reference,health-checks,install-upgrade,procedures,scripts}, security/
    {access-control,authentication,encryption,hardening}, troubleshooting/{common-issues,
    diagnostics,escalation}). Largest: backup-restore 403, cli-reference 335,
    diagnostics 308; 7 pages <=50 lines. "Applies to:" 20x "CyberArk PAM", 2x "PAS
    12.x", plus singletons "PAS / Privilege Cloud 13.x+", "PAM 13.x+", "PAM 12.x/13.x",
    "PAM (Self-Hosted) 12.x/13.x", "PAM - Vault, PVWA, CPM, PSM" (inconsistent; old
    "PAS" name). Scope is clearly SELF-HOSTED PAM: Vault 24/27, PVWA 24, CPM 21, PSM 20,
    PrivateArk 9, PACLI 4, dbparm.ini 3, DR Vault 14; Privilege Cloud only 3 pages.
    Versions: 13.2 (8, escalation/PACLI samples), 14.2/14.0/13.0/12.6 (release-notes
    only); 10.x hits are IP addresses. Suspect factual errors: release-notes.md table
    ("14.2 - PAM360 integration improvements" - PAM360 is not a CyberArk product name;
    "14.0 - CORA AI launch"; "12.6 - Conjur Cloud GA"; all links "#") looks fabricated -
    not verified against vendor release notes (docs.cyberark.com URL tried returned 404).
    operations/faq.md "CyberArk v13.x (Privilege Cloud)" - Privilege Cloud is SaaS, not
    versioned that way (not verified). No page mentions the 2026 rebrand to Palo Alto
    Networks "Idira" or the certification program change.
  - Cert research (2026-11-25): The CyberArk certification program (Defender PAM-DEF,
    Sentry PAM-SEN, Guardian, etc.) was RETIRED effective 2026-11-10 and moved into the
    Palo Alto Networks certification program at Pearson (registration freeze 11-11..
    11-23; PANW portal reopened 11-24). cyberark.com cert URLs now redirect to
    paloaltonetworks.com/idira; product is "Idira (formerly CyberArk)". Current PANW
    Idira PAM certs: PAM Self-Hosted Analyst, PAM Self-Hosted Engineer, PAM SaaS
    Engineer (all "Specialist" level). TARGET: Palo Alto Networks Certified Privileged
    Access Manager Self-Hosted Engineer (deploy/install/configure/harden, HA focus) -
    matches the KB's self-hosted Vault/PVWA/CPM/PSM scope; companion: PAM Self-Hosted
    Analyst (day-to-day ops). Engineer blueprint (datasheet NOV2026, sums 100%):
    1 CPM 15% | 2 PAM Solution Integration (MFA/PKI/RADIUS/SAML auth; NTP, SMTP, LDAP,
    Syslog/SIEM) 20% | 3 Performance & Load Tuning (Safe/PSM recording retention;
    interval, concurrency, AllowedSafes) 11% | 4 PSM Install/Deploy/Hardening (sizing,
    recording storage, SIA, HTML5 Gateway) 15% | 5 PSM for SSH (maintenance users, MFA
    caching) 10% | 6 Web Access UI (PVWA) deploy, hardening, LB, REST API 13% | 7 Vault
    install/deploy/hardening 16%. Analyst blueprint (sums 100%): Account Onboarding 18 |
    Application Mgmt 10 | Maintenance & Troubleshooting 10 | Password Config & Mgmt 25 |
    Security & Audit 17 | Session Mgmt Config 10 | User Mgmt (Vendor PAM/Remote Access)
    10. Format: Specialist-level price $250 USD (may vary by country); English only, +30
    min ESL extension; multiple choice, matching, ordering items; scaled passing score
    860 of 300-1000 (all PANW exams); valid 2 years, recertify by retaking in the 6
    months before expiry; legacy CyberArk vouchers accepted. Question count and
    duration: not verified (not on page/datasheet/FAQ/handbook). Legacy-to-new exam
    equivalency (e.g., PAM-SEN -> SH Engineer): not verified - Pearson says "will be
    published shortly". Engineer prep ILT: "Idira PAM Self-Hosted Install and Configure".
    Sources (primary, vendor): https://www.pearsonvue.com/us/en/cyberark.html ;
    https://www.cyberark.com/services-support/technical-education/cyberark-certification/
    (redirects to paloaltonetworks.com/idira) ;
    https://www.paloaltonetworks.com/services/education/certification ;
    https://www.paloaltonetworks.com/services/education/palo-alto-networks-pam-sh-engineer
    ; .../palo-alto-networks-pam-sh-analyst ; .../palo-alto-networks-pam-saas-engineer ;
    https://www.paloaltonetworks.com/content/dam/pan/en_US/assets/pdf/datasheets/
    education/pam-sh-engineer-datasheet.pdf ; .../pam-sh-analyst-datasheet.pdf ;
    .../certification-faq.pdf ;
    https://www.paloaltonetworks.com/content/dam/pan/en_US/assets/pdf/ebooks/
    panw-certification-handbook.pdf ; https://www.pearsonvue.com/us/en/paloaltonetworks.html
    Target bar: pass PANW Certified PAM Self-Hosted Engineer (7 domains, 860/1000), with
    Analyst-blueprint ops topics covered as the foundation layer.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: HTML5
    Gateway 0, Secure Infrastructure Access/SIA 0, MFA caching 0, PSMP maintenance users
    0, Distributed Vaults 0, logon account 0, time-of-use restrictions 0, loosely
    connected devices 0, Remote Access/Vendor PAM 0, Secrets Hub 0, PTA 0, Idira
    rebrand/new cert program 0. Thin: Privilege Cloud 3, PSM for SSH 6, Master Policy 5,
    reconcile 5, dual control/split workflow 4, onboarding rules/bulk upload/pending
    accounts 4, discovery 1, Plugin Generator/connection components 5, SAML 1, PKI 2,
    NTP 2, SMTP 2, load balancing 2, sizing/storage requirements 2, interval/
    concurrency/AllowedSafes 4, Marketplace platforms 2, SSH keys 3, recording Safe 1,
    live monitoring/termination 2, System Health 3, Secure Tunnel/connectors 3.
    Reasonable: Vault 24, PVWA 24, CPM 21, PSM 20, Platform 20, Safe 19, recording 15,
    LDAP 15, DR 14, REST API 11, hardening 10, PrivateArk 9.
    Phase B should: (1) fix/replace the fabricated release-notes table and normalise
    "Applies to:" to "Idira (formerly CyberArk) PAM Self-Hosted 14.x" after verifying
    current versions; add rebrand note; (2) add per-domain pages for the Engineer
    blueprint: CPM sizing/placement/install/hardening; PSM sizing + recording-storage
    math, PSM post-install, HTML5 Gateway, SIA; PSMP install, maintenance users, MFA
    caching; PVWA install, hardening, load balancing, REST API; Vault install +
    post-install hardening; auth integration (MFA, PKI, RADIUS, SAML) and NTP/SMTP/
    Syslog/SIEM; performance tuning (retention, CPM Interval/MaxConcurrent/AllowedSafes);
    (3) cover Analyst ops topics: discovery + onboarding rules/bulk upload, Master Policy
    workflows (dual control, exclusive/one-time, split workflow, time-of-use), platform
    management (duplication, linked logon/reconcile accounts, usages, loosely connected,
    Marketplace), recording Safes, reports, Vendor PAM; (4) expand the 7 sub-50-line
    pages; (5) add a cert page with blueprint mapping, $250, 860/1000, 2-yr validity.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered these 8 items, none
    touched docs/). Queue file only.
- [x] security/products/venafi
  - Audit (2026-11-25): 26 pages, 3,523 lines, 20 subdirs (architecture/{design-
    standards,how-it-works,integrations}, operations/{backup-restore,cli-reference,
    health-checks,install-upgrade,procedures,scripts}, security/{access-control,
    authentication,encryption,hardening}, troubleshooting/{common-issues,diagnostics,
    escalation}, learning-path). "Applies to:" tally: 21 "Venafi TLS Protect",
    2 "Venafi Trust Protection Platform", 1 "TPP 22.x+", 1 "TPP 22.x / 23.x",
    1 "TLS Protect (TPP) on Windows Server". KB is SELF-HOSTED TPP (Windows/IIS/SQL,
    policy tree, engines); SaaS appears only as side mentions (VaaS 14 hits, "TLS
    Protect Cloud" 8). Versions: TPP 22.x (8 hits), 23.4 (1); release-notes table
    stops at 24.3 with placeholder "#" links. Zero use of current names (Trust
    Protection Foundation, Certificate Manager - Self-Hosted, Palo Alto Networks);
    the 9 "CyberArk" hits are about CyberArk PAM vaulting break-glass creds, not the
    rebrand. Suspected errors: (1) security/authentication + access-control describe
    "built-in roles: Policy Master, Certificate Manager, Approver" (6 "Policy Master"
    hits) - the 26.2 doc TOC shows a "Master Admin" role plus object-level
    permissions and no "Policy Master" topic; verify and rewrite in Phase B.
    (2) release-notes.md version summaries (e.g. "23.2 - machine identity firewall",
    "24.3 - TLS Protect Cloud improvements" on a TPP page) not verified against
    vendor release notes; look generated. (3) Version table is ~5 releases stale.
  - Cert research (2026-11-25): NO current certification exists for this product.
    Naming chain (verified): Venafi Trust Protection Platform / TLS Protect ->
    CyberArk Certificate Manager, Self-Hosted -> Palo Alto Networks "Trust
    Protection Foundation" (26.2 readme: "This product was formerly named Venafi
    Trust Protection Platform"; docs versions 25.1, 25.3, 26.1, 26.2). Certificate
    Manager - Self-Hosted, SSH Manager and Code Sign Manager (ex-CodeSign Protect)
    are products on that foundation. SaaS line (Venafi TLS Protect Cloud/VaaS ->
    CyberArk Certificate Manager SaaS) is now "Next-Gen Trust Security (NGTS)".
    CyberArk brand itself is now "Idira by Palo Alto Networks" (cyberark.com
    certification/training URLs redirect to paloaltonetworks.com/idira). PANW
    certification catalog lists 23 certs (PAM SH Analyst/Engineer, PAM SaaS, EPM,
    IAM, NetSec, Cortex, etc.) - none for certificate/machine identity. PANW ILT
    catalog Idira courses are PAM SH Admin, PAM SH Install & Configure, PAM SaaS,
    EPM only - no Certificate Manager course. Legacy Venafi training site
    (university.venafi.com) no longer resolves. Fallback bar = official 26.2 doc
    set chapter list (extracted from the docs' MadCap TOC data file).
    Sources (primary, vendor):
    https://docs.paloaltonetworks.com/trust-protection-foundation/Docs/26.2/TopNav/Content/Release-Documents/Readme.php
    https://docs.paloaltonetworks.com/trust-protection-foundation/Docs/26.2/TopNav/Data/Tocs/TopNav_TOC_for_products.js
    https://docs.paloaltonetworks.com/trust-protection-foundation/Docs/26.2/TopNav/Data/Tocs/TopNav_TOC_for_products_Chunk0.js
    https://docs.paloaltonetworks.com/trust-protection-foundation/
    https://www.paloaltonetworks.com/network-security/next-gen-trust-security/certificate-manager
    https://www.paloaltonetworks.com/services/education/certification
    https://www.paloaltonetworks.com/services/education/ilt
    https://www.cyberark.com/certification/ (-> paloaltonetworks.com/idira)
    https://www.cyberark.com/services-support/training (-> paloaltonetworks.com/idira)
    https://training.cyberark.com/ (-> learn.paloaltonetworks.com, JS-only)
    Target bar: No exam - expert bar = Trust Protection Foundation 26.2 docs:
    Platform (Install/Upgrade, Administration, Server Agent, Reporting, Log Server,
    Macro guides) + Certificate Manager (Certificate Management Guide 16 chapters,
    CA & Hosting Platform Integration Guide, Troubleshooting) + REST APIs (Auth
    REST, Web SDK).
  - Gap vs blueprint (pages mentioning each term, out of 26): Zero coverage:
    onboard discovery, EST enrollment, application/device objects, system
    encryption keys (software/HSM key storage), custom fields, credential objects,
    macros, Venafi Support Console (VSC), Venafi Operational Certificate (server
    agent client auth), Trust Protection Foundation/Certificate Manager -
    Self-Hosted naming. Thin: SCEP 1, ACME 3, work/client groups 1, dashboards 1,
    SSO/SAML 1, lost certs/root trust 1, Auth REST/OAuth tokens 2, disaster
    recovery 2, adaptable drivers 2, HSM 4, network discovery 5, server agent 7,
    provisioning/installation 7. Adequate: policy folders 19, workflow/approval 15,
    Web SDK/REST 15, MS ADCS 13, public CAs 13, engines 13, reports 10, vcert 9,
    validation 8, CA templates 7, log server/notifications 7. Phase B should:
    rename to "Palo Alto Networks Trust Protection Foundation / Certificate Manager
    - Self-Hosted (formerly Venafi TPP)" with 26.x Applies-to; rebuild release-notes
    from 25.1-26.2 readmes (+ deprecated features page); verify/fix the RBAC model
    (Master Admin + object permissions vs "Policy Master"); add pages for
    discovery (network + onboard), enrollment protocols (SCEP/EST/ACME), app
    objects + certificate installation/drivers, system encryption keys + HSM,
    Server Agent (VOC, client groups, work), custom fields + credentials, Auth
    REST tokens/API integrations, DR operations, VSC, macros/notification rules.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered these 8 items, none
    touched docs/). Queue file only.

### Storage — Ceph
- [x] storage/products/ceph
  - Audit (2026-11-25): 27 pages, 9,669 lines, 22 subdirs (architecture/{how-it-works,
    integrations,design-standards}, deploy, learning-path, operations/{procedures,
    backup-restore,health-checks,install-upgrade,scripts,cli-reference}, security/
    {encryption,hardening,access-control,authentication}, troubleshooting/{diagnostics,
    escalation,common-issues}). "Applies to:" tally: Ceph Reef / Squid x17, "Red Hat
    Ceph Storage · Upstream Ceph" x6, Ceph 18.x (Reef) x2, Reef/Squid x1, Reef/Quincy
    x1. Version mentions: Reef 34, Quincy 37, Squid 21, Octopus 10, Pacific 12,
    Nautilus 5, RHCS 5/6/7 x1 each; Tentacle 0, Umbrella 0, RHCS 8/9 0, "IBM Storage
    Ceph" 0. Focus is upstream cephadm (cephadm on 20/27 pages) with light RHCS nods.
    Factual errors spotted:
    (1) operations/install-upgrade/index.md version table calls Squid 19 "Current
    development, EOL TBD" and Reef 18 "Current stable (LTS)". Per docs.ceph.com,
    Reef is now an archived release, Squid is near EOL (est. 2026-12-02), and
    Tentacle 20 (20.2.5) and Umbrella 21 (21.2.0, 2026-10-28) are the active
    releases. Neither is in the table.
    (2) The same page says "Pacific -> Reef requires an intermediate Quincy upgrade".
    Not verified this session; upstream's skip-one-release upgrade rule should be
    checked before this line is kept.
    (3) deploy/index.md says "Reef = current stable" but the curl fetches cephadm from
    the quincy branch, which is both stale and inconsistent.
    (4) release-notes.md tops out at 18.2 Reef. Its Released dates and "RGW multi-site
    active-active" as a Reef headline look doubtful (multisite predates Reef), and all
    links are placeholders (#).
    (5) troubleshooting/escalation/index.md calls RHCS 6 (Quincy) and RHCS 7 (Reef)
    "current; full support", but RHCS 8 and 9 exist and docs.redhat.com now defaults
    to RHCS 9 (9.1/9.2 docs are PDF only).
  - Cert research (2026-11-25): The candidate EX260 (Red Hat Certified Specialist in
    Ceph Cloud Storage) is RETIRED. The redhat.com EX260 URL now redirects to
    /retired-ex260-... titled "Retired - Red Hat Certified Specialist in Ceph Cloud
    Storage exam". That page still shows the full objective list, a 3-hour
    performance-based format and CL260 as prep. No retirement date is shown (not
    verified). The CL260 and CL261 English pages return 404. The certification page
    (rhcs-ceph-cloud-storage) still lists the skills and EX260 without a retired
    label. The Credly retired-badges collection lists only the older "Specialist in
    Ceph Storage Administration" (EX125), not Ceph Cloud Storage.
    RHCS version EX260 is based on: not verified. The page only says "most recent
    product version available" and the CL261 page that would state it is 404.
    May 2026 framework: the RH T&C FAQ says there are no changes to exam content,
    objectives, recommended training, price or proctoring. That statement covers
    live exams only and is moot for EX260, which is retired.
    Product ownership: Red Hat Ceph Storage still exists (lifecycle page lists
    RHCS 7/8/9, each with 36 months of Production Support). Engineering is IBM's:
    RHCS 9.0 release notes use IBMCEPH-* bug IDs and mention "upgrade to Tentacle",
    which implies RHCS 9 is Tentacle-based (not stated outright).
    IBM replacement credential: "IBM Storage Ceph Administrator" Credly badge,
    Intermediate level, earned by completing IBM DLP course SSCH1DG (IBM Storage Ceph
    Workshop: 3 days self-paced, 14-day labs, graded quizzes). It is a course badge,
    not a proctored exam. IBM's launch blog (2025-10-21) calls the Red Hat Ceph course
    "now-retired". SSCH1DG agenda: cephadm deploy and expand, dashboard, CLI and
    service specs, pools, OSDs and device classes, CephX, RGW, RBD + NVMe, CephFS,
    data protection and CRUSH, tune and troubleshoot, OpenStack/OpenShift
    integration.
    Upstream: Umbrella 21 (21.2.0, released 2026-10-28, est. EOL 2028-06-01),
    Tentacle 20 (20.2.5, est. EOL 2027-06-01), Squid 19 (19.2.7, est. EOL
    2026-12-02). Reef, Quincy and Pacific are archived.
    Sources (primary, vendor):
    https://www.redhat.com/en/services/training/ex260-red-hat-certified-specialist-in-ceph-cloud-storage-exam
    (redirects to the retired- URL),
    https://www.redhat.com/en/services/training/retired-ex260-red-hat-certified-specialist-in-ceph-cloud-storage-exam,
    https://www.redhat.com/en/services/certification/rhcs-ceph-cloud-storage,
    https://www.redhat.com/en/services/training/cl261-cloud-storage-with-red-hat-ceph-storage-with-exam
    (404), https://www.redhat.com/en/services/training/cloud-storage-red-hat-ceph-storage-cl260
    (404), https://www.redhat.com/en/services/training-and-certification/faq,
    https://www.redhat.com/en/blog/validate-targeted-expertise-major-updates-red-hat-certification,
    https://www.credly.com/organizations/red-hat-inc/collections/retired-red-hat-certifications/badge_templates(.json),
    https://www.credly.com/org/ibm/badge/ibm-storage-ceph-administrator,
    https://community.ibm.com/community/user/blogs/upendra-rajan/2025/10/21/ceph-training-from-ibm,
    https://access.redhat.com/support/policy/updates/ceph-storage,
    https://docs.redhat.com/en/documentation/red_hat_ceph_storage (-> /9),
    https://docs.redhat.com/en/documentation/red_hat_ceph_storage/9/html-single/9.0_release_notes/index,
    https://docs.ceph.com/en/latest/releases/
    Target bar: There is no live proctored Ceph exam. Use the last published EX260
    objective list as the task blueprint, modernised to cephadm/orchestrator on
    Tentacle 20 / RHCS 9 / IBM Storage Ceph, and add the SSCH1DG topics (service
    specs, device classes, NVMe-oF, OpenShift). A reader should be able to do every
    EX260 task hands-on from the KB.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: pg-upmap/
    balancer 0, NVMe-oF/iSCSI gateway 0, cephfs-mirror 0, stretch mode 0, mClock 0,
    RGW debug logging (debug_rgw) 0, RGW TLS/in-transit encryption (rgw_frontends ssl)
    0, persistent CephFS mount via fstab 0, IBM Storage Ceph 0, Tentacle/Umbrella 0.
    Thin: EC profile 1, device classes 1, rbd-mirror 1 (no pool vs image mode, no
    status), RBD export/import(-diff) 2, RBD clone/snap protect 2, rbd map 2,
    osd_memory_target 2, public/cluster network 2, Grafana 2, service specs 3,
    CephFS snapshots 3, ceph crash 3, alertmanager 3, RADOS namespaces 4, ceph-volume
    4, CRUSH rules 4, recovery tuning (osd_max_backfills etc.) 4, s3cmd/awscli 4,
    Swift CLI/subusers 4, ganesha/NFS 5, multisite 5, erasure 5, OpenStack
    Glance/Cinder 5, deep-scrub 5, pg autoscaler 6, quotas 6. Solid: OSD 26, PGs 23,
    RGW 23, RBD 22, MON quorum 21, cephadm 20, CephFS 19, MDS 16, upgrade 16,
    orchestrator 15, health 14, CRUSH 12, cephx 12, pools 12, S3 12.
    Phase B should:
    (a) fix the version table, release notes, the deploy cephadm URL and the RHCS
    escalation lines to Tentacle/Umbrella and RHCS 8/9, and add an RHCS / IBM
    Storage Ceph <-> upstream mapping, citing sources;
    (b) write one hands-on lab per EX260 objective group: restricted cephx clients
    (pool/namespace caps); EC profile + pool + upload; RBD create/map/snap/clone/
    export-diff/import-diff; one-way rbd-mirror in pool and image mode + status;
    RGW deploy, multisite, S3 and Swift users, NFS export of buckets, in-transit TLS;
    CephFS create, fstab mount, quotas, snapshots; CRUSH bucket hierarchy + rules
    + pg-upmap/balancer; full/nearfull ratios; scrub, recovery and memory tuning;
    debug_rgw; Glance/Cinder RBD backends;
    (c) add SSCH1DG-era topics: service specs, device classes, NVMe-oF gateway,
    stretch mode, mClock, cephfs-mirror and ODF/Rook integration;
    (d) record that EX260 is retired and point readers to the IBM SSCH1DG badge as
    the current vendor credential.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered these 8 items, none
    touched docs/). Queue file only.

### Storage — Dell
- [x] storage/products/dell/apex-storage-as-a-service
  - Audit (2026-11-25): 26 pages, 4,215 lines, 5 subdirs (architecture, operations,
    security, troubleshooting, learning-path) + index + release-notes. Content is
    skewed: scripts.md 1,354 + cli-reference.md 661 + diagnostics.md 449 +
    escalation.md 357 = 67% of lines; 12 pages are <60 lines. "Applies to:" 21x
    "APEX Storage-as-a-Service", 2x "Dell EMC Storage" (stale brand), 2x "Dell APEX
    Block/File/Object Storage", 1x "(block storage)". Names used: APEX Console (19
    pages), CloudIQ (18), PowerStore (15), PowerFlex (12), PowerScale (10), PowerMax
    (2); "APEX Data Storage Services" (Dell's documented name) appears on 0 pages.
    FLAGS: (1) CloudIQ is presented as current; Dell support now calls it "Dell AIOps
    (formerly CloudIQ)" / "APEX AIOps" (0 KB pages say AIOps). (2) release-notes.md
    lists invented-looking versions ("Apex STaaS 2024.3 PowerMax NVMe tier", "2022.3
    PowerScale object tier") with "[Release Notes](#)" dead links; ADSS is a
    service, not a versioned product - not verifiable, treat as fabricated. (3)
    cli-reference/scripts assert api.dell.com OAuth2 token URL + console.dell.com +
    cloudiq.apis.dell.com REST paths - not verified against any Dell API doc. (4)
    Section ignores the public-cloud line (APEX Block/File Storage for AWS/Azure,
    APEX Navigator for Multicloud Storage): 0 pages.
  - Cert research (2026-11-25): NO current Dell Proven Professional exam covers APEX
    storage-as-a-service. Dell Learning "Certification and Badges" page (fetched,
    82 exam codes) lists only APEX Cloud Platform achievements (D-AX-DY-A-00 Azure,
    D-AX-RH-A-00 OpenShift) - compute/HCI, not storage; no APEX Data Storage
    Services / APEX Console / APEX Block or File Storage exam. Feb-2024 exam
    transformation PDF: zero "APEX" hits. Nearest adjacencies checked: D-CS-DS-23
    Cloud Services Design (vendor-neutral cloud strategy; 7 domains, 0 APEX
    mentions) - not a fit; D-PWF-OE-00 PowerFlex Operate (11/26/24) has one
    objective "Describe PowerFlex with APEX" + APEX AIOps Observability - too thin.
    Product status: dell.com/support manuals still publish "Dell APEX Data Storage
    Services" (Roles & Responsibilities for Customer-managed / Dell-managed
    deployments; Remote Access Planning for Dell-managed On-Prem and Colocation) with
    APEX Console + CloudIQ tasks and no EOL notice (revision dates not shown).
    Dell blog 2025-10-22 markets "Dell APEX Infrastructure" (subscription +
    pay-per-use) - storage scope/ADSS relationship not stated. Public cloud: APEX
    Navigator for Multicloud Storage service guide covers APEX Block Storage for AWS
    and APEX File Storage for AWS (US only, 90-day eval); InfoHub Block-for-AWS paper
    says purchasable on AWS Marketplace. NOT VERIFIED: "Flex on Demand" current
    naming and any ADSS rename/retirement (dell.com/dt marketing pages return 403 to
    curl and WebFetch); APEX File Storage for Azure GA (only a Microsoft
    preview-announcement result, not fetched).
    Sources (primary, vendor):
    https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges.html
    https://learning.dell.com/content/dell/en-us/home/training/apex-training.html
    https://learning.dell.com/content/dam/dell-emc/documents/en-us/Dell%20Technologies%20Proven%20Professional%20Exam%20Updates.pdf
    https://learning.dell.com/content/dam/dell-emc/documents/en-english/D-CS-DS-23_Cloud_Services_Design_Exam.pdf
    https://learning.dell.com/content/dam/dell-emc/documents/en-us/Dell_PowerFlex_Operate_Exam_Description.pdf
    https://www.dell.com/support/manuals/en-us/apex-data-storage-service/roles_response_cust_mgmd_adss_pub/block-storage-activities?guid=guid-657a6276-bae2-4a82-8f73-4f2f9c2f7051&lang=en-us
    https://www.dell.com/support/manuals/en-us/apex-navigator-multi-cloud-storage/apex_nav_multicloud_serviceguide_pub/introduction?guid=guid-9dee03df-6b8a-43f0-96d3-2b99cb7e9e79&lang=en-us
    https://www.dell.com/en-us/infohub/articles/dell-apex-block-storage-for-aws
    https://www.dell.com/support/product-details/en-us/product/cloud-iq/resources/articles
    https://www.dell.com/en-us/blog/transform-your-it-subscription-meets-pay-per-use/
    Target bar: no exam exists - fallback = Dell product doc set: ADSS Roles &
    Responsibilities (Customer- + Dell-managed), ADSS Remote Access Planning (SCG,
    Dell Management Stack, ports/firewall), APEX Navigator for Multicloud Storage
    service guide + InfoHub APEX Block Storage for AWS; underlying-platform depth
    via D-PST-OE-23 PowerStore Operate / D-PWF-OE-01 PowerFlex Operate (both listed).
  - Gap vs blueprint (pages mentioning each term, out of 26): Zero coverage: "Data
    Storage Services" 0, Dell Management Stack 0, virtual gateway 0, AIOps 0, APEX
    Navigator 0, Block/File Storage for AWS/Azure 0, Flex on Demand 0, Terraform 0.
    Thin: customer-managed 2, colocation/Equinix 1, AWS 1, Azure 2, APEX
    Infrastructure 1, replication 4, SAML/SSO 4, MFA 4, firewall 5, Dell-managed 7.
    Adequate: APEX Console 19, CloudIQ 18 (stale name), PowerStore 15, subscription
    14, SCG 13, metering/billing 13, tier 13, PowerFlex 12, snapshot 11, committed
    capacity 10, SLA 10, PowerScale 10, burst 9, responsibilities 9.
    Phase B should: rename to Dell's documented "APEX Data Storage Services" and
    note the "APEX Infrastructure" umbrella (re-verify on dell.com first); replace
    CloudIQ with Dell AIOps (formerly CloudIQ); delete/rebuild release-notes.md
    (no fabricated versions); verify or remove api.dell.com/cloudiq API paths in
    cli-reference+scripts; add Dell- vs customer-managed responsibility matrix
    (block, file, backup target), colocation option, Remote Access Planning (SCG,
    Dell Management Stack, port table); add a public-cloud sub-area (APEX Navigator,
    Block Storage for AWS (PowerFlex-based, per InfoHub), File Storage for AWS,
    90-day eval, US-only); fix "Dell EMC Storage" Applies-to lines; thicken the 12
    sub-60-line pages.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered these 8 items, none
    touched docs/). Queue file only.
- [x] storage/products/dell/cloudiq
  - Audit (2026-11-25): 31 pages, 4,582 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting) + index + release-notes.
    "Applies to:" 21 CloudIQ, 7 Dell CloudIQ, 1 Dell CloudIQ SaaS, 1 CloudIQ (SaaS),
    1 CloudIQ / Secure Connect Gateway. Largest: operations/scripts.md (883),
    troubleshooting/escalation.md (459), diagnostics.md (416). RENAMED-PRODUCT FLAG:
    whole section presents "CloudIQ" as the current name; 0 pages mention "Dell
    AIOps", "APEX AIOps" or "Infrastructure Observability". Dell now sells it as
    "Dell AIOps (formerly CloudIQ)" (2024 interim name: APEX AIOps Infrastructure
    Observability). Accuracy flags: release-notes.md version table (2022.4-2024.4)
    has placeholder "(#)" links and is unverified; API examples use 3 different
    base URLs (api.cloudiq.dell.com, cloudiq.apis.dell.com/..., cloudiq.dell.com/
    auth/v1/token) - unverified, likely invented in part. OVERLAP: sibling
    storage/products/dell/dell-aiops (24 pages, 1,772 lines; 21 pages mention
    CloudIQ) covers the same product - Phase B should merge into ONE section
    (dell-aiops as canonical, cloudiq as redirect/"formerly" alias), not build
    two cert-grade sections.
  - Cert research (2026-11-25): NO current Dell Proven Professional exam covers
    CloudIQ/Dell AIOps. Checked 10 exam descriptions via pdftotext - 0 hits for
    "CloudIQ"/"AIOps": D-PST-OE-23 PowerStore Operate, D-PST-DY-23 PowerStore
    Deploy, D-PVM-OE-01 PowerMax Operate v2, D-PVM-DS-01 PowerMax Design v2,
    D-PSC-DY-23 PowerScale Deploy, D-PSC-DS-23 PowerScale Design (its 8%
    monitoring domain names InsightIQ/HealthCheck/SRS, not CloudIQ), D-PSC-MN-23
    (retirement notice), D-MSS-DS-23 Midrange Design, D-CIS-FN-01 Cloud Infra &
    Services Foundations v2; Proven Professional "Exam Updates" (as of 2024-02-05)
    lists no CloudIQ exam. Dell KB 000157827 (mod. 2026-05-04) states CloudIQ
    documentation "is limited to a white paper and on-line help"; no public user
    guide exists. Support manuals page lists only "Dell AIOps Collector Security
    Configuration Guide" (2026-07-14) and "CloudIQ Detailed Review" (2022-05-24).
    Fallback bar = current Dell white paper "Dell AIOps: A Detailed Review"
    (H15691.12, Jan 2026 per search snippet) + Collector Security Config Guide -
    BOTH PDFs returned HTTP 403 to curl and WebFetch, so their TOCs are NOT
    VERIFIED; scope below is from fetched Dell product FAQ + Dell blog only.
    A Dell Demo Center hands-on lab ITD-0511 "Dell AIOps (formerly CloudIQ)" was
    seen only in a search snippet (page requires sign-in) - not verified.
    Sources (primary, vendor): dell.com/en-gb/shop/dell-aiops/sl/aiops (name
    "Dell AIOps (formerly CloudIQ)", ProSupport/ProSupport Plus/ProSupport One
    entitlement, supported products incl. Connectrix/PowerSwitch/VxRail, AIOps
    Assistant, health/anomaly, cyber, sustainability);
    dell.com/support/product-details/en-uk/product/cloud-iq/resources/articles;
    dell.com/support/product-details/en-us/product/cloud-iq/resources/manuals;
    dell.com/support/kbdoc/en-us/000157827; dell.com/en-us/blog/ai-powered-it-
    from-reactive-to-proactive-with-dell-aiops/ (2025-12-15: AIOps Assistant,
    health scores, cyber risk, forecasting incl. SAN optics, carbon, mobile app,
    email digests, APIs/webhooks to Slack/ServiceNow/Ansible/Terraform);
    learning.dell.com exam PDFs listed above (all fetched + pdftotext'd).
    Target bar: no cert exists - expert bar = Dell AIOps Detailed Review
    (H15691.12) feature set + Collector security guide, fetch both before Phase B.
  - Gap vs blueprint (pages mentioning each term, out of 31): Zero coverage:
    Dell AIOps / APEX AIOps / Infrastructure Observability name (0), AIOps
    Assistant/GenAI (0), cybersecurity/vulnerability (0), ransomware (0),
    performance impact analysis (0), health-score categories (0), Connectrix (0),
    PowerSwitch (0), Terraform (0), Report Browser (0), custom reports (0).
    Thin: collector VM 2, misconfiguration 2, sustainability/carbon 2, Slack 2,
    Ansible 2, ProSupport entitlement 2, PowerEdge/OME 3, PowerProtect 3, roles
    3, email digest 3, mobile app 1, VxRail 1. Covered: SCG 14, REST API 15,
    forecast 14, health score 13, webhook 9, SupportAssist/SRS 8, anomaly 6,
    ServiceNow 6. Phase B should: (1) decide merge with dell-aiops and rename to
    "Dell AIOps (formerly CloudIQ)" everywhere; (2) obtain the H15691.12 PDF and
    Collector Security Config Guide (manual download if 403 persists) and rebuild
    against their TOC; (3) add cyber/vulnerability, AIOps Assistant, collector
    (VMware/Connectrix/PowerSwitch), Report Browser/custom reports, RBAC incl.
    DevOps role, sustainability pages; (4) verify or delete the API base URLs and
    the invented release-notes table.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered these 8 items, none
    touched docs/). Queue file only.
- [x] storage/products/dell/cod
  - Audit (2026-11-25): 21 pages, 2,911 lines, 4 subdirs (architecture 5p,
    operations 9p, troubleshooting 5p, learning-path 1p) + index + release-notes.
    Largest: operations/scripts 654, troubleshooting/escalation 433,
    troubleshooting/diagnostics 408, operations/cli-reference 303. Section has
    NO stable identity: "Applies to:" tally = 13x "Cloud for Desktop (COD)",
    4x "Dell Cloud Object Detachment", 2x "Dell PowerMax COD licensing", 1x
    "Dell Cloud on Demand (COD) / PowerMax Cloud on Demand", 1x "Dell PowerMax
    Capacity on Demand (COD)". Body content mostly describes PowerMax/VMAX
    license-gated pre-installed drives activated with a key file via
    SYMCLI/Unisphere (symlmf-style key import, SRP/disk-group capacity), but
    architecture/how-it-works.md also carries an unrelated "Object Storage
    Data Model" (buckets, namespaces, geo-replication) and a "30/90-day
    burst" sequence; FAQ claims PowerStore/Unity CoD licence menus.
    release-notes.md lists invented "COD 2.4-3.2" software versions (COD is
    not a versioned product). Flag for Phase B: mislabeled + partly
    hallucinated content; "Cloud for Desktop" and "Cloud Object Detachment"
    are not Dell storage offerings (no Dell source found for either).
    Overlap: sibling sections storage/products/dell/fod (Flex on Demand) and
    storage/products/dell/apex-storage-as-a-service cover the real Dell
    consumption programs; cod largely duplicates/confuses them.
  - Cert research (2026-11-25): NO current Dell certification covers "Capacity
    on Demand" or any consumption/licensing program. Dell Proven Professional
    catalog (learning.dell.com certification-and-badges, fetched) lists ~80
    exam codes; only APEX items are APEX Cloud Platform implementation
    (Azure/OpenShift), nothing for APEX Flex on Demand / pay-per-use. Nearest
    technical certs are PowerMax: D-PVM-OE-01 PowerMax Operate v2 (75 min
    ~40 Q + 45 min ~8 Q lab; domains: Storage Provisioning 24%, Business
    Continuity Admin 20%, Data Mobility 12%, Monitoring/Workload Planning 10%,
    Local/Remote Replication Concepts 10%, Solutions Enabler 10 10%,
    Unisphere 10 8%, Virtual Env 4%; requirements as of 2024-09-18),
    D-PVM-DS-01 PowerMax Design v2, D-PM-IN-23 Install, D-PM-MN-23
    Maintenance. pdftotext of all four PDFs: zero hits for "licens",
    "entitle", "on demand capacity" -> licensing/COD is not an exam topic.
    Offering status: "PowerMax Capacity on Demand" as a named current Dell
    program NOT VERIFIED (no Dell primary source found; dell.com returns 403
    to automated fetch). Dell's consumption program is now marketed as "Dell
    APEX Infrastructure" pay-per-use: the old en-us flex-on-demand.htm URL
    301-redirects to /dt/apex/subscriptions.htm -> /shop/apex/subscriptions/
    sl/apex-infrastructure (Wayback capture 2026-11-04). That page: "pre-
    deployed buffer capacity", "capped monthly billing at 85% of total
    installed capacity ... Available with Dell Flex on Demand for Storage,
    Data Protection, and VxRail. Dark sites, non-metered deployments ... not
    eligible. 85% billing cap excludes servers"; deployment + support are
    required. This is a COMMERCIAL/FINANCIAL program, not a technical product.
    Sources (primary, vendor):
      https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges.html
      https://education.dell.com/content/emc/en-us/home/certification-overview.html
      https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-PVM-OE-01-PowerMax_Operate_Exam_Description.pdf
      https://learning.dell.com/content/dam/dell-emc/documents/en-us/ExamDescriptionDellPowerMaxDesignv2ExamD-PVM-DS-01.pdf
      https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-PM-IN-23-Install_PowerMax_Exam.pdf
      https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-PM-MN-23-Maintenance_PowerMax_Exam.pdf
      https://web.archive.org/web/20261104004947id_/https://www.dell.com/en-us/shop/apex/subscriptions/sl/apex-infrastructure
        (archived Dell page; live dell.com 403 to curl/WebFetch)
    Target bar: no cert exists -> expert bar = Dell's own APEX Infrastructure /
    Flex on Demand program terms (commit vs buffer, metering, 85% cap,
    eligibility) + PowerMax licensing/eLicensing (LAC, Solutions Enabler
    license import) at D-PVM-OE-01 operator depth; recommend Phase B merge
    cod into dell/fod rather than build it out.
  - Gap vs blueprint (pages mentioning each term, out of 21): Zero coverage:
    "Flex on Demand" 0, "APEX Infrastructure"/"storage as a service" 0,
    buffer capacity 0, metering 0, pricing 0, data reduction 0. Thin: APEX 1,
    committed/base capacity 1, pay-per-use/consumption 1, billing 1,
    PowerStore 3, Secure Connect Gateway/SRS 2, SRP 5. Heavy (off-target or
    suspect): "Cloud for Desktop" 13, Solutions Enabler/SYMCLI 13, license
    key/file 12, Unisphere 16, PowerMax 16, CloudIQ/AIOps 8, buckets 3.
    Phase B should: (1) decide identity - recommended: retire/merge into
    dell/fod and dell/powermax (licensing), redirect; (2) if kept, retitle as
    "PowerMax licensing & capacity activation" only after a Dell primary
    source confirms the mechanism; (3) delete "Cloud for Desktop"/"Cloud
    Object Detachment" labels, object-storage/bucket section, 30/90-day
    burst claim and fabricated COD 2.4-3.2 release table; (4) verify
    PowerStore/Unity CoD claims or remove; (5) cross-link to APEX
    Infrastructure 85% cap / buffer model in dell/fod.
  - site_audit (2026-11-25): 70/70 clean (full run; one run covered these 8 items, none
    touched docs/). Queue file only.
- [x] storage/products/dell/data-domain
  - Audit (2026-11-25): 27 pages, 10,829 lines; subdirs architecture(5)
    learning-path(1) operations(9) security(5) troubleshooting(5) + index,
    release-notes. "Applies to:" 18x "Data Domain DD OS 7.x", 6x "Dell EMC
    Storage", 1x "DD/PowerProtect DD running DDOS 7.x", 1x "DD OS 7.x / 8.x",
    1x "Data Domain OS 7.x" -- 26/27 pages pinned to the 7.x line; only
    release-notes.md:25 names 8.x (8.1, template table). Product name "PowerProtect
    Data Domain" is still Dell's current name (exam + docs use it), so "Data
    Domain" is fine; "Dell EMC" branding persists (14 lines). Stale/wrong:
    operations/install-upgrade.md:29 "7.13.x Current / Recommended" and :24-30
    matrix (Dell KB 000081247: LTS2026 8.6.1 is Recommended; 7.12 EoSS
    2026-07-31, 7.11 2026-03-31, 7.10.1 2026-04-30; latest feature 8.9.0.0);
    operations/faq.md:20 "DD OS 7.13.x is the current recommendation" (wrong);
    install-upgrade.md:53-56 hardware lifecycle omits DD9910/DD9410/DD6410 (0
    pages mention them); sample output uses DDOS 7.14.1.20 / 7.15.1.x
    (operations/scripts.md:568, cli-reference.md:1236,2139, integrations.md:259,
    hardening.md:431, encryption.md:301) -- no 7.14/7.15 family exists in Dell's
    DDOS versions KB (7.13 -> 8.0), likely invented. Suspect/invented:
    install-upgrade.md:41 "DDVDP protocol", :45 "SISL + DD Boost ... DD
    MediaAgent", :46 "RAIN dedup integration"; encryption.md:117 `system
    enter-maintenance-mode`; release-notes.md:27 "7.12 -- DD3300 platform GA"
    (template table, unverified). learning-path has no cert/exam mapping.
  - Cert research (2026-11-25): Two current Dell Proven Professional exams, both
    listed in Dell's cert catalog: D-PDD-OE-01 "PowerProtect Data Domain Operate"
    (v2) and D-PDD-DY-01 "PowerProtect Data Domain Deploy" (v2); predecessors
    D-PDD-OE-23 / D-PDD-DY-23 (which replaced DES-DD33/DES-DD23 in Nov 2023) are
    no longer in the catalog. No retirement notice found for -01. Both: 90 min,
    50 questions, English/French; passing score and "requirements as of" date
    NOT stated in either PDF (PDF metadata: OE created 2026-04-29, DY
    2026-03-31). OE-01 blueprint: Active Tier Administration 50% (system/support
    settings, access, network interfaces, file system, storage policies, CIFS/
    NFS/DD Boost/VTL, Secure Multitenancy, replication policies, Retention Lock
    on storage units, health/utilization monitoring, upgrades, tuning);
    Integration with Application Software 14%; Cloud Tier Administration 18%
    (config, data movement, tuning); Troubleshooting 18% (backup/restore/
    replication/DR, software+connectivity, capacity+performance). DY-01
    blueprint: Pre-Deployment Check 14% (site requirements, install checklist,
    service tags); Deployment 52% (rack head unit + expansion shelves, shelf
    cabling, network/power, access, mgmt network, backup connectivity, basic
    testing); Post-Deployment 34% (system access, monitoring tools, data
    security features, backup software config, policies); description names
    encryption, multi-tenancy, CIFS/NFS/DD Boost/VTL/NDMP. Recommended training
    incl. DD Management Center Administration (ESDPSD05255), Cloud Tier
    (MR-1WP-DDCTIM), Hardware Installation (MR-1WP-DDHINSTL). Current DDOS
    (Dell KB 000081247, modified 2026-11-04): latest feature release 8.9.0.0
    (2026-08-19); LTS2026 8.6.1.30 Recommended (window 2026-04-14..2028-04-30);
    LTS2025 8.3.1.50 and LTS2024 7.13.1.90 Legacy (to 2027-06-30); 7.13.1 not
    compatible with DD9910/DD9410/DD6410 and newer. Info Hub 000126375 (modified
    2026-08-20) lists docs for DD OS 8.0-8.9.
    Sources (primary, vendor):
    https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges.html
    https://learning.dell.com/content/dam/dell-emc/documents/en-english/Dell_PowerProtect_Data_Domain_Operate_v2_Exam%20_Description.pdf
    https://learning.dell.com/content/dam/dell-emc/documents/en-us/Dell%20PowerProtect%20Data%20Domain%20Deploy%20v2%20Exam%20Description.pdf
    https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges/powerprotect-data-domain-operate-2.html
    https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges/powerprotect-data-domain-deploy.html
    https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams/powerprotect-dd-operate-.html
    https://learning.dell.com/content/dam/dell-emc/documents/en-us/Dell%20Technologies%20Proven%20Professional%20Exam%20Updates.pdf
    https://www.dell.com/support/kbdoc/en-us/000081247 (via WebFetch)
    https://www.dell.com/support/kbdoc/en-us/000126375 (via WebFetch)
    https://www.dell.com/support/kbdoc/en-us/000420246 (via WebFetch)
    Target bar: pass D-PDD-OE-01 (primary) and D-PDD-DY-01 on DDOS 8.6.1 LTS /
    8.9.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage:
    Secure Multitenancy/tenant units 0, DDMC (Management Center) 0, ifgroup 0,
    collection replication 0, service tag 0, LTS 0, Cyber Recovery 0, Smart
    Scale 0, DD9910/DD9410/DD6410 0. Thin: Active Tier 2, data movement 1,
    NDMP 2, cabling 1, expansion shelves 4, Retention Lock 7 (compliance/
    governance mode 2 each), KMIP 2, fastcopy 1, DDVE 3, PowerProtect 5, 8.x
    versions ~1 real. Adequate: DD Boost 21, MTree 18, replication 21, NFS 16,
    CIFS 12, storage unit 10, Cloud Tier 9, encryption 10, Veeam 13, upgrade 13,
    cleaning 12, autosupport 6, SNMP 5, AIOps/CloudIQ 5, VTL 7. Phase B should:
    re-baseline all 27 "Applies to:" lines and the install-upgrade version
    matrix to DDOS 8.6.1 LTS2026 / 8.9 (cite KB 000081247); replace invented
    7.14/7.15 sample banners; add a Secure Multitenancy page (tenants, tenant
    units, roles); add DDMC page; add Cloud Tier data-movement policies + tuning
    and Active Tier vs Cloud Tier page; deepen Retention Lock (governance vs
    compliance on storage units/MTrees); add DY-01 hardware deployment page
    (pre-install checklist, service tags, rack/shelf cabling, initial config
    wizard, ifgroups/backup connectivity, NDMP); add replication types
    (collection/MTree/directory) page; map learning-path stages to OE-01/DY-01
    domains with weights; verify or remove DDVDP/SISL/RAIN/enter-maintenance-mode
    claims and update model lifecycle table against Dell docs.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks incl. new 71/72; one run
    covered these 7 items). Queue file only.
- [x] storage/products/dell/dell-aiops
  - Audit (2026-11-25): 24 pages, 1,777 lines, 16 subdirs (alerts, architecture[5],
    cli-reference, deploy, design-standards, insights, integration, learning-path,
    lifecycle, operations[2], recommendations, reporting, scripts, security,
    troubleshooting[2], vendor-support). "Applies to:" 16 "Dell AIOps", 2 "Dell
    AIOps / CloudIQ AIOps", 2 stale "Dell EMC Storage" (release-notes.md:8,
    operations/faq.md:10), 4 none (cli-reference, reporting, scripts, troubleshooting
    index). Not in mkdocs nav (auto); linked from dell/index.md:29.
    Overlap with cloudiq (31 pages, 4,587 lines): same product. 21/24 pages here say
    "CloudIQ" and describe AIOps as a separate layer over CloudIQ (e.g. ports.md:22
    "analytics layer built on top of CloudIQ and ESRS telemetry") - wrong: per Dell it is one
    product, renamed. Unique to this section: alerts/insights/recommendations/
    reporting cards + design-standards SLA/tagging policy. cloudiq has the deeper
    ops/security/troubleshooting sub-pages. Recommend dell-aiops as canonical; fold
    cloudiq in and redirect.
    Hollow pages: many headings promised in the kb-summary are missing. recommendations
    (28 lines) has only an issues table. insights has no "Performance Predictions" or
    "Bottleneck Detection" section. lifecycle.md:59 "Check Current SCG Version" is
    empty. operations/index.md:37 "Critical or High Recommendation" is empty.
    troubleshooting/index.md has no issue content. Placeholder d2 "Component
    A/B/C" diagrams: cli-reference:137, reporting:37, scripts:42. deploy.md "Verify"
    (cluster/LUN/replication) is boilerplate that does not fit a SaaS product.
    Invented or wrong content:
    (a) Two conflicting API hosts. `api.cloudiq.dell.com` (cli-reference:23-134,
    scripts:10-11, integration:41) is wrong. `cloudiq.apis.dell.com/cloudiq/rest/v1`
    is the documented base, but the `/aiops/alerts|insights|reports` paths under it
    (alerts:28-35, insights:39, reporting:10-27, troubleshooting:13-19) are not
    verified.
    (b) The API is READ-ONLY per Dell. These POST endpoints and their JSON outputs
    are fabricated: acknowledge/dismiss (alerts:27-38, troubleshooting:18), report
    generation (reporting:9). /anomalies, /audit-logs and capacity
    "days_until_full" are unverified.
    (c) Wrong role names. security:56-60 has Admin/Viewer; learning-path:74 has
    Administrator/Operator/Observer. The real roles are Admin, Advisor, APM
    Admin/Viewer, Cybersecurity Admin/DevOps/Operator/Viewer, DevOps, Resource
    Operator, Standard.
    (d) Stale names: esrs.dell.com and "ESRS telemetry" (ports.md:22,28; SRS was
    removed from the whitepaper in H15691.10); "APEX AIOps"/apex.dell.com as the
    portal (deploy:53-81; the real portal is aiops.dell.com); "Dell EMC";
    "(Isilon)".
    (e) Not in the Dell source: "90 days of telemetry required" (deploy:66,100-105),
    "Settings → Analytics / Predictive Recommendations" (faq:31), anomaly
    "sensitivity Low/Med/High" (design-standards/index:84-91; Dell's only
    sensitivity setting is for ransomware incident detection), PagerDuty/Teams
    channels, "Aria Operations bidirectional" (integration:53), "SAML 2.0"
    (security), SCG UI :9443 (deploy:87, security:84; not checked), API secret
    "90-day" rotation (Dell: client credentials valid 1 year), "Release Notes"
    menu (lifecycle).
    (f) release-notes.md versions 1.0-2.4 are invented: AIOps is SaaS with no
    customer versions (template table, "Unverified").
    (g) deploy.md:65 lists 5 platforms and omits PowerEdge, VxRail, PowerProtect
    DD/DM, PowerVault, SC, XtremIO, Connectrix, PowerSwitch, VMware and APEX cloud.
    Right per Dell: SaaS, Secure Connect Gateway, 5-min alert/performance
    collection, ProSupport entitlement, aiops.dell.com.
  - Cert research (2026-11-25): No Dell Proven Professional exam covers AIOps or
    CloudIQ (reused from the cloudiq Phase A: 10 exam PDFs, 0 hits; not re-checked).
    Fallback bar is now obtained. "Dell AIOps: A Detailed Review" H15691.12, January
    2026, 226 pp, fetched via the Wayback copy dated 2026-07-27 (the live PDF
    returns 403).
    TOC: Executive summary; Overview (requirements/min code table, data collection
    and retention, features, Global Search, AIOps Assistant); Home page; Monitor;
    Manage; Optimize; Reports; Cybersecurity; Storage system / Block / File /
    Storage Group / PowerStore appliance / Node / Quota / Host details; Connectrix
    and PowerSwitch; HCI; Server; Data protection; VMware; Custom Tags;
    Administration (Identity Mgmt/roles/SSO groups, Settings, Customization,
    Integrations: REST API + Webhooks, Licenses); Mobile app; Appx A Enabling AIOps
    at the system; Appx B Security; Appx C Collection frequencies; Appx D Report
    Browser metrics; Appx E PowerEdge features by connection type.
    Key facts from the paper:
    - Health score is 100 minus the worst issue, across 5 categories: Components,
      Configuration, Capacity, Performance, Data Protection.
    - Data retention: 2 years. 5-min data is kept 100 days at system level and 22
      days at object level.
    - Connectivity: Secure Connect Gateway (replaces SRS and SupportAssist
      Enterprise) or Embedded Service Enabler; AIOps Collector vApp for
      VMware/Connectrix/PowerSwitch; OME + CloudIQ plugin or Dell Connectivity
      Client for PowerEdge.
    - REST API is read-only OAuth2: token valid 1 h, credentials 1 yr, DevOps role.
    - Webhooks: 5 event types (Health Issue Change plus 4 cybersecurity types).
    - AIOps Assistant (GenAI, "Powers"). Carbon/energy metrics.
    Lab: Demo Center HOL-0511-01 "APEX AIOps Infrastructure Observability (formerly
    CloudIQ)" (archived 2024-12-04, login needed to launch). Modules: Overview,
    Health, Capacity, Performance Impacts and Anomalies, PowerEdge, VxRail, VMware,
    Cybersecurity, Custom Labels and Reports, Energy/Carbon. ITD-0511 not verified.
    Sources (primary, vendor):
    web.archive.org/web/20260727122522id_/https://www.delltechnologies.com/asset/
    en-us/products/storage/industry-market/dell-aiops-a-detailed-review.pdf ;
    dell.com/community/Developer-Blogs/Start-Guide-to-CloudIQ-REST-API-Using-Postman/
    ba-p/8375121 (Dell dev blog, 2023: base URL, token URL, scope oapi) ;
    web.archive.org/web/20241204191217id_/https://democenter.dell.com/hol/HOLA/
    HOL-0511-01
    Target bar: Operate Dell AIOps end to end at the depth of the Detailed Review
    H15691.12 TOC, plus the HOL-0511 module list and the read-only REST API/webhooks.
  - Gap vs blueprint (pages mentioning each term, out of 24): Zero coverage:
    Cybersecurity/misconfiguration/ransomware (0), AIOps Assistant/GenAI (0),
    Collector (0), carbon/energy (0), mobile app (0), Ansible/Terraform (0), VxRail/
    HCI (0), Dell Security Advisories, Custom Tags (real feature), Report Browser,
    Reclaimable Storage, Workload Contention, SSO groups/Dell Identity/MyService360,
    Trusted Advisor/partner access, Licenses, data retention, PowerEdge firmware
    update jobs. Thin: SCG 12 (mostly wrong model), health score 7 (no 5-category
    model), webhook 4 (no event types or HMAC secret), REST API 9 (wrong host, fake
    writes), OAuth 3, ProSupport 1, PowerFlex 1, PowerSwitch/Connectrix 1, PowerProtect
    2, VMware 4, SupportAssist 3, roles 6 (wrong names).
    Phase B should:
    1. Merge cloudiq into dell-aiops and redirect cloudiq. Fix the "layer on top of
       CloudIQ" model to "CloudIQ → APEX AIOps Infrastructure Observability (Aug
       2024) → Dell AIOps (Oct 2025)".
    2. Delete the POST/write API examples and the api.cloudiq.dell.com host; rebuild
       from developer.dell.com/apis/products/analytics/cloudiq.
    3. Replace the roles, ports (drop esrs) and supported-platform tables with the
       whitepaper tables (min code versions).
    4. Add pages: Cybersecurity (evaluation plans, risk score, ransomware incidents
       for PowerMax/PowerProtect DD), AIOps Assistant, Collector/connectivity per
       product (Appx A), Custom Tags & Reports, Energy/Carbon, Mobile, Administration
       (SSO groups, Advisor access), webhooks with signature verification.
    5. Delete or replace the invented release-notes table, the 90-day and
       sensitivity claims, and the placeholder diagrams. Fill the hollow sections.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks incl. new 71/72; one run
    covered these 7 items). Queue file only.
- [x] storage/products/dell/ecs
  - Audit (2026-11-25): 26 pages, 6,899 lines; subdirs architecture/ operations/
    security/ troubleshooting/ learning-path/ + index.md, release-notes.md.
    "Applies to:" 23x "ECS 3.x", 2x "Dell EMC Storage", 1x "Dell ECS 3.x". Version
    mentions: ECS 3.8 (6), 3.9 (4), 3.7/3.6 (2 each), 3.5/3.4 (1 each). ZERO pages
    mention ObjectScale. KB presents ECS as the current product line - STALE: Dell
    rebranded ECS to ObjectScale at 4.0 (Apr 2025); latest is ObjectScale 4.4 (Aug 2026).
    Errors:
    - operations/install-upgrade.md:32 "ECS 3.9.x | 2024 | CloudIQ ... | Active
      (Current)" - no ECS 3.9 exists; Dell release-contents goes 3.8.1 (Apr 2024) ->
      ObjectScale 4.0 (Apr 2025). Same invented 3.9 at architecture/integrations.md:384,
      :386 and architecture/design-standards.md:137 (also "CloudIQ" is now Dell AIOps).
    - operations/install-upgrade.md:29-31 dates wrong: 3.6 = Nov 2020, 3.8 = Dec 2022
      (KB says 2021 / 2023); 3.8.x status "Active" omits the 4.x successor.
    - operations/faq.md:20 "ECS 3.8.x is the current recommendation" - stale (4.x is
      current; 3.8.x is the required upgrade source for 4.0). faq.md:20,23 `ecs version`
      CLI command - not verified, likely invented.
    - release-notes.md:25-29 dates all wrong vs Dell (3.8 "2024-Q2" vs Dec 2022; 3.7
      "2023-Q3" vs Feb 2022; 3.6 "2022-Q4" vs Nov 2020; 3.5 "2022-Q1" vs May 2020; 3.4
      "2021-Q2" vs Sep 2019); feature attributions unverified (table self-flagged).
    - ecscli command syntax (12 pages, e.g. "ecscli namespace list") not verified
      against Dell ECS CLI docs.
  - Cert research (2026-11-25): Dell Proven Professional catalog still lists three
    ECS exams; NO ObjectScale-named exam in the catalog. All three are 2023-vintage
    and were not refreshed for ObjectScale 4.x; no retirement notice found.
    - D-ECS-OE-23 "Dell ECS Operate 2023" (object storage administrator daily ops).
      Products: ECS 3.8, Amazon S3, DD Cloud Tier 6.2, OpenStack, PowerScale
      CloudPools 9.x, NetWorker CloudBoost 9.1. Domains: ECS Overview 22%; ECS
      Administration 39%; ECS Data Client Access 30%; ECS Integrated Solutions 9%.
      90 min. Requirements as of 2023-12-08. Languages English, French.
    - D-ECS-DY-23 "Dell ECS Deploy 2023": Overview 16%; Implementation 36% (site prep,
      core OS install, network separation, software install, initial config, install
      troubleshooting); Administration 22%; Data Client Access 18%; Integrated
      Solutions 8%. ECS 3.8. 90 min. As of 2023-12-08. Replaced DES-1B21 (retired
      2024-01-04). Listed in a separate (possibly partner-gated) catalog block.
    - D-ECS-DS-23 "Dell ECS Design 2023": Platform Architecture, Networking, Data
      Management, Cluster Access, Monitoring & Performance - 20% each. ECS 3.7.
      90 min. As of 2023-02-06.
    Question count / pass score: not stated in PDFs or exam pages - not verified.
    Sources (primary, vendor):
      https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges.html
      https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-ECS-OE-23-Operate_ECS_Exam.pdf
      https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-ECS-DY-23-Deploy_ECS_Exam.pdf
      https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-ECS-DS-23-Design_ECS_Exam.pdf
      https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams/ecs-operate.html
      https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams/ecs-deploy.html
      https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams/ecs-design.html
      https://learning.dell.com/content/dam/dell-emc/documents/en-us/Dell%20Technologies%20Proven%20Professional%20Exam%20Updates.pdf
      https://www.dell.com/support/kbdoc/en-us/000296965/ecs-rebranding-to-objectscale
      https://www.dell.com/en-us/infohub/articles/dell-objectscale-release-contents
    Target bar: pass D-ECS-OE-23 (primary) + D-ECS-DY-23 Implementation delta, with
    ECS 3.8 exam content kept as-is but the section reframed as ObjectScale 4.x (ECS).
  - Gap vs blueprint (pages mentioning each term, out of 26): Zero coverage:
    ObjectScale/rebrand 0, ARM/access-during-outage 0, GeoDrive 0, DD Cloud Tier 0,
    PowerScale/Isilon CloudPools 0, NetWorker CloudBoost 0, network separation 0,
    node/hardware models (EX300/EX500/EX3000/EX5000/EXF900/XF960) 0, TSO/PSO 0,
    Service Console 0, XOR 0, Dell cert codes 0. Thin: storage pool 3, metering 1,
    D@RE 2, NFS 4, HDFS 4, sizing 3, multi-tenancy 4, ACL 5, load balancer 6, AD/LDAP 7.
    Covered: S3 23, bucket 21, namespace 20, replication group 15, geo/federation 16,
    VDC 15, quota 15, monitoring 15, IAM 14, compliance 14, retention 13, ecscli 12,
    Swift 10, erasure coding 9, object lock 9, CAS 9.
    Phase B should: (1) reframe section as "Dell ObjectScale (formerly ECS)", add
    4.0-4.4 lineage + 3.8.x-only upgrade path (Gen2/Gen3) from KB 000296965; delete
    invented ECS 3.9 rows/sections and fix install-upgrade/faq/release-notes dates;
    (2) write integrated-solutions page (DD Cloud Tier, CloudPools, CloudBoost) - 8-9%
    of OE/DY; (3) add ARM/ADO, TSO/PSO, XOR, storage-pool/VDC/RG data-protection
    deep-dive for Administration 39%; (4) GeoDrive + ecscli + REST API + Swift client
    access verified against Dell docs; (5) Implementation page: site prep, core OS,
    network separation, initial config; (6) design/sizing: node types, LB methods,
    multi-tenancy; (7) a cert-prep page mapping D-ECS-OE/DY/DS-23 objectives to pages.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks incl. new 71/72; one run
    covered these 7 items). Queue file only.
- [x] storage/products/dell/fod
  - Audit (2026-11-25): 26 pages, 3,742 lines. Subdirs: architecture/ (5),
    operations/ (8), security/ (5), troubleshooting/ (5), learning-path/ (1),
    plus index.md and release-notes.md. "Applies to:" tags: 20 "Dell FOD",
    2 "Dell EMC Storage", 2 "Dell FOD for PowerStore, PowerMax, Unity",
    1 "Dell Flex on Demand (FoD) / APEX Flex on Demand", 1 "Dell Flex on
    Demand / APEX Flex on Demand". No explicit mkdocs.yml nav entry, so the
    nav is auto-generated.
    IDENTITY SPLIT: the section mixes two different things. One is Flex on
    Demand, the financial consumption program. The other is an invented
    "Features on Demand" licence-key scheme. Pages built on licence keys:
    operations/faq.md (title "Dell Features on Demand"; 90-day trial key,
    :39), architecture/ports.md (license key pull from licensing.dell.com,
    :24), troubleshooting/known-issues.md, learning-path/index.md (all of
    :31-85; trial "typically 30 days", :34, contradicts faq's 90),
    troubleshooting/escalation.md (symlicense install/list/preview .lic,
    :134-377), health-checks.md:26-29, procedures.md:83-170 (symcfg -auth
    activate, symcfg list -fod, with fabricated feature/expiry output
    :121-135), install-upgrade.md:35-74 (symlmf import; fabricated "PowerMax
    FOD Base/Burst Capacity" licence lines; capture says "not verified").
    The metering half also contradicts Dell sources:
    (a) "peak-hour metering, maximum capacity used in any hour" appears at
    how-it-works.md:46, architecture/index.md:46 and cli-reference.md:405.
    Dell says consumed capacity "is measured multiple times per day and the
    daily average is used to calculate the monthly average", and "billed by
    average or actual usage". WRONG.
    (b) The "base/burst ceiling ... over-usage charges or immediate license
    upgrade" model appears at how-it-works.md:44, architecture/index.md:40-44,
    cli-reference.md:277 and procedures.md:50-58. Dell's terms are Committed
    Capacity plus Buffer Capacity, with the 85% billing cap: no charge for
    use above 85% of installed capacity. INVENTED.
    (c) Product scope is given as "PowerMax, PowerStore, PowerScale"
    (index.md, how-it-works.md:50-56), and cli-reference.md:18 says
    "PowerMax/VMAX arrays". Dell lists Storage, Data Protection, and
    HCI/VxRail (plus CI, PowerFlex, and servers per the 2021 blog and 2024
    page). The scope is too narrow, and "Unity" (9 pages) is not verified.
    (d) The CloudIQ/SCG telemetry billing pipeline (how-it-works.md:20,
    integrations.md, encryption.md:33-38) is not verified; Dell says only
    "automated tools installed with your equipment" and APEX console usage
    data. Also unverified: the CloudIQ REST base URL in scripts.md:46,196,320
    and the Unisphere "license_capability: FOD" field in cli-reference.md:186.
    (e) release-notes.md "FOD 2.4-3.2" (:25-29) is FABRICATED, because FoD
    is a payment program with no software versions; delete the table.
    (f) Missing entirely: the 85% cap, commitment thresholds, term lengths,
    dark-site/non-metered ineligibility, revised committed capacity, DFS as
    provider, and the APEX Infrastructure rebrand.
    cod MERGE: fod should be the canonical home. Its correct content is a
    thin layer, but the cod key-activation material duplicates fod's
    invented licence-key half. Merge cod's capacity-activation concept here
    only after rewriting it against the Dell terms, then redirect cod.
    Cross-link apex-storage-as-a-service as the subscription sibling.
  - Cert research (2026-11-25): No Dell Proven Professional exam covers Flex
    on Demand, APEX Infrastructure pay-per-use or consumption programs. I
    reused the sibling-verified catalog (~82 codes; the only APEX exams are
    APEX Cloud Platform for Azure/OpenShift) and did not re-fetch it. FoD is
    a DFS financial program, so no technical exam is expected. Fallback bar:
    the Dell program terms below, verified from Dell-owned pages and DFS
    PDFs.
    Sources (primary, vendor):
    https://web.archive.org/web/20261104004947id_/https://www.dell.com/en-us/shop/apex/subscriptions/sl/apex-infrastructure
    https://web.archive.org/web/20240416081929id_/https://www.dell.com/en-ie/dt/payment-solutions/flexible-consumption/flex-on-demand.htm
    https://web.archive.org/web/20250514142305id_/https://www.dell.com/en-us/blog/cost-assurance-for-unpredictable-it-challenges/
    https://www.delltechnologies.com/content/dam/uwaem/production-design-assets/en/services/Payment-Solutions/19-DFM-0172-DFS-FOD-Flyer-v4.pdf
    https://i.dell.com/sites/csdocuments/Learn_Docs/en/uk/dfs-emea-flex-on-demand-english.pdf
    Target bar: be able to explain and size an APEX Flex on Demand / APEX
    Infrastructure pay-per-use deal end to end. That covers Committed vs
    Buffer Capacity; commit thresholds (storage 40-80%, PowerEdge 70-80%,
    HCI 50-80%); terms (storage 12-60 months, server 36-60 months); the
    metering math (several samples a day, daily average, monthly average);
    the 85% cap (excludes servers; dark-site and non-metered deployments not
    eligible); revised committed capacity; end-of-term options; APEX console
    pre-invoice approval; and product eligibility.
  - Gap vs blueprint (pages mentioning each term, out of 26): Zero coverage:
    "buffer capacity" 0, "buffer" 0, "billing cap" 0, "pay-per-use" 0,
    "APEX Infrastructure" 0, "Dell Financial Services/DFS" 0, "dark site" 0,
    "multiple times per day/daily average" 0, "revised committed" 0,
    VxRail 0. Thin: "committed capacity" 1 (a script sample output line),
    "85%" 1 (an unrelated script warning threshold), Data Protection 1
    (off-topic), PowerFlex 1, "APEX Flex on Demand" 3. Over-weighted or
    wrong: burst 11, licence/activation key 12, symcfg/symlicense/symlmf 8,
    "features on demand" 4, peak 4 (3 of them the false peak-hour claim),
    CloudIQ 14 and SCG 14 (as an unverified billing path). Phase B should:
    (1) delete the Features-on-Demand licence-key material (faq, ports,
    known-issues, learning-path, escalation, procedures:83-170,
    install-upgrade:35-74, health-checks:26-29) and the fabricated
    release-notes table;
    (2) rewrite how-it-works and architecture/index around Committed/Buffer,
    the daily-average metering and the 85% cap, with Dell citations;
    (3) widen product scope to the Dell list;
    (4) replace burst-ceiling procedures and scripts with array-side
    capacity monitoring framed as "estimate buffer usage", clearly labelled
    as not the billing meter;
    (5) add an APEX console usage/pre-invoice review procedure (verify the
    console docs first);
    (6) absorb the rewritten cod content and redirect cod;
    (7) cross-link apex-storage-as-a-service.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks incl. new 71/72; one run
    covered these 7 items). Queue file only.
- [x] storage/products/dell/powermax
  - Audit (2026-11-25): 27 pages / 9,335 lines; subdirs architecture(5) deploy(1)
    learning-path(1) operations(8) security(5) troubleshooting(5) + index + release-notes.
    srdf-a/ and srdf-s/ are sibling dirs (storage/products/dell/srdf-a, /srdf-s), separate
    queue items, not under powermax/. "Applies to:" on 26/27 pages: 21x "PowerMax 2500 /
    8500", 2x "Dell PowerMax · VMAX", 2x 2500/8500 + PowerMaxOS 10.x, 1x "PowerMax
    2000/8000, Unisphere 10.x, SE 10.x" (known-issues.md:14, mixes gen-1 HW with 10.x SW).
    Version mentions are thin and partly wrong; no page names 10.2-10.5 or SE 10.x
    pairing; no learning-path/cert/exam-code content at all.
    Invented / wrong content (file:line):
    - release-notes.md:24-28 table invented (tool-generated, flagged unverified): "10.0
      2023-Q3 350F all-NVMe platform" and "10.1 2024-Q3" contradict Dell Info Hub (10.0
      Jul 2022, 10.1 Oct 2023); 9.x rows are not PowerMaxOS versions. Replace with Info
      Hub list 10.0 -> 10.5.
    - operations/faq.md:20 "PowerMaxOS 10.1.x (5978.x)" wrong: exam PDFs list PowerMaxOS
      10 and PowerMaxOS 5978 as distinct releases; also stale (current is 10.5).
    - operations/install-upgrade.md:101-107 EOL table (VMAX 950F, 5977, 5978, SE 9.1 dates)
      unsourced, treat as invented.
    - operations/backup-restore.md:298-300,314,615 `symsnapvx ... set_expiry -hours` does
      not exist; Dell KB 000211289 syntax is `set ttl -delta <t>|-absolute <dt>`. Same
      block suggests legacy `symsnap` as SnapVX fallback.
    - `symsnap list` used as a SnapVX command: troubleshooting/diagnostics.md:71,
      operations/procedures.md:847,850, operations/health-checks.md:51,68,
      troubleshooting/common-issues.md:95 (SnapVX CLI is symsnapvx).
    - known-issues.md:66 `symapid stop; symapid start` and security/encryption.md:327,336
      "symapid" daemon: SE daemons are storapid/storsrvd via `stordaemon` (secondary
      source only, confirm vs SE 10 Install Guide).
    - Suspected invented commands, not verified (SE 10 CLI ref is login-gated):
      `symdf` (escalation.md:68,204,236,364,429; diagnostics.md:68), `symport`
      (cli-reference.md:384-390,452), `symcapacity` (deploy/index.md:399;
      procedures.md:471), `sympools` (procedures.md:666), `symsloprovisioning`
      (procedures.md:743), `symcfg_daemon` (procedures.md:348).
    - architecture/integrations.md:193 sample output "PowerMax OS 9.1" and
      escalation.md:98,100 "SE V9.2.1.0" on a 10.x-scoped page: stale/invented samples.
  - Cert research (2026-11-25): Dell catalog lists 4 PowerMax exams: Operate
    (D-PVM-OE-01), Design (D-PVM-DS-01), Install (D-PM-IN-23), Maintenance (D-PM-MN-23).
    Target = D-PVM-OE-01 Dell PowerMax Operate v2 (KB is admin/ops-focused). PDF
    re-downloaded and read: Part 1 75 min ~40 Q, Part 2 45 min ~8 Q; practice test
    D-PVM-OE-P-01; requirements as of 2024-09-18. Domains: Storage Provisioning 24%
    (models/arch, configs, port mgmt, device mgmt, SL-based provisioning, auto-
    provisioning groups); Business Continuity Admin 20% (SnapVX + TimeFinder Clone ops in
    Unisphere, SRDF ops in Unisphere + SYMCLI); PowerMaxOS 10 Data Mobility 12% (NDM via
    Unisphere, O-MDM via SYMCLI + Unisphere); Monitoring & Workload Planning 10%;
    Local/Remote Replication Concepts 10% (SnapVX snaps vs clones, SRDF topologies);
    Solutions Enabler 10 Implementation 10% (concepts, install/upgrade, gatekeepers,
    daemons); Unisphere for PowerMax 10 8% (install, post-install, navigation, admin);
    Virtual Env 4% (vSphere + VSI, VM monitoring). Products: PowerMaxOS 5978, SE 10,
    Unisphere 10, SnapVX, SRDF, Open Replicator, NDM/O-MDM (2 further bullets clipped in
    PDF text). Secondary: D-PVM-DS-01 Design v2 (as of 2025-04-18): Features 15%, Design
    Resources 15% (PowerSizer, My Work), Upgrades & Migrations 17%, Local/Remote
    Replication 19%, Unisphere 12% (WLP, Data Exclusion, Headroom), SE 7%, PowerMax File
    15% (eNAS + SDNAS); Dell internal/partner audience. Install/Maintenance PDFs not read.
    Current software (Dell Info Hub KB 000189115, modified 2026-11-18): PowerMaxOS
    10.5.0.0 / SE 10.5.0 / Unisphere 10.5.0.0 all Nov 2026; 10.4 Apr 2026; 10.3 Oct 2025;
    10.2 Oct 2024; 10.1 Oct 2023; 10.0 Jul 2022. KB 000297022: SE version must match
    PowerMaxOS version (10.2->10.2, 10.3->10.3). Models: 2500/8500 current, 2000/8000 older.
    Note exam blueprint (2024) predates 10.3-10.5; KB should teach blueprint + flag newer.
    Sources (primary, vendor):
    https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges.html
    https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-PVM-OE-01-PowerMax_Operate_Exam_Description.pdf
    https://learning.dell.com/content/dam/dell-emc/documents/en-us/ExamDescriptionDellPowerMaxDesignv2ExamD-PVM-DS-01.pdf
    https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos
    https://www.dell.com/support/kbdoc/en-hk/000297022/solutions
    https://www.dell.com/support/kbdoc/000211289/solutions-enabler-unisphere-for-powermax
    Target bar: pass D-PVM-OE-01 (incl. 45-min lab part) on PowerMaxOS 10 / SE 10 /
    Unisphere 10, with the KB current to 10.5.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: NDM/Data
    Mobility 0, O-MDM 0, Open Replicator 0, TimeFinder Clone 0, auto-provisioning groups
    (term) 0, VSI 0, "workload planning" 0, Data Exclusion 0, SnapVX TTL/set ttl 0, secure
    snaps 0, snapshot policies 0, SRDF/Metro witness 0, zDP 0, SDNAS/PowerMax File 0,
    PowerSizer 0, exam codes 0. Thin: host I/O limits 1, gatekeeper 1, eNAS 1, VVols 3,
    VASA 2, linked targets 3, cascaded/Star 4, stordaemon/storsrvd 5, data reduction 5,
    eLicensing/license 5, symaccess 6, service level 6, symconfigure 5, NVMe-oF 7,
    SRDF/Metro 8, AIOps/CloudIQ 9. OK: Unisphere 22, masking view 18, storage group 17,
    SRDF group/symrdf 17, symcfg 16, SRDF/S 15, SRDF/A 14, SnapVX 14, SRP 11, REST 11.
    Phase B should: (1) fix every invented item above (set_expiry, symsnap, symapid,
    suspected sym* commands, release-notes table, faq 5978 mapping, EOL table); (2) add a
    Data Mobility page (NDM + O-MDM via Unisphere and SYMCLI, Open Replicator); (3) add
    SnapVX deep-dive (snap vs clone, link modes, TTL, secure snaps, snapshot policies,
    TimeFinder Clone) and SRDF ops lab (modes, Metro + witness, topologies) cross-linked
    to srdf-a/srdf-s items; (4) SE 10 install/upgrade, gatekeepers, daemons
    (storapid/storsrvd/stordaemon), SE-PowerMaxOS version match; (5) Unisphere 10
    install/post-install/admin + Monitoring/Workload Planning/headroom; (6) provisioning
    page on auto-provisioning groups, service levels, host I/O limits, port/device mgmt;
    (7) vSphere/VSI/VVols page; (8) learning-path mapped to D-PVM-OE-01 domains with %s
    and a version note (blueprint 5978/10 vs current 10.5); (9) release-notes from Info Hub.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks incl. new 71/72; one run
    covered these 7 items). Queue file only.
- [x] storage/products/dell/powerpath
  - Audit (2026-11-25): 27 pages, 7,839 lines, 5 subdirs (architecture, learning-path,
    operations, security, troubleshooting) + index.md + release-notes.md. "Applies to:"
    22 "PowerPath" (no version), 2 "Dell PowerPath 7.x", 1 each "PP/VE, Linux/Windows
    6.x", "Linux/Windows; PP/VE for ESXi", "Linux/Windows/VMware 6.x". Version mentions
    are all 6.0-6.4 (6.1 x12, 6.2 x14, 6.4 x6); zero pages mention 7.x content or 8.x,
    although Dell's current lines are 8.x (Linux 8.2.1 P01, Windows 8.0 SP2, PP/VE
    8.2 SP1 P01) and PPMA 4.0 SP1. Errors found:
    - learning-path/index.md:36,57,60,67,70-73,84 call PPME "PowerPath Management
      Server"; PPME is PowerPath Migration Enabler (Dell manuals/KB 000054845,
      000059511); the management product is PPMA.
    - troubleshooting/known-issues.md:58 `powermt check_registration -f <license-file>`;
      Dell documents license install via `emcpreg -install` (KB 000021272); emcpreg is
      on 0 pages.
    - troubleshooting/common-issues.md:427, operations/common-issues.md:361,
      operations/cli-reference.md:78,560,741 use `class=symmetrix`; the 8.x CLI ref
      lists class=symm|powermax|unity|powerstore|... (no "symmetrix"). Also sets
      CLAROpt on the Symmetrix class.
    - security/authentication.md:60-63 sample output uses `hsv210..213` device names
      (HP EVA style), not emcpower pseudo devices; fabricated output.
    - release-notes.md:27 "6.2 | 2022-Q4 | NVMe-oF multipath GA": the Linux 6.2 guide
      is dated April 2017; the table is template-generated and wrong.
    - architecture/ports.md: PPMA ports 8443/9988 unsourced; PPMA 4.0 guide has a
      "Port reservation" section that was not readable (not verified either way);
      rpowermt/PP-VE CIM path not covered.
  - Cert research (2026-11-25): No Dell certification centres on PowerPath. The Dell
    catalog (49 exam codes parsed) has no PowerPath exam, and "PowerPath" and
    "multipath" score 0 hits in the 4 storage exam PDFs (PowerMax Operate D-PVM-OE-01,
    Install PowerMax D-PM-IN-23, Operate PowerStore D-PST-OE-23, Design Midrange
    D-MSS-DS-23). Fallback expert bar = Dell's own 8.x documentation set: PowerPath
    Family 8.x Product Guide (rev 4.0, Feb 2024, PP 8.2), PowerPath for Linux 7.5
    Installation & Administration Guide (rev 2.0, Mar 2023), PowerPath Family 8.x
    CLI & System Messages Reference, PPMA 4.0 Install & Config Guide (rev 6.0, Apr
    2026). Current versions on Dell support filters: Linux 8.2.1 P01, Windows 8.0 SP2,
    PP/VE 8.2 SP1 P01, PPMA 4.0 SP1. EOL dates not verified: kbdoc 000185734 lists
    PowerPath only as an affected product, with dates in .xlsx attachments that were
    not read.
    Sources (primary, vendor):
    https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges.html
    https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-PVM-OE-01-PowerMax_Operate_Exam_Description.pdf
    https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-PM-IN-23-Install_PowerMax_Exam.pdf
    https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-PST-OE-23-Operate_PowerStore_Exam.pdf
    https://learning.dell.com/content/dam/dell-emc/documents/en-english/D-MSS-DS-23-Design_Midrange_Exam.pdf
    https://www.dell.com/support/manuals/en-us/powerpathve-for-vmware/pp_product_guide_8x
    https://www.dell.com/support/manuals/en-us/powerpath-for-linux/pp_pub_core_linux_7x_install_guide/PREFACE?guid=guid-a24035ac-a151-4dd4-8250-7c36954bd28e&lang=en-us
    https://www.dell.com/support/manuals/en-us/powerpath-for-linux/pp_pub_8x_cli_reference/Revision-history?guid=guid-fb2a030c-cd3d-4261-8091-0d451a438dba&lang=en-us
    https://www.dell.com/support/manuals/en-us/powerpath-for-linux/pp_pub_8x_cli_reference/powermt-set-policy?guid=guid-01ab7582-d61c-43d7-a438-a7e16072e1c2&lang=en-us
    https://www.dell.com/support/manuals/en-us/powerpath-management-appliance/pp_ppma_4.0_iag/Revision-history?guid=guid-b3a6c32b-8d6a-4523-bf89-b517420e98df&lang=en-us
    https://www.dell.com/support/product-details/en-us/product/powerpath-for-linux/resources/manuals
    https://www.dell.com/support/product-details/en-us/product/powerpath-for-windows/resources/manuals
    https://www.dell.com/support/product-details/en-us/product/powerpathve-for-vmware/resources/manuals
    https://www.dell.com/support/product-details/en-us/product/powerpath-management-appliance/resources/manuals
    https://www.dell.com/support/product-details/en-us/product/powerpath/resources/articles
    https://www.dell.com/support/kbdoc/en-us/000185734/all-dell-emc-end-of-life-documents?lang=en
    https://www.dell.com/support/kbdoc/en-us/000064623/emc244795-powerpath-ve-served-licensing-cheat-sheet?lang=en
    Target bar: Can install, upgrade (incl. NDU and BFS), license, tune and troubleshoot
    PowerPath 8.x on Linux, Windows and ESXi and manage it via PPMA 4.0 and rpowermt,
    to the depth of the 8.x Product Guide, Linux Install/Admin Guide and CLI Reference.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: PowerPath
    8.x (0), rpowermt (0), emcpreg (0), autostandby (0), streamio/si policy (0), boot
    from SAN (0), NDU (0), CLP licensing (0), FPIN (0), SAN latency/path_latency (0),
    LVM filters (0), powermap/pseudo rename (0), PP/VE esxcli/VIB install (0), PPMA
    3.x/4.0 (0), CIM/5989 (0). Thin: PP/VE (6), PPMA (2), NVMe (2), served licensing (4),
    SymmOpt/CLAROpt named (2), least-I/O/blocks (2), host registration (1), flaky path
    (1), Migration Enabler/powermig (1), UEFI Secure Boot/MOK (1), vSphere lifecycle
    (1), MPIO (4). Adequate by count: powermt (20), path states alive/dead (18), powermt
    save/config (18), license wording (18), restore (14), emcpower/pseudo (14), ALUA (9),
    dm-multipath coexistence (9), iSCSI (9), upgrade (15). Phase B should: re-baseline
    all "Applies to:" and samples to 8.x (Linux 8.2.x, Windows 8.0 SPx, PP/VE 8.2 SP1,
    PPMA 4.0); fix the 5 flagged errors; add pages for the 8.x policy set (ad|co|lb|li|
    re|rr|si|so + addon_policy=ca, proto=scsi|nvme), path states incl. autostandby
    (asb:prox, asb:iopf) and proactive port-offline autostandby, emcpreg + CLP/served
    licensing, rpowermt + PP/VE install/NDU via PPMA, Linux BFS (emcpbfs_linux), kernel
    and OS upgrades, NDU, NVMe/TCP + ANA, LVM filters, Secure Boot MOK signing, PowerMax
    features (host registration, flaky path, SAN latency, FPIN), PPMA 4.0 deployment
    (OVA/TBZ-Docker/VHD), certificates and monitoring, and Migration Enabler.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks incl. new 71/72; one run
    covered these 7 items). Queue file only.
- [x] storage/products/dell/powerscale
  - Audit (2026-11-25): 27 pages / 11,496 lines; subdirs architecture(5),
    deploy(1), learning-path(1), operations(8), security(5), troubleshooting(5)
    + index.md, release-notes.md. Heavy pages: operations/cli-reference.md
    (2,603), scripts.md (1,265), procedures.md (978), security/authentication.md
    (916). "Applies to:" tally: 26/27 say OneFS/PowerScale "9.x" (6 phrasings,
    20x "PowerScale (Isilon) 9.x"). OneFS version mentions: 9.4.0.0 (8, all in
    sample output), 9.7 (4), 9.4 (3), 9.5 (2), 9.3 (2), 9.6/8.0/8.1/8.2 (1
    each); nothing newer than 9.8. Node models named: F200/F600/F900, H500/H600/
    H700/H7000, A300/A3000 only. Staleness/errors:
    operations/faq.md:20 "OneFS 9.7.x is the current recommendation" (Dell's
    OneFS Info Hubs index now lists 9.16.0.0 as newest); install-upgrade.md:
    28-34 + 69-73 version matrix tops out at "9.7.x/9.8.x Current GA";
    faq.md:20 "Isilon Management Interface (IMI)" is not a OneFS UI name found
    in any source fetched (suspect; OneFS docs say Web Administration);
    operations/cli-reference.md:103,284,322 "PowerScale H500" (Dell hardware
    hub lists it as "Isilon H500"); release-notes.md:25-29 template-invented
    features (e.g. "9.4 - DataAdvantage analytics", "9.7 - SmartFlash NVMe
    tier GA"), all marked "Not yet verified"; architecture/integrations.md:
    5,10,23,47-51 + ports.md:38 + design-standards.md:55,70 + procedures.md:
    102 + health-checks.md:85 still say "CloudIQ" (now Dell AIOps);
    integrations.md:49 conflates `isi cloud accounts create` (CloudPools) with
    AIOps telemetry; security/hardening.md:116 sample error text "Supported
    versions: 1.0, 1.1, 1.3" looks invented. Zero mention of PowerScale for
    Public Cloud / APEX File Storage (AWS/Azure) or of 2024+ nodes (F210/F710/
    F910/PA110/H710/H7100/A310/A3100).
  - Cert research (2026-11-25): Dell catalog now lists exactly three
    PowerScale exams, all re-coded "-01": D-PSC-DY-01 PowerScale Deploy,
    D-PSC-DS-01 PowerScale Design, D-PSC-MN-01 PowerScale Maintenance. No
    PowerScale Operate/Administrator exam exists (other products have Operate
    exams; PowerScale does not). Target = D-PSC-DY-01: its page says it
    validates the ability to "deploy, configure, monitor, and maintain"
    PowerScale; audience includes Storage Administrators; scope named:
    cluster creation, OneFS upgrades, access zones, SmartConnect, SMB/NFS,
    auth providers, SnapshotIQ, SyncIQ, SmartLock, quotas, dedupe, InsightIQ,
    HealthCheck, job engine, CAVA/ICAP antivirus. Domains+weights (DY-01):
    Install Nodes and Create Cluster 14% (front/back-end cabling, create
    cluster, remove/reformat/reimage node); Configure Cluster and Nodes Post
    Installation 62% (cluster config, OneFS upgrades/updates, SmartConnect
    multi-subnet, protocol settings, software modules, auth providers + access
    zones); Monitor and Troubleshoot 12% (performance, install InsightIQ,
    HealthCheck + event/alert notifications, basic troubleshooting, job engine
    best practices); Enable Data Protection 12% (data protection, CAVA/ICAP).
    Languages English/French; delivered by Pearson VUE (centre or OnVUE).
    Format (question count, duration, pass score) and a "requirements as of"
    date are NOT published on the DY-01 page and no DY-01 PDF was found (4 URL
    patterns 404). Predecessor D-PSC-DY-23 PDF (requirements as of 2024-02-21)
    gave 90 min and 8 domains (NAS/PowerScale/OneFS 13%, Foundations for
    Access 17%, Identity Mgmt/Authorization 10%, Client Access 13%, Data
    Protection and Layout 12%, Storage Pools 13%, Data Services 15%,
    Monitoring 7%) on OneFS 8.2 / Gen6 / InsightIQ 3.0; use it only as a
    detail checklist (RBAC vs ZRBAC, ID mapping, FEC/requested-vs-actual
    protection, isi get, neighborhoods/VHS, file filtering, DataIQ, S3).
    DS-01 domains: Discover 14%, Design and Plan 18%, Platform Infrastructure
    36%, Mgmt/Identity/Advanced Apps 24%, Monitor 8%. MN-01: Hardware Concepts,
    Hardware Maintenance (FRU/CRU), Hardware Installation, Implementation, 25%
    each. Product currency: Dell "PowerScale OneFS Info Hubs" (modified
    2026-11-03) lists OneFS 9.16.0.0 as newest (9.7-9.16 hubs); no OneFS 10.
    Dell's "OneFS Current Patches" KB is "no longer maintained". Dell support
    names the cloud offer "PowerScale for Public Cloud (Legacy)" -
    "software-defined, scale-out NAS (based on PowerScale OneFS) as a
    customer-managed offer in AWS and Azure". Hardware hub (modified
    2026-08-21) lists F910, F710, F210, PA110, F900, F600, F200, B100, P100,
    A300/A3000, H700/H7000 plus A310/A3100/H710/H7100 and "Dell PowerEdge
    R7725xd for Software Defined Storage".
    Sources (primary, vendor):
    https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges.html
    https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams.html?exam=D-PSC-DY-01
    https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams.html?exam=D-PSC-DS-01
    https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams.html?exam=D-PSC-MN-01
    https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-PSC-DY-23%20%20PowerScale%20Deploy.pdf
    https://www.dell.com/support/kbdoc/000152189/powerscale-onefs-info-hubs
    https://www.dell.com/support/kbdoc/en-au/000401512/onefs-9-13-0-0-documentation---powerscale-info-hub
    https://www.dell.com/support/kbdoc/en-ap/000184794/powerscale-onefs-current-patches
    https://www.dell.com/support/kbdoc/en-bg/000198853/hardware-powerscale-info-hub
    https://www.dell.com/support/product-details/en-pg/product/apex-file-storage-public-cloud/resources/articles
    Target bar: pass D-PSC-DY-01 (Deploy, 4 domains, 62% post-install config)
    on OneFS 9.x current (9.16), using DY-23 bullets as the detail checklist.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage:
    CAVA/ICAP antivirus (a named DY-01 objective), ZRBAC, neighborhoods, inline
    data reduction, DataIQ, file filtering, L3 cache, OneFS simulator,
    FRU/CRU, PowerScale for Public Cloud, 2024+ nodes. Thin: job engine 1,
    SSIP 2, file pool policies 2, SmartDedupe 2, ID mapping 2, isi get 2,
    groupnets 3, InsightIQ 3 (install/discover is a DY-01 objective), RBAC 3,
    SmartLock/WORM 3, upgrades 4, SupportAssist/SRS 4, Gen6/F-series nodes 4,
    CloudPools 6, node pools 7, SmartPools 9, SnapshotIQ 9, protection
    levels/FEC 9. OK: SMB 24, NFS 24, SyncIQ 24, quotas 17, SmartConnect 14,
    access zones 12, AD 11, HealthCheck 11, S3 11, HDFS 11, ACL/POSIX 11.
    Phase B should: (1) add dedicated pages for cluster creation/node
    add-remove-reimage + cabling, OneFS upgrade (rolling/simultaneous/
    parallel, patches, firmware), SmartConnect deep-dive (groupnet/subnet/
    pool, SSIP, multi-subnet DNS delegation), access zones + auth providers +
    ID mapping + RBAC/ZRBAC, job engine (jobs, impact policies, priorities),
    CAVA/ICAP antivirus, SmartLock (enterprise vs compliance), SmartDedupe +
    inline data reduction, InsightIQ install/monitor, HealthCheck + event/
    alert notifications, FEC/protection levels + isi get; (2) refresh version
    matrix/FAQ to 9.16 from the Info Hubs index, replace CloudIQ with Dell
    AIOps, add current hardware list and PowerScale for Public Cloud note;
    (3) purge or source release-notes.md. Overlap: InsightIQ (Dell product)
    currently lives at storage/products/netapp/insightiq (24 pages, 21 mention
    PowerScale/OneFS) - cross-link rather than duplicate; flag misfiling.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks incl. new 71/72; one run
    covered these 7 items). Queue file only.
- [x] storage/products/dell/powerstore
  - Audit (2026-11-25): 27 pages, 9,337 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). "Applies to:" 26/27 pages:
    23x "3.x", 3x "3.x / 4.x". STALE: PowerStoreOS matrix (kbdoc 000175213, mod.
    20 Nov 2026) newest is 5.1.0.0 (29 Oct 2026), 5.0.0.x (Jul-Oct 2026) and
    recommended 4.3.1.3 LTS2026 (17 Nov 2026). Zero mentions of PowerStoreOS 5.x,
    Gen 3 or the Gen 3 models PowerStore 1500/5500/9500 (no T/Q suffix, per InfoHub
    "What's new in PowerStoreOS 5.0"); only one 1200T and no 3200T/5200T/9200T/3200Q.
    Disproved/contradicted by Dell docs:
    - operations/faq.md:20 "3.5.x is the current recommendation" (matrix says
      4.3.1.3 LTS2026).
    - operations/install-upgrade.md:243,253,260,281-282 "4.5.x"/PowerStoreOS_4.5.2.1.bin
      (the matrix's newest 4.x rows are 4.4.0.0 and 4.3.1.x; no 4.5 row seen).
    - "500X" model at architecture/how-it-works.md:79, architecture/index.md:59,
      operations/install-upgrade.md:312 (the matrix lists X models 1000X-9000X only).
    - REST /api/rest/user/local (13 refs in 4 files: security/hardening.md:35,47;
      security/authentication.md:43,52,56; security/access-control.md:53,64,107,
      179,183; troubleshooting/common-issues.md:740,744). Dell's resource is
      /api/rest/local_user (kbdoc 000202473).
    - pstcli syntax: there are 4 incompatible styles. Dell CLI UG gives
      `pstcli [-d] [-port] [-u] [-p] [-ssl] [-header] <object> <action>`. Wrong
      forms: operations/cli-reference.md:60-277 (27x `-u admin "show /volume"`,
      verb-before-REST-path); operations/procedures.md:801,997,1035 (`-server`,
      `-user`, `volume list`); deploy/index.md:160,182 (`--address`, `--user`,
      `--password`, `volume query`); none of these switches/verbs are in the UG.
      cli-reference.md:271,274 `/appliance/<id>/metrics/...` is also wrong: Dell
      metrics use POST /api/rest/metrics/generate. Treat release-notes.md as invented.
  - Cert research (2026-11-25): Operate is still D-PST-OE-23 "Dell PowerStore
    Operate". There is NO -01 Operate: the ?exam=D-PST-OE-01 page is an empty shell
    and the -01 PDF is a 404. The catalog lists OE-23 alongside D-PST-DY-01 Deploy
    (replaces DY-23), D-PST-DS-00 Design, D-PSTE-DY-00 "PowerStore 5.x Deploy"
    (Elite), and achievements D-PST-MN-A-01 Maintenance, D-PST-DY-A-00 Gen3 Deploy
    and D-PST-ST-A-00 Gen3 Support. OE-23 domains (the exam page and PDF agree):
    Concepts & Features 5%, Administration 12%, Block Provisioning 17%, File
    Provisioning 17%, VMware Provisioning 17%, Remote Protection 17%, Migration
    15%. Format: 90 min; proctored at Pearson VUE/OnVUE; English and French.
    Requirements as of 6 Feb 2023; PDF (c) 2024; recommended training is
    PowerStore 3.0 courses (ESSTGD04768/04756/06766). Question count and passing
    score are not published (not verified). The blueprint covers "All PowerStore
    T and X models".
    Sources (primary, vendor): learning.dell.com certificationandbadges.html;
    available-exams.html?exam= D-PST-OE-23, D-PST-OE-01, D-PST-DY-23,
    D-PST-DY-01, D-PST-DS-00, D-PSTE-DY-00, D-PST-DY-A-00, D-PST-MN-A-01,
    D-PST-ST-A-00; .../D-PST-OE-23-Operate_PowerStore_Exam.pdf;
    .../D-PST-DY-23-Deploy_PowerStore_Exam.pdf; dell.com kbdoc 000175213
    (PowerStoreOS Matrix); dell.com/en-us/infohub/articles/what-s-new-in-
    powerstoreos-5-0; kbdoc 000202473 (REST session); support/manuals
    pwrstr-cliug "help-on-the-powerstore-cli-client"; pwrstr-apidevg
    "obtaining-login-session-information".
    Target bar: pass D-PST-OE-23 (7 domains above) using current PowerStoreOS
    4.3 LTS / 5.x behaviour, with Gen 3 deltas flagged.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: thin
    clones (0; 1 loose "thin-clone" hit), file system quotas 0, NDMP 0, vMotion /
    intercluster VM migration 0, intercluster/internal migration 0, Gen 3 /
    PowerStoreOS 5.x 0, File Metro 0, Multiparty Authorization 0. Thin: NVMe/TCP 1,
    vVol replication 1, RBAC (the word) 3, metrics/monitoring 5, AppsON 5, VASA 5,
    vVols 6, pstcli 6 (all mis-syntaxed), protection policy 7, host group 7, volume
    group 7, D@RE 8, LDAP 8, SMB 9, data reduction 9, snapshot refresh/restore 9.
    OK: replication 26, snapshot 20, PowerStore Manager 19, REST 19, migration/import
    17, iSCSI 16, metro 15, NFS 12, FC 12, NAS server 11. Phase B should: (1)
    rebase every "Applies to" on 4.3 LTS / 5.x and add a Gen 3 hardware page
    (1500/5500/9500, Unified-only, mixed-cluster rules); (2) fix the model table
    (drop 500X; add 1200T/3200T/5200T/9200T; 3200Q unverified) and the
    upgrade-path table against the
    matrix; (3) rewrite cli-reference.md in Dell's `<object> <action>` syntax and
    normalise all pstcli lines; (4) swap /user/local for /local_user and the
    metrics calls for /metrics/generate; (5) add exam-domain pages: thin clones +
    snapshot refresh/restore, file quotas + NDMP, VMware provisioning (vVols,
    VASA, VM protection policies, vMotion between clusters), block/file/vVol
    replication, internal (intercluster) migration and import; (6) add an OE-23
    domain map in learning-path/.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.
- [x] storage/products/dell/recoverpoint
  - Audit (2026-11-25): 27 pages, 5,395 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). "Applies to:" tally: 16
    "RecoverPoint 5.x", 6 "Dell EMC Storage", 1 "RP4VM 5.x / RP Classic 5.x", 1
    "RP4VM 5.x / 6.x", 1 "RecoverPoint 5.x / 6.x", 1 "Dell RecoverPoint 5.x / 6.x".
    Scope is mixed and unlabelled: mostly classic (physical RPA + array splitter),
    RP4VMs on 9/27 pages, vRPA on 4. Largest pages: operations/scripts.md (777),
    procedures.md (647), cli-reference.md (533), install-upgrade.md (524).
    Disproved against Dell docs:
    - Invented versions: "5.4.2.1" at troubleshooting/diagnostics.md:386,438,
      escalation.md:94,101, operations/install-upgrade.md:160,163,248,410,
      health-checks.md:137-144, cli-reference.md:98 (RP4VMs Info Hub goes
      5.3.4 -> 5.3.4.1 -> 6.0.1; there is no 5.4). "6.0.1.3 SP1" at
      escalation.md:277,312 (Info Hub has 6.0.1, 6.0.1.1, 6.0.1.2 only).
    - Splitter VIB "RecoverPoint-splitter-8.2.x" at install-upgrade.md:357-358,
      339 and health-checks.md:137-138; the real VIB is named
      RP-Splitter_RPESX-00.<rp-version> (KB 000225918), so `grep -i recoverpoint`
      at install-upgrade.md:148 does not match it. install-upgrade.md:141 uses
      --no-sig-check as a default step; Dell gives it only as a Secure Boot
      workaround for 5.3.4.1 on vSphere 8.
    - Made-up CLI: cli-reference.md:5,10 (get_all_rpas, get_rp_system_settings,
      fail_over_group, test_links, get_journal_full_percentage, set_rp_volume)
      and the menu-style "boxmgmt> enable image access / test failover / groups
      suspend|resume" at cli-reference.md:72-93. None of these are in the RP4VMs
      6.0.3 CLI guide. The real commands are get_rpa_states, get_system_settings,
      set_image_access_mode, disable_image_access, suspend_group/resume_group,
      pause_transfer/start_transfer and get_group_state. "boxmgmt cg
      enable_image_access" at troubleshooting/common-issues.md:81 and
      install-upgrade.md:462 is invented too. "rcpcli" at install-upgrade.md:5,10
      is not in any source.
    - release-notes.md:25-29 is the template table, all rows invented (it puts
      "RecoverPoint 6.0" against PowerMax, but 6.0.x is an RP4VMs release line).
      install-upgrade.md:35-40 version matrix and faq.md:20 ("5.3.x is the
      current recommendation") are not verified for classic.
    - REST paths /fapi/rest/5_1 and /fapi/rest/4_5 (scripts.md, cli-reference.md)
      follow the real /fapi/rest/<ver> pattern, but only community and third-party
      posts confirm it; no Dell REST guide was fetched.
  - Cert research (2026-11-25): Dell's catalog lists three live RecoverPoint
    Achievements (not full certifications): RecoverPoint Operate D-RP-OE-A-24,
    RecoverPoint Deploy D-RP-DY-A-24 and RecoverPoint for Virtual Machines
    D-RPVM-A-01.
    - Operate (as of 2024-02-03; 90 min, ~60 Qs, pass 63): Architecture/Solutions
      23%, Management 39% (CG planning, create/manage CGs, snap-based replication
      with XtremIO, MetroPoint CGs, distributed CGs, integrations), Operation 22%
      (snapshots, bookmarks, recovery in Unisphere for RP, modify protection),
      System Analysis 16% (Unisphere system info collection, analysis tools, CLI
      troubleshooting). Products named: RP 5.0, physical and virtual RPAs, RP4VMs,
      VNX/VMAX/XtremIO, vCenter, Connectrix.
    - Deploy (as of 2024-02-03; 90 min, ~60 Qs, pass 63): Concepts 7%, Cluster
      Installation 27% (physical/virtual RPA, EX/CL, Deployment Manager), Configure
      Arrays 27% (splitters for VNX, VPLEX, Unity and VMAX; XtremIO snap-based),
      Management 14%, Operations 10%, System Analysis 7%, Cluster Maintenance 10%
      (Deployment Manager: add RPAs, convert, change parameters).
    - RP4VMs D-RPVM-A-01 (as of 2024-08-14): only four topics are published
      (overview, deployment, administration, troubleshooting), with no weights.
      Use the 6.0.3 HTML5 Plugin Admin Guide chapters as the detailed bar:
      licensing, protect VMs/add copy, dashboard/alerts/limits/reports, bookmarks
      incl. KVSS app-consistent, automation/orchestration, test a copy, failover,
      recover production, vRPA clusters, CGs, group sets, email alerts, log
      collection, VMDK add/remove/auto-expand, cluster disaster recovery,
      VMkernel ports, load balancing, copy VM networking.
    - Versions: RP4VMs newest is 6.0.3 (Info Hub 000376653, modified 2025-10-03,
      lists 6.0.3, 6.0.2.1, 6.0.2, 6.0.1.2, 6.0.1.1, 6.0.1, 5.3.4.1, 5.3.4).
      Classic: newest Dell admin guide found is 5.1.4.5 (chapters: Dashboard,
      Protection, Recovery, RPA Clusters, Admin, Support, Troubleshooting, Events).
      Classic 5.3.x version and EOL are not verified: the Dell manuals listing
      showed no current docs, and the only Gen6 RPA hardware EOSL date
      (2027-01-31; end of sale 2024-01-31) comes from third-party sites.
    Sources (primary, vendor):
      https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges.html
      https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-RP-OE-A-24DellRecoverPointOperate.pdf
      https://education.dell.com/content/dam/dell-emc/documents/en-us/D-RP-DY-A-24DellRecoverPointDeploy.pdf
      https://education.dell.com/content/dam/dell-emc/documents/en-us/Dell%20RecoverPoint%20for%20Virtual%20Machines%20Achievement%20Description.pdf
      https://www.dell.com/support/kbdoc/en-us/000376653
      https://www.dell.com/support/manuals/en-us/recoverpoint-for-virtual-machines/rp4vms_vsphere_html5_admin_guide_6_0_3
      https://www.dell.com/support/manuals/en-us/recoverpoint-for-virtual-machines/rp_p_rp4vms_cli_guide_6_0_3
      https://www.dell.com/support/manuals/en-us/recoverpoint-cl/rp_p_administration_guide/getting-started
      https://www.dell.com/support/kbdoc/en-us/000225918
    Target bar: Pass D-RP-OE-A-24 + D-RP-DY-A-24 (classic) and D-RPVM-A-01 (RP4VMs,
    using the 6.0.3 Admin + CLI guides as the detailed objective list).
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage:
    repository volume, snap-based replication (XtremIO), snapshot consolidation,
    link policy, distributed CG, deduplication, MetroPoint. Thin: group sets 1,
    recover production 1, test a copy 1, Deployment Manager 1, PowerStore 1,
    orchestration 1, licensing 2, failback 3, CLR 3, compression 3, SRM/SRA 3,
    log collection 3, CRR 4, vRPA 4, vCenter plugin 4, RPMA 4, production/replica
    copies 4, VPLEX 5, CDP 6, Unity/XtremIO 6. Adequate by count: RPA 20, CG 21,
    journal 21, splitter 16, image access 13, failover 12, Unisphere for RP 9,
    bookmarks 8, REST 13, RPO 17, lag 14. Phase B should: (1) split the section
    into classic and RP4VMs with accurate "Applies to" (RP 5.x classic; RP4VMs
    5.3.4/6.0.x), or add an rp4vms/ subtree; (2) rewrite cli-reference.md from
    the 6.0.3 CLI guide's real command groups, and drop the boxmgmt menus,
    rcpcli and the six fake commands; (3) remove the 5.4.2.1, 6.0.1.3 and 8.2.x
    splitter strings and fix the RP-Splitter VIB name; (4) replace release-notes
    with the Info Hub version list; (5) add pages for Deployment Manager (install,
    add RPA, convert), array splitter config per array (VNX/Unity/VMAX/
    PowerMax/VPLEX), XtremIO snap-based replication, MetroPoint and distributed
    CGs, copy/link policies (sync/async, compression, dedup, snapshot
    consolidation), repository and journal sizing, test a copy / failover /
    recover production / failback flows, group sets, RP4VMs plugin workflows
    (protect VM, KVSS bookmarks, orchestration, VMkernel/networking), licensing,
    and log collection; (6) verify classic 5.3.x docs and Gen6 EOSL from Dell
    with entitled access.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.
- [x] storage/products/dell/srdf-a
  - Audit (2026-11-25): 27 pages, 4,210 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting); 361 lines mention a sym*
    command. Applies to: "SRDF/A" 15, "Dell EMC Storage" 7, 4 one-off variants
    (1 says PowerMax 2500/8500 PowerMaxOS 10.x). Versions: only "PowerMaxOS 10"
    x1; no Solutions Enabler / Unisphere version anywhere (current is 10.5 per
    KB 000189115). release-notes.md is the template "9.0/9.1/9.2/10.0" table, not
    evidence. Bulk is ops/troubleshooting (scripts 776, procedures 550, escalation
    415, diagnostics 383, common-issues 327, cli-reference 323); architecture is
    thin (how-it-works 95, design-standards 73). Accuracy problems vs Dell docs:
    - Wrong cycle time: "default 30s"/"Default cycle time is 30 seconds (minimum)"
      (index.md desc, architecture/how-it-works.md:28,42, operations/faq.md:28);
      faq.md:28 also says raise to "60-300 seconds". SE SRDF CLI guide: -cycle_time
      valid 1-60 s, default 15 s (Enginuity 5876 and later). design-standards.md
      expected output "Minimum Cycle Time (ms): 3" is invented (unit and value).
      escalation.md:221 / scripts.md:563,577 "Cycle Time: 2000 ms" likewise.
    - Cycle model wrong/incomplete: how-it-works.md:44-51 describes a single
      "active delta set" closed and sent; Dell (PowerMaxOS) = multicycle mode, one
      capture cycle + queue of transmit cycles on R1, receive + apply cycles on R2.
      Capture/transmit/receive/apply named on 0 pages (1 page only by "capture").
    - DSE mis-expanded as "Dynamic Synchronization Enabler" (deploy/index.md:71,
      operations/health-checks.md:63) and said to "throttle replication bandwidth"
      (deploy/index.md:73). DSE = Delta Set Extension (procedures.md:5 has it
      right): offloads SRDF/A cycle data to a Storage Resource Pool; auto-enabled
      on PowerMaxOS. Real commands: symrdf ... activate|deactivate -rdfa_dse.
    - "Journal"/"journal LUN" model invented (troubleshooting/known-issues.md:42,
      43,49,50,56; operations/faq.md:36). SRDF/A has no journal; spill-over is
      DSE to SRP.
    - Invented SYMCLI (not in SE 9.2 SRDF CLI guide option/action list):
      `symrdf createpair ... -rdfgtype asynch` used to create a group
      (deploy/index.md:57; real = `symrdf addgrp -label -rdfg -dir -remote_sid
      -remote_rdfg -remote_dir`); `symrdf addpair` (deploy/index.md:61,
      procedures.md:490, faq.md:39 `-type async`; real = `symrdf createpair -type
      R1 -rdf_mode async [-establish]`); `symrdf creategroup` (procedures.md:510);
      `symrdf ... dse enable` / `dse query` (deploy/index.md:73,
      health-checks.md:63); `dset show` (health-checks.md:61); `verifylink`
      (health-checks.md:62); `perf` / `perf summary` (health-checks.md:64,
      escalation.md:197); `showperf ... -delta_t` with DSE_LAG field
      (diagnostics.md:138,147,292,381); `check` (diagnostics.md:124); `queryall
      [-detail]` (procedures.md:286,296,299, cli-reference.md:46,152, scripts.md
      34,420,533,539,626,681,728); `resync` (common-issues.md:285); `sync`
      (procedures.md:270); `symcli -start` (common-issues.md:265); `-type RDF/A`
      / `-type A` as a mode selector on suspend/resume/failover/restore/establish
      (procedures.md:53,62,126-194,241) and `-planned` on failover
      (procedures.md:241) - not in the option list.
    - Witness referenced for SRDF/A (learning-path/index.md:38,46,81,84); witness
      is an SRDF/Metro construct. "iSLR (IP Short Range)" link type
      (how-it-works.md:85) not found in any Dell source read - not verified.
    - Lag thresholds (how-it-works.md:75-77 "2-5x"/">5x cycle") and bandwidth
      formula (+20%) are unsourced house rules.
  - Cert research (2026-11-25): No SRDF-specific Dell exam - Dell certification
    catalog lists PowerMax Operate D-PVM-OE-01, Design D-PVM-DS-01, Install
    D-PM-IN-23, Maintenance D-PM-MN-23 and no SRDF item. Bar is inherited from
    powermax (already verified): D-PVM-OE-01 Business Continuity Admin 20% (SRDF
    ops in Unisphere + SYMCLI) and Local/Remote Replication Concepts 10% (SRDF
    topologies); D-PVM-DS-01 Local/Remote Replication 19%. Dell doc facts
    confirmed this run: SRDF/A = dependent-write consistent copy "across any
    distance"; delta sets in timed cycles; single-session cycle switching by the
    array vs MSC (multiple groups, host-software-controlled switching);
    multicycle capture(N)/transmit queue/receive/apply; DSE offload to SRP, auto
    enabled; transmit idle = still tracking changes but unable to transmit
    (default on); `symrdf -sid -rdfg set rdfa [-cycle_time 1-60] [-priority 1-64,
    default 33] [-transmit_idle on|off] [-both_sides]`; group-level write pacing
    (5876+), enhanced group pacing paces to DSE rate (HYPERMAX OS R1),
    device-level pacing not supported on HYPERMAX OS+; `set mode` values sync,
    semi, acp_disk, acp_wp, acp_off, async (acp_wp unsupported with HYPERMAX OS+
    R1); failover syntax and semantics; SRDF/CG for both SRDF/S and SRDF/A.
    Sources (primary, vendor):
    https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges.html
    https://www.dell.com/support/manuals/en-us/powermax-2000/esd_p_srdf_intro
    .../esd_p_srdf_intro/asynchronous-mode?guid=guid-9a453bf2-6c1c-4323-bc65-8d3cd32bf6f0
    .../esd_p_srdf_intro/powermaxos-or-hypermax-os?guid=guid-c48b7646-ad94-4956-b783-5cda60b438f1
    .../esd_p_srdf_intro/powermaxos-or-hypermax-os?guid=guid-95d40276-315b-4d76-af9e-692961e6c702
    .../esd_p_srdf_intro/transmit-idle?guid=guid-55d01927-45a7-4845-bba5-5d9912199140
    .../esd_p_srdf_intro/srdf-consistency?guid=guid-d87ea858-4c6b-46af-a4ce-60847206ed8a
    https://www.dell.com/support/manuals/en-us/solutions-enabler/esd_p_se_srdf_family_cli_user_guide/preface
    .../esd_p_se_srdf_family_cli_user_guide/set-srdfa-group-cycle-time-priority-and-transmit-idle?guid=guid-c43c32dc-1ef5-4d14-82d6-d0405cb0ff72
    .../esd_p_se_srdf_family_cli_user_guide/activatedeactivate-srdfa-dse?guid=guid-84b39e0b-0cdd-49e7-8535-a1f564a45b59
    .../esd_p_se_srdf_family_cli_user_guide/manage-srdfa-write-pacing?guid=guid-eb870fcc-4fb7-4667-8b78-3c9be25d4b1a
    .../esd_p_se_srdf_family_cli_user_guide/set-the-srdf-mode?guid=guid-5c68db00-4c4b-4aa8-8354-092bb91c9ae4
    .../esd_p_se_srdf_family_cli_user_guide/symrdf-command-options?guid=guid-a9e9d226-0d0c-4156-8196-aff494ce3b72
    .../esd_p_se_srdf_family_cli_user_guide/create-an-srdf-group-and-add-pairs?guid=guid-b4ca6fa6-b49c-45d6-bd10-34b28eed6d8b
    .../esd_p_se_srdf_family_cli_user_guide/failover-to-target?guid=guid-f3481cd2-71c7-4556-8b66-e653bdfb7443
    https://www.dell.com/support/kbdoc/en-us/000226820/ibmi-srdf-migration-procedure
    Caveat: the online SRDF Family CLI guide is SE 9.2; no SE 10.x edition was
    reachable (docu PDFs 403/timeout). Re-check syntax against SE 10.5 in Phase B.
    Coordinator check (2026-11-25): Dell SE 10.0.0 SRDF Family CLI User Guide also
    gives set rdfa -cycle_time 1-60, default 15 s; DSE is set via `set rdfa_dse`
    (-autostart, -threshold 20-100). The SE 10.1 symrdf ref is on developer.dell.com.
    Target bar: D-PVM-OE-01 SRDF ops (Unisphere + SYMCLI) and replication concepts
    + D-PVM-DS-01 replication 19%, to the depth of Dell SRDF Introduction ch.
    "SRDF/A resilience and performance features" + SE SRDF CLI "SRDF/Asynchronous
    Operations".
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage:
    multicycle/legacy mode 0, SRP (DSE pool) 0, MSC 0, tolerance mode 0, semi 0,
    domino 0, addgrp/removegrp/modifygrp 0, invalid tracks 0, device bias 0,
    SRDF/Star 0, cascaded/R21 0, Smart DR 0. Thin: capture/receive/apply cycle 1,
    write pacing 1, compression 1, witness 1 (wrongly), concurrent 1, createpair
    1 (wrong use), set mode 1, adaptive copy 2, SRDF/Metro 2, swap/personality
    2, cycle_time option 3. Present: DSE 8 (2 mis-expanded), transmit idle 5,
    consistency group 7, establish 10, failover 13, suspend/resume 16, Unisphere
    13. Overlap: srdf-s duplicates the same template skeleton (27 pages, same
    file names, same invented verifylink/addpair/createpair -rdfgtype/resync
    patterns); powermax has 25/27 pages mentioning SRDF. Phase B should: (1)
    purge invented commands above and rebuild cli-reference from SE SRDF CLI
    (addgrp, createpair -rdf_mode async -establish, set rdfa, activate -rdfa_dse,
    -rdfa_pace/-rdfa_wpace, query -rdfa, set mode, failover/failback/split/
    restore/update/swap); (2) fix cycle time to 15 s default / 1-60 s range and
    remove 30 s / ms values; (3) rewrite how-it-works around multicycle
    capture/transmit/receive/apply, MSC vs single-session, DSE->SRP, transmit
    idle, write pacing, write folding, SRDF/A Auto Recovery; (4) delete journal
    and witness content; (5) add SRDF/A in concurrent/cascaded/Star topologies;
    (6) decide canonical home: keep SRDF/A-specific mechanics here, link shared
    SRDF basics (groups, pair states, failover/failback) to one page shared with
    srdf-s/powermax; (7) add Unisphere 10 SRDF/A workflows and SE 10.x version
    pinning.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.
- [x] storage/products/dell/srdf-s
  - Audit (2026-11-25): 27 pages, 4,527 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting); 463 lines mention a sym*
    command. Applies to: "SRDF/S" 17, "Dell EMC Storage" 5, 4 one-off variants
    incl. "SRDF/S (Metro) on PowerMax 2500/8500 running PowerMaxOS 10.x"
    (troubleshooting/escalation.md:14, conflates SRDF/S with SRDF/Metro).
    Versions: "PowerMaxOS 10" x1, "SE 9" x1, "HYPERMAX OS 9.0" x1 (no such
    HYPERMAX version); no current SE/Unisphere 10.5 mention. release-notes.md is
    the template table (e.g. "10.1 - 1 ms synchronous replication target") - not
    evidence. Bulk is procedures 1,126, health-checks 599, common-issues 427,
    escalation 414, diagnostics 396; how-it-works only 77 lines. Accuracy problems
    vs Dell docs:
    - Distance/latency: Dell SRDF Introduction says recommended distance is 200 km
      (125 miles) or less; it gives no RTT limit. KB invents and contradicts RTT
      caps: <=10 ms (index.md:4,9, deploy/index.md:43,63, operations/faq.md:28,
      health-checks.md:161-162, procedures.md:855) vs <=5 ms
      (troubleshooting/known-issues.md:38,46, diagnostics.md:205-207,393,
      architecture/ports.md:34,46,75) vs "typically <1 ms"
      (escalation.md:70). faq.md:47 "adds ~2x RTT" contradicts diagnostics.md:206
      "5 ms RTT adds 5 ms". The RTT/distance tables (how-it-works.md:56-61,
      design-standards.md:22-27) are unsourced; procedures.md:736-737 shows
      "Distance: 450 km / Latency: 2.3 ms" (beyond Dell's 200 km guidance).
      design-standards.md has an orphan "Where 1.25 = 25% headroom" with no
      formula.
    - ports.md:46 gives TCP 3260 (iSCSI) for GigE SRDF - not verified as SRDF
      port; treat as suspect.
    - set mode syntax wrong: `set mode adaptivecopy` (operations/faq.md:31),
      `set mode synchronous` (health-checks.md:581), `setmode -sync` /
      `setmode -acp_disk` (cli-reference.md:124,127). Valid: `symrdf -g|-cg|-sg
      |-f ... set mode sync|semi|acp_disk|acp_wp|acp_off|async` (-sg/-f also need
      -sid -rdfg); procedures.md:477,526 use -sid -rdfg alone with no -g/-sg/-f.
      health-checks.md:581 claims the array "temporarily switched to adaptive copy
      due to link congestion" - no Dell support found; not verified, likely wrong.
    - Invented SYMCLI (absent from SE 9.2 SRDF CLI option/action list):
      `createpair ... -rdfgtype synchronous` to create a group
      (deploy/index.md:51; real = `symrdf addgrp`); `addpair`
      (deploy/index.md:55, procedures.md:1040, faq.md:39 `-type sync`; real =
      `createpair -type R1 -rdf_mode sync -establish`); `creategroup`
      (procedures.md:1064); `verifylink` (procedures.md:855,858,
      health-checks.md:163); `check` (procedures.md:82, health-checks.md:317);
      `resync` (cli-reference.md:75, common-issues.md:118,176); `perf summary`
      (escalation.md:172); `symrdf start` (escalation.md:158); `wait -sync`
      (backup-restore.md:60); `-type S` as a mode selector on
      failover/resume/establish/restore (procedures.md:50,228-240,621,627,
      health-checks.md:581). escalation.md:54 warns against "--force" (real flag
      is -force).
    - SRDF/Metro, witness, bias and Star appear only in passing (cli-reference.md
      115-127 "Swap & Metro Operations" has no Metro commands).
  - Cert research (2026-11-25): No SRDF-specific Dell exam (catalog lists only
    PowerMax Operate D-PVM-OE-01, Design D-PVM-DS-01, Install D-PM-IN-23,
    Maintenance D-PM-MN-23). Bar inherited from powermax (verified there):
    D-PVM-OE-01 Business Continuity Admin 20% + Local/Remote Replication
    Concepts 10%; D-PVM-DS-01 Local/Remote Replication 19%. Dell doc facts
    confirmed this run: SRDF/S = real-time mirror, host ack only after data is in
    cache on both arrays, recommended <=200 km (125 mi); SRDF modes sync, async,
    active (Metro), adaptive copy disk / write-pending, domino modes; SRDF/CG
    suspends all group mirroring on a failed R1->R2 write, available for SRDF/S
    and SRDF/A; concurrent SRDF/S with ECA; Star needs SRDF/A recovery links,
    symstar-only control, SE 10.0+ for PowerMaxOS 10 (6079), no Metro/
    RecoverPoint overlap; SRDF/Metro witness = Array Witness or vWitness,
    preferred-winner negotiation, Device Bias fallback, online SRDF/S->Metro
    conversion, Smart DR; `set mode` values and acp_wp restriction;
    `addgrp` syntax incl. -witness, -fibre|-gige; failover semantics (R1 WD, R2
    RW, links suspended).
    Sources (primary, vendor):
    https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges.html
    https://www.dell.com/support/manuals/en-us/powermax-2000/esd_p_srdf_intro
    .../esd_p_srdf_intro/synchronous-mode?guid=guid-c4260bfe-543b-4624-8f84-220c0f1e428e
    .../esd_p_srdf_intro/srdf-consistency?guid=guid-d87ea858-4c6b-46af-a4ce-60847206ed8a
    .../esd_p_srdf_intro/witness?guid=guid-9000ef02-adda-4d6c-aff0-c25d0a5334e9
    .../esd_p_srdf_intro/srdfstar-restrictions?guid=guid-43a14336-9268-4f76-a49e-407b7f95ebd1
    https://www.dell.com/support/manuals/en-us/solutions-enabler/esd_p_se_srdf_family_cli_user_guide/preface
    .../esd_p_se_srdf_family_cli_user_guide/set-the-srdf-mode?guid=guid-5c68db00-4c4b-4aa8-8354-092bb91c9ae4
    .../esd_p_se_srdf_family_cli_user_guide/symrdf-command-options?guid=guid-a9e9d226-0d0c-4156-8196-aff494ce3b72
    .../esd_p_se_srdf_family_cli_user_guide/create-an-srdf-group-and-add-pairs?guid=guid-b4ca6fa6-b49c-45d6-bd10-34b28eed6d8b
    .../esd_p_se_srdf_family_cli_user_guide/failover-to-target?guid=guid-f3481cd2-71c7-4556-8b66-e653bdfb7443
    https://www.dell.com/support/kbdoc/en-us/000226820/ibmi-srdf-migration-procedure
    Caveat: online SRDF CLI guide is SE 9.2; SE 10.x edition not reachable.
    Coordinator check (2026-11-25): a Dell SE 10.0.0 SRDF Family CLI User Guide exists
    (esd_p_se_srdf_family_cli_user_guide_10) and an SE 10.1 symrdf reference on
    developer.dell.com; Phase B should verify syntax against those, not SE 9.2.
    Target bar: D-PVM-OE-01 SRDF ops + replication concepts and D-PVM-DS-01
    replication 19%, to the depth of Dell SRDF Introduction (modes, states,
    consistency, 3/4-site topologies, Metro resilience) + SE SRDF CLI basic
    control, dynamic, consistency group, concurrent, cascaded, Star, Metro ops.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage:
    multicycle/cycle 0, DSE 0, write pacing 0, MSC 0, tolerance mode 0, semi 0,
    addgrp/removegrp/modifygrp 0, cascaded/R21 0, Smart DR 0, compression 0.
    Thin: domino 1, concurrent 1, transmit idle 1, swap/personality 1, witness
    2, SRDF/Star 2, createpair/deletepair 2 (wrong use), 200 km 2, device bias
    3, consistency group 4, adaptive copy 4 (wrong syntax), set mode 4.
    Present: invalid tracks 5, SRDF/Metro 8 (mostly as a distance band, not the
    product), establish 11, pair states 11, failover 19, suspend/resume 14,
    Unisphere 11. Overlap: same 27-file template as srdf-a with near-identical
    invented commands; powermax 25/27 pages mention SRDF; no SRDF/Metro section
    exists, so Metro content has no home. Phase B should: (1) purge invented
    commands and fix set mode syntax; (2) replace all RTT caps with Dell's
    200 km recommendation plus a sourced latency method (or "not specified by
    Dell"); (3) add a proper modes page (sync/semi/async/active/acp_disk/acp_wp,
    domino, ECA, SRDF/CG); (4) add SRDF/Metro (witness types, bias, Smart DR,
    online SRDF/S->Metro conversion, -metro createpair) or create a sibling
    srdf-metro section and move "SRDF/S (Metro)" text there; (5) add
    concurrent/cascaded/Star (symstar) with SRDF/S legs; (6) one shared SRDF
    fundamentals page (groups via addgrp, pair states, failover/failback/
    restore/swap) linked from srdf-a, srdf-s and powermax instead of three
    copies; (7) Unisphere 10 SRDF workflows and SE 10.5 version pinning.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.
- [x] storage/products/dell/unity
  - Audit (2026-11-25): 27 pages, 10,897 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). "Applies to:" tally:
    21 "Unity XT", 2 "Dell EMC Storage", 1 each "Unity XT 380F/480F/680F/880F OE 5.x",
    "Unity XT / UnityVSA, OE 5.x", "Dell Unity XT / Unity 500 / UnityOS 5.x".
    Bulk is in cli-reference.md (1,720), scripts.md (1,848), procedures.md (972),
    diagnostics.md (816). Zero mentions of OE 5.5 anywhere; Dell's OE Matrix
    (kbdoc 000020641) lists 5.5.5.0.5.073 (1 Oct 2026) as latest and 5.5.4.0.5.037
    as Recommended (Target) since 24 Aug 2026.
    Stale/wrong versions:
    operations/install-upgrade.md:31 calls 5.4.x "Current recommended release";
    :33-34 date 5.0.x to 2020 (5.0.0 GA 27 Jun 2019) and invent end-of-support
    years Dell's matrix does not publish. :44 "any version within two major
    versions back can typically upgrade directly" contradicts the OE Matrix note
    that systems older than 5.1 must go to 5.4.1 before 5.5. The pre-5.5 TLS
    1.0/1.1 disable prerequisite and the .LIC-to-.XML license conversion needed
    before 5.5.3+ are absent; deploy/index.md:105 still says upload the `.lic` file.
    release-notes.md:25-29 (template table) has wrong dates for every row:
    5.4 "2024-Q2" (8 Feb 2024), 5.3 "2023-Q3" (5 May 2023), 5.2 "2022-Q4"
    (29 Apr 2022), 5.1 "2022-Q1" (21 Jun 2021), 5.0 "2021-Q2" (27 Jun 2019); no 5.5.
    security/hardening.md:414,416 show "OE 4.7.1.0"/"OE 4.8.0.1", which do not exist
    (4.x ended at 4.5.1). Sample outputs use made-up builds 5.1.0.0.5.123/.999/.007
    (cli-reference.md:53,224,1625; diagnostics.md:114,743; escalation.md:97).
    Lifecycle: the KB says "Unity XT hardware is end-of-new-sales" for the whole
    family (install-upgrade.md:38,59), with no dates. Dell's EOL Security Support
    Policy (kbdoc 000208328) lists only "Dell Unity AFA" with EOL 2025-08-01 and
    EoSecS 2030-07-31, plus UnityVSA EOL 2025-12-31 / EoSecS 2028-12-31. Hybrid
    Unity XT is not listed there, so its sale status is not verified. The KB's
    21 "Applies to: Unity XT" pages and index.md present Unity as current with no
    lifecycle banner. The PowerStore migration content (install-upgrade.md:61-68)
    lists VPLEX and host-based methods only. Native PowerStore import of Unity is
    not mentioned (not verified this session).
    Invented uemcli object paths, disproved by the Dell Unity Family Unisphere CLI
    User Guide (unity_p_cli_user_guide), counts are occurrences:
    `/sys/sw` x16 (e.g. install-upgrade.md:54-55, hardening.md:51,404); Dell uses
    `/sys/soft/ver show` and `/sys/upgrade create -type software`, with upload done
    by the `-upload` switch. `/env/health` x31 (install-upgrade.md:47,
    escalation.md:67); Dell uses `/sys/general healthcheck`. `/stor/config/lun`
    x31 and `/stor/config/lunacl` x19 (diagnostics.md:364, common-issues.md:98);
    Dell uses `/stor/prov/luns/lun`. `/rep/session` x12 (install-upgrade.md:50,
    procedures.md:31); Dell uses `/prot/rep/session`. `/user/ldap` x8
    (authentication.md:54); Dell uses `/net/ldap`. `/nas/server` x14
    (common-issues.md:114); Dell uses `/net/nas/server`. `/stor/config/fs` x13
    (common-issues.md:113); Dell uses `/stor/prov/fs`. `/prac/alert` x16 and
    `/sys/alert` x16 (authentication.md:377, escalation.md:68); Dell uses
    `/event/alert/hist`. `/sys/security/keymanager` (encryption.md:173,490); for
    D@RE Dell uses `/prot/encrypt`. The REST paths in the KB (/api/types/<type>/instances
    form) were not checked against the REST API Reference Guide.
  - Cert research (2026-11-25): Dell's live catalog (certificationandbadges.html)
    lists two Unity exams, "Unity Operate" D-UN-OE-01 (EN/FR) and "Unity Deploy"
    D-UN-DY-01 (EN/FR/JA). The per-exam pages carry blueprints but give no question
    count, duration or retirement date. D-UN-OE-01 has 4 domains: Unity
    Administration 30% (RBAC, perf monitoring/reporting, manage storage, HW/SW
    update, service tasks), Block Provisioning 34% (block data protection, block
    storage, host access), File Provisioning 24% (file data protection, file
    storage), VMware Integration 12% (provision storage, host access types).
    D-UN-DY-01 has 4 domains: Concepts/Features/Architecture 28%, Installation
    and Preparedness 20%, Data Protection and Mobility 18%, Provisioning and Host
    Access 34%. The predecessor D-UN-OE-23 PDF (as of 6 Feb 2023, 90 min) gives the
    detailed objectives: dynamic vs traditional pools, dynamic pool expansion and
    rebuild, block/file/VMware datastores, host and NAS (SMB/NFS) access, FAST
    Cache, host I/O limits, File Level Retention, UFS64 and quotas, data reduction,
    FAST VP, thin clones, local LUN Move and NAS server mobility, snapshots, and
    sync/async replication. D-MSS-DS-23 (Midrange Design, Unity + PowerStore,
    48 Q / 90 min) still has a PDF but no longer appears in the live catalog
    (treat it as likely retired; no notice found). It is design and sizing
    focused, so it is a poor fit. Pick D-UN-OE-01 as primary, with D-UN-DY-01 for
    install/service objectives.
    Sources (primary, vendor):
    https://www.dell.com/support/kbdoc/en-us/000020641 (Unity OE Matrix);
    https://www.dell.com/support/kbdoc/en-us/000208328 (EOL Security Support Policy);
    https://www.dell.com/support/kbdoc/en-us/000126652 (Unity Info Hub);
    https://www.dell.com/support/manuals/en-us/unity-480/unity_p_cli_user_guide
    (+ topics view-system-software-versions, upgrade-the-system,
    create-upgrade-sessions, create-luns, perform-a-system-health-check,
    view-storage-processor, view-replication-sessions, create-snapshots,
    view-file-systems, view-nas-servers, view-user-accounts, view-ldap-settings,
    view-data-at-rest-encryption-settings-physical-deployments-only,
    view-alert-history);
    https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges.html;
    https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams.html?exam=D-UN-OE-01;
    https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams.html?exam=D-UN-DY-01;
    https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams/unity-operate.html;
    https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-UN-OE-23-Operate_Unity_Exam.pdf;
    https://learning.dell.com/content/dam/dell-emc/documents/en-us/D-UN-DY-23-Deploy_Unity_Exam.pdf;
    https://learning.dell.com/content/dam/dell-emc/documents/en-english/D-MSS-DS-23-Design_Midrange_Exam.pdf
    Target bar: Dell Unity Operate D-UN-OE-01 (+ D-UN-DY-01 install objectives),
    with the D-UN-OE-23 PDF objectives as the detail layer; on OE 5.5.x.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: File
    Level Retention/FLR 0, host I/O limits 0, UFS64 0, LUN Move 0, quotas 0,
    traditional pool 0, multiprotocol 0, tenants 0, CEPA/CAVA 0, OE 5.5 0,
    Dell AIOps 0 (CloudIQ 4), MetroSync 0. Thin: dynamic pool 1, thin clone 1,
    NAS server mobility 1, consistency group 2, FAST VP 2, vVols 3, D@RE 4,
    data reduction 4, UnityVSA 4, RBAC 4, datastore 5, sync 5 / async 4
    replication, PowerStore 5, NDU 5. Adequate by mention: pool 21, LUN 20,
    NFS 20, SMB/CIFS 17, snapshot 16, NAS server 14, iSCSI 18, FC 14, uemcli 21,
    Unisphere 23, host access 12, LDAP 9, REST 10.
    Phase B should: (1) add a lifecycle banner (Unity AFA EOL 2025-08-01,
    EoSecS 2030-07-31; UnityVSA EOL 2025-12-31) and rewrite install-upgrade.md
    from the OE Matrix (5.5.4 target, 5.5.5 latest, 5.1/5.4.1 hop, TLS and .XML
    license prerequisites). (2) Replace every invented uemcli path with the CLI
    User Guide object paths listed above, and regenerate the sample outputs with
    real build strings. (3) Delete or rebuild the release-notes.md table.
    (4) Write new pages for the zero-coverage exam objectives: FLR, host I/O
    limits, UFS64 and quotas, LUN Move and NAS server mobility, thin clones,
    dynamic vs traditional pools (expansion and rebuild), and VMware
    datastores/vVols. (5) Expand sync/async replication (interfaces,
    connections, failover/failback) and data reduction/FAST VP/FAST Cache.
    (6) Verify the REST API paths against the REST API Reference Guide.
    (7) Rename CloudIQ to Dell AIOps.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.
- [x] storage/products/dell/vplex
  - Audit (2026-11-25): 27 pages, 7,275 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). "Applies to:" tally:
    21x "VPLEX", 2x "VPLEX GeoSynchrony 6.x", 2x "Dell EMC Storage", 1x "VPLEX
    VS2 / VS6", 1x "VPLEX 6.x". Version claims are wrong or unsourced:
    operations/install-upgrade.md:31 says GeoSynchrony 6.2.x released "2023-2024"
    (Dell's manuals list the 6.2 CLI Reference Guide dated 2020-01-15).
    install-upgrade.md:92 calls VS2 "current director hardware" (the exams cover
    VS2->VS6 upgrades). install-upgrade.md:93 "GS400/GS200" and
    release-notes.md:25 "6.2 2024-Q2 cloud provider metadata sync" look invented.
    Neither matches anything in Dell's docs. Current code per Dell manuals page:
    GeoSynchrony 6.2 SP2 Patch 1 (6.2.2.1), release notes updated 2026-07-21; the
    KB never mentions SP2. security/hardening.md:139 sample output "6.2.1.0.0".
    CLI checked against the 340-command index of Dell's VPLEX GeoSynchrony 6.2
    SP2 CLI Reference Guide; KB commands missing from it: consistency-group
    add-virtual-volume / remove-virtual-volume (singular; real ones are plural)
    operations/procedures.md:186,204; consistency-group detach/attach :273,277;
    consistency-group suspend/resume :694,702; device migrate :394; device suspend
    :459; device rebuild :486 (also troubleshooting/common-issues.md:332); device
    create :560,585; device extend/show :615,620; device resume
    common-issues.md:412; data-migration show/create/start/commit/destroy
    procedures.md:661, operations/cli-reference.md:517-534 (real: dm migration
    *, batch-migrate *); storage-volume claim-storage-volumes procedures.md:551
    (real: storage-volume claim); distributed-device create deploy/index.md:392
    (real: ds dd create); extent expand / storage-volume rediscover
    cli-reference.md:217-218; collect-support-log backup-restore.md:49 (11
    pages; real: collect-diagnostics); storage-view create/add-ports/
    add-initiator-ports/add-virtual-volumes and initiator-port register with no
    "export" prefix security/access-control.md:117-203 (17 hits; real: export
    storage-view create/addport/addinitiatorport/addvirtualvolume, export
    initiator-port register). Not verified (only the command index was read, not
    the syntax pages): "vplexcli -q -e" wrapper (203 hits, security/
    hardening.md:132), "health-check --full" (29 hits, hardening.md:206), the
    /distributed-storage/consistency-groups path (33 hits, troubleshooting/
    common-issues.md:128), /distributed-storage/witness procedures.md:425.
  - Cert research (2026-11-25): Dell's catalog lists 2 VPLEX Achievement exams.
    D-VPX-OE-A-24 "VPLEX Operate" (EN/FR) domains: VPLEX Concepts 25%, Storage
    Provisioning 35%, Volume Management and Protection 25%, Monitoring 15%.
    D-VPX-DY-A-24 "VPLEX Deploy" (EN/FR/JA) domains: Concepts 13%, Installation
    and Setup 23%, Storage Provisioning 20%, Volume Mgmt and Protection 20%,
    Monitoring 10%, Upgrades and Troubleshooting 13%. Topics include VS2/VS6 and
    VS2->VS6 upgrade, I/O operations, encapsulation, distributed devices,
    device/extent mgmt, expansion, data migration, RecoverPoint/MetroPoint,
    ESRS events, SNMP, performance monitors, VPLEX Witness install, data
    collection, and topology expansion. Related: D-MN-OE-23 "Metro Node Operate"
    (successor platform) is also listed. Lifecycle: no VPLEX end-of-sale or EOSL
    notice found in a fetched vendor source. KB 000208328 (EOL security support
    policy) does not mention VPLEX. GeoSynchrony 6.2 SP2 P1 docs published
    2026-04 and 2026-07, so the platform is still maintained. Dell KB 000414580
    (from search results only) says VPLEX SRA 6.1.0.126 is End of Support.
    Sources (primary, vendor):
      https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges.html
      https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams.html?exam=D-VPX-OE-A-24
      https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams.html?exam=D-VPX-DY-A-24
      https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams.html?exam=D-MN-OE-23
      https://www.dell.com/support/product-details/en-us/product/vplex-vs6/resources/manuals
      https://www.dell.com/support/product-details/en-us/product/vplex-geosynchrony/resources/manuals
      https://www.dell.com/support/manuals/en-us/vplex-vs6/vplex_p_cli_guide_6.2sp2/Preface?guid=guid-34bc5f29-2b6e-4f6b-aa02-94915d3fad71&lang=en-us
      https://www.dell.com/support/manuals/en-us/vplex-vs6/vplex_p_releasnotes_6.2.2p1/Release-Notes?guid=guid-dab7c0b6-9dba-463f-abb2-eac78c43ca56&lang=en-us
      https://www.dell.com/support/kbdoc/en-us/000208328
    Target bar: D-VPX-DY-A-24 VPLEX Deploy (superset of D-VPX-OE-A-24 Operate)
    on GeoSynchrony 6.2 SP2 P1 (6.2.2.1), VS2/VS6.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage:
    logging volumes, meta-volume/metadata volume, encapsulation, batch-migrate /
    dm migration (real mobility CLI), performance monitors (monitor create /
    report create-monitors), MetroPoint, detach rule-sets (ds rule-set /
    consistency-group set-detach-rule), cluster-witness configure/enable,
    collect-diagnostics, export storage-view, ds dd create, VPLEX Integrated
    Array Services, VS2->VS6 upgrade. Thin: ESRS/Secure Connect Gateway 2, NDU
    3 (1 for "ndu " CLI), VS6 3, VPLEX Local 4, winner/detach 2-4, Cluster
    Witness 3 ("witness" 17), SNMP/syslog 6, mobility 6, SolVe 6, rebuild 8,
    RecoverPoint 8, extents 9. Covered (but CLI largely wrong): Metro 22,
    VPlexcli 20, director 18, distributed devices 16, storage views 16,
    consistency groups 15, GeoSynchrony 15, health-check 15, virtual volumes 13,
    Unisphere 11. Phase B should: (1) rewrite every CLI block against the 6.2
    SP2 CLI Reference Guide (start with procedures.md, cli-reference.md,
    access-control.md, common-issues.md, diagnostics.md, deploy/index.md);
    remove the made-up device/data-migration/cg suspend commands and switch to
    "export storage-view", "ds dd", "dm migration"/"batch-migrate",
    "collect-diagnostics"; (2) replace the install-upgrade.md version matrix and
    release-notes.md table with the dates on Dell's manuals page (6.2 2020 ->
    6.2 SP1 2024 -> SP2 2026 -> SP2 P1 2026-07); drop GS400/GS200 and make
    VS6 the current platform; (3) add pages for meta/logging volumes, detach
    rules and winner selection, Witness install, encapsulation, mobility/batch
    migration, performance monitoring/SNMP/ESRS, RecoverPoint/MetroPoint, NDU and
    VS2->VS6; (4) add a lifecycle note: no EOL found; Metro node is the
    successor exam track.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.

### Storage — NetApp
- [x] storage/products/netapp/insightiq
  - Audit (2026-11-25): 24 pages, 1,937 lines, 16 dirs (architecture/ capacity/
    cli-reference/ deploy/ design-standards/ integration/ learning-path/ lifecycle/
    operations/ performance/ reports/ scripts/ security/ troubleshooting/
    vendor-support/ workloads/). "Applies to:" 16x "InsightIQ" (no version),
    2x "NetApp ONTAP 9.x" (release-notes.md:8, operations/faq.md:10), 2x "NetApp
    InsightIQ 4.x (formerly Isilon InsightIQ)" (architecture/ports.md:16,
    troubleshooting/known-issues.md:14). MISFILED: InsightIQ is Dell PowerScale
    software (Dell manuals page is product "powerscale-insight-iq"); 19/24 pages
    mention OneFS, 15 PowerScale, 8 Isilon; all 24 carry the `netapp` tag. Move to
    storage/products/dell/insightiq/ next to dell/powerscale/ (and retag).
    (Aside: netapp/superna-eyeglass is also a PowerScale-ecosystem tool; check.)
    NetApp-attribution errors: vendor-support/index.md:4,9,14,27,29 (support "by
    NetApp", mysupport.netapp.com, NetApp IMT); lifecycle/index.md:35,42 and
    architecture/how-it-works.md:135 (NetApp IMT for OneFS compat; Dell uses the
    PowerScale OneFS Supportability and Compatibility Guide); operations/faq.md:20
    ("NetApp PowerScale"); cli-reference/index.md sample output "NetApp InsightIQ
    Service"; learning-path/index.md:32,36,38,78,91 (ONTAP data collection);
    known-issues.md:59 and ports.md:95 link to netapp/ontap.
    Versions STALE: content is InsightIQ 4.x-era (4.x/3.x on 6 pages; "4.2.x is the
    latest release" operations/faq.md:20; lifecycle/index.md:40-41 4.x/OneFS
    matrix; deploy/index.md:53). Zero pages mention InsightIQ 6.x; Dell's current
    release is 6.4.0 (RN Sep 2026, IG Nov 2026). release-notes.md:25-29 rows
    (3.2..5.1 with invented feature blurbs/dates) are template filler.
    Disproved by Dell 6.4.0 docs (flag for rewrite):
    - deploy/index.md:69,116 web UI on http :8080, default admin/insightiq -> UI is
      port 8000 (API Gateway, HTTPS inbound); Simple OS user is "administrator".
    - deploy/index.md:70 PAPI on 8083 -> OneFS connection is TCP 8080 (and
      contradicts the KB's own ports.md:49). ports.md:42 "443 web UI" also wrong.
    - deploy/index.md:72-109 node-locked .lic + `/usr/local/insight/bin/
      iq_apply_license` + `systemctl restart insightiq`: no licence step in 6.4.0 IG
      TOC (install -> EULA -> change password -> add cluster); invented.
    - deploy/index.md:56 ISI_PRIV_LOGIN_PAPI/ISI_PRIV_STATISTICS custom user ->
      Dell: built-in OneFS account `insightiq` (disabled by default; enable via
      `isi auth users modify insightiq --enabled yes`), ISI_PRIV_PERFORMANCE read
      needed for Partitioned Performance report.
    - deploy/index.md:58-67 sizing 4 vCPU/8 GB/200 GB, "RHEL/CentOS 7" -> Simple:
      8 vCPU, 16 GB, 1.5 TB thin, HW v15+, ESXi 8.0U3/9.0 or Workstation 17;
      Scale: RHEL/SLES/Ubuntu via tar.gz script. CentOS not listed.
    - deploy/index.md:150-156 retention 14d/90d/2y, configurable -> raw 24 h,
      5 min 1 wk, 15 min 1 mo, 3 h indefinite; design-standards.md:31 "5-second
      samples 14 days" also wrong.
    - Services/logs: `systemctl status iiq|iiq-collector|insightiq`
      (operations/index.md:42,93; troubleshooting/index.md:19,25; deploy:229;
      cli-reference) and /var/log/insightiq/ (known-issues.md:39,
      troubleshooting:22, vendor-support:21,28) -> 6.x is Docker containers
      (iiq-datacollection, iiq-postgres, iiq-cassandra, iiq-gateway... on
      iiq_network); logs in /usr/share/storagemonitoring/logs.
    - pg_dump backups (operations/faq.md:36, security/index.md:63,
      how-it-works.md:127) -> Dell method is datastore export/import (Admin
      Guide "Manage the datastore"); host pg_dump not documented.
    - REST paths `/api/json/v2/...` (cli-reference/index.md:59,62,99,102,105) and
      `/api/v2` (scripts/index.md:15) -> not in Dell API chapter (components:
      security-iam auth/login|logout|session, alerts, reporting, fsa, timeseries,
      filters); treat as invented.
    - integration/index.md:57,87 and security/index.md:101 rsyslog/apt-get on the
      appliance: not documented; Simple limits sudo to `insightiq-sys-cmds` list.
  - Cert research (2026-11-25): No Dell exam is InsightIQ-specific. D-PSC-DY-01
    PowerScale Deploy (listed under Available Exams; active status not stated)
    domain "Monitor and Troubleshoot Cluster Environment" 12%: monitor/optimize
    performance; "install InsightIQ to discover and monitor the cluster"; cluster
    health checks and event/alert notifications; basic troubleshooting; Job
    Engine best practices. D-PSC-DS-01 PowerScale Design "Monitor and Workflow
    Analysis Tools" 8%: choose tools to evaluate/monitor a PowerScale solution
    (InsightIQ not named). Exam slice is thin, so the expert bar is Dell's InsightIQ
    6.4.0 Installation + Administration Guides. IG: deployment options
    (Simple = OVA, 1 VM, <=10 clusters/252 nodes; Scale = RHEL/SLES/Ubuntu script,
    <=20 clusters/504 nodes), ports, datastore sizing incl. NFS datastore,
    monitored-cluster reqs (OneFS 9.5.x and 9.7.x-9.15.x supported with
    limitations, 9.6.x unsupported, FIPS/STIG-hardened clusters unsupported; FSA
    needs NFS ports 111/300/302/304/2049), upgrade paths (6.2/6.3 -> 6.4 direct;
    6.0.x -> 6.1 -> 6.2/6.3 -> 6.4), online Simple->Scale migration, datastore
    migration, DR-failover behaviour. AG: dashboard/AI Assistant, cluster mgmt,
    FSA, email, datastore export/import, local/LDAP/AD/SSO access control, anomaly
    detection, Connectivity Services, flexible alerting (policies/rules/
    notification rules), reports (Top Talkers, Performance, Partitioned
    Performance, File System, Capacity, FSA, Dedupe, Quota, Data Reduction),
    export/permalinks, maintenance (Docker architecture, sys commands, logs, log
    collection script), REST API, troubleshooting. Info Hub lists docs for
    4.2.0..6.4.0 (12 releases).
    Sources (primary, vendor):
    https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams.html?exam=D-PSC-DY-01
    https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams.html?exam=D-PSC-DS-01
    https://www.dell.com/support/kbdoc/en-us/000220129/powerscale-insightiq-info-hub
    https://www.dell.com/support/product-details/en-us/product/powerscale-insight-iq/resources/manuals
    https://www.dell.com/support/manuals/en-us/powerscale-insight-iq/iiq_pub_install_guide_640/ (TOC +
      insightiq-deployment-options, insightiq-simple-requirements, insightiq-ports,
      monitored-powerscale-cluster-requirements, upgrade-paths)
    https://www.dell.com/support/manuals/en-us/powerscale-insight-iq/iiq_pub_admin_guide_640/ (TOC +
      system-architecture, obtain-the-insightiq-account-credentials,
      insightiq-rest-api-components, log-file-location,
      list-insightiq-simple-system-commands,
      downsampling-sample-lengths-and-data-retention)
    https://www.dell.com/support/manuals/en-us/powerscale-insight-iq/iiq_pub_install_guide-50 (5.0.0 TOC)
    Target bar: pass the D-PSC-DY-01 monitor slice and operate InsightIQ 6.4 at
    Dell IG/AG level (deploy Simple/Scale, add clusters, alerts, reports, FSA, upgrade).
  - Gap vs blueprint (pages mentioning each term, out of 24): Zero coverage:
    InsightIQ 6.x, InsightIQ Simple, InsightIQ Scale, ESXi, port 8000, `insightiq`
    OneFS account/isi auth users, ISI_PRIV_PERFORMANCE/StatisticsAdmin, File
    System Analytics/FSA, Partitioned Performance, anomaly detection,
    notification rules, Connectivity Services, datastore export/import, Top
    Talkers, Data Reduction/dedupe reports, permalinks, Docker/containers,
    /usr/share/storagemonitoring, Simple->Scale migration, Job Engine, AI
    Assistant. Thin: InsightIQ 5.x 1, alert policy/rule 1, SSO 1, NFS datastore 1,
    quota report 1, upgrade path 2, LDAP 3, AD 3, HealthCheck 3, FIPS/STIG 3,
    OneFS 9.5+ 3, RHEL/SLES/Ubuntu 3 (as "RHEL/CentOS"), OVA 5. Wrong-not-thin:
    port 8080 8 (correct for OneFS collection, wrong where used as UI port),
    REST API 7 (invented paths), retention 7 (invented values), InsightIQ 4.x/3.x
    6 (stale). Phase B should: (1) move section to storage/products/dell/insightiq/,
    retag, strip all NetApp/ONTAP/IMT references, point support to Dell; (2)
    rebase on InsightIQ 6.4.0: rewrite deploy/ as Simple (OVA) vs Scale (script)
    from IG, ports from IG table, OneFS support matrix from IG/Supportability
    Guide, upgrade/migration paths; (3) delete invented licence/iq_*/systemctl/
    /var/log/pg_dump/`/api/json/v2` content, replace with Docker architecture,
    insightiq-sys-cmds, log path + log collection script, datastore export/import,
    documented REST API components; (4) add pages for FSA, flexible alerting,
    anomaly detection, access control (local/LDAP/AD/SSO), Connectivity Services,
    report catalogue incl. Partitioned Performance/Top Talkers; (5) add an exam
    tie-in page for D-PSC-DY-01 monitor domain (InsightIQ + OneFS HealthCheck,
    events/alerts, Job Engine) linking to dell/powerscale; (6) regenerate
    release-notes.md from Dell RN titles only (4.2.0..6.4.0), no invented blurbs.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.
- [x] storage/products/netapp/keystone
  - Audit (2026-11-25): 28 pages, 4,412 lines, 12 subdirs (architecture, cli-reference,
    design-standards, integration, learning-path, lifecycle, operations, scripts,
    security, service-levels, troubleshooting, usage-reporting, vendor-support).
    "Applies to:" 20x "Keystone STaaS", 2x "NetApp Keystone STaaS", 4x "NetApp ONTAP
    9.x". Names stale: "BlueXP" on 17/28 pages, "NetApp Console" on 0 (BlueXP was renamed
    NetApp Console 06 Oct 2025 per Keystone release notes); "Digital Wallet" on 9 pages,
    but the Keystone docs place the dashboard at Console Storage > Keystone and Digital
    Advisor General > Keystone Subscriptions, and do not mention Digital Wallet anywhere.
    Contradicts NetApp docs:
    service-levels/index.md:35-38 (Extreme 12,000 IOPS/TB, Premium/Performance <1/<2 ms,
    Value 64 / <17 ms) is a garbled mix of legacy v2 per-TiB numbers. v2 had
    Extreme/Premium/Performance/Standard/Value at 12,288/4,096/2,048/512/128 IOPS per TiB
    stored, <1/<2/<4/<4/<17 ms. Current docs list Extreme/Premium/Standard/Value per PSLI
    (HA pair) with absolute targets, e.g. unified 1M/550K/250K/NA IOPS and <=1/<=1/<=4/>4 ms.
    architecture/how-it-works.md:68-75 has the 4-tier table, "selected per volume", and
    "Burst Up to 2x committed". The docs give a 20% default burst, with 40%/60% as an
    add-on for unified and block-optimized storage only. how-it-works.md:84 says burst is
    billed on the monthly "high-water mark", but the docs say a consumption record is made
    at least every 5 minutes and burst reflects both amount and duration.
    lifecycle/index.md:40 says committed capacity "cannot be decreased until the next
    renewal". The docs allow on-prem reductions on Annual-in-Advance terms of 24+ months:
    1 reduction on 2-3 yr terms, 2 on 4-5 yr terms, max 25% each, written 60 days ahead,
    with a USD 200K/yr floor.
    lifecycle/index.md:31 says terms are "1, 2, or 3 years"; the docs mention 2-5 yr terms
    (not verified that 1 yr is offered).
    Invented CLI/API: no `keystone-collector` systemd unit or CLI is documented. The real
    tools are `keystone-collector-tui`, journald services ks-collector, ks-health and
    ks-autoupdate, the health endpoint http://127.0.0.1:7777/uber/health, and upgrades
    via yum/apt `keystone-collector` packages.
    Invented `keystone-collector status|show-last-collection|collect --force|upgrade
    --apply`: operations/install-upgrade.md:112-253, common-issues.md:33-78,
    scripts.md:137. Invented `keystone-config export`: backup-restore.md:16,29.
    `systemctl/journalctl -u keystone-collector` with /opt/keystone or /etc/keystone
    paths appears in usage-reporting/index.md:52-77, troubleshooting/index.md:66-145 and
    lifecycle/index.md:63-205.
    cli-reference/index.md:9 uses an auth0 client_credentials token, but the docs use a
    Digital Advisor refresh token -> POST api.activeiq.netapp.com/v1/tokens/accessToken.
    cli-reference/index.md:35 and operations/health-checks.md:248 call
    /v1/keystone/subscriptions/{id}/service-levels|usage, which does not exist. The real
    endpoints are /v1/keystone/customers and /customer/subscriptions-info,
    consumption-details and historical-consumption-details.
    cli-reference/index.md:214-220 calls api.bluexp.netapp.com/marketplace/... (unverified,
    likely invented).
    AQoS policy-group checks (service-levels:64-67, procedures.md:34-146,
    troubleshooting:60-74) apply only to v2; the docs say QoS policies are not applicable
    to Keystone v3, and v3 appears on 0 pages. release-notes.md is template-generated
    ("Unverified version history").
  - Cert research (2026-11-25): No current NetApp exam covers Keystone was found.
    netapp.com certification pages return HTTP 403 to curl and WebFetch (Akamai), so the
    exam list was not fetched first-hand. Searches (netapp.com results only) surfaced
    NCDA, NCIE tracks, NCSE, NCTSP, Hybrid Cloud, Cyber Resiliency and AI Expert, with no
    Keystone exam, course or accreditation. A third-party claim that NCTSP covers
    "consumption models" is not verified. Keystone is a commercial STaaS subscription
    program, so the fallback bar is the official Keystone STaaS doc set
    (docs.netapp.com/us-en/keystone-staas, full-site PDF generated 27 Oct 2026, 171 pp).
    Its TOC covers: release notes and known Collector limits; offering, infrastructure
    and data flow; operational models (customer-operated, partner-operated as service
    provider (multi-tenant) or reseller); Collector requirements (vSphere 8+ OVA or Linux
    Debian 12/RHEL 8.6+/9 with podman), install, configure (TUI, proxy, private-data
    limits, custom CA, creating PSLs); ITOM Collector; AutoSupport alternative
    (`autosupport trigger modify` subsystems); health monitoring and upgrade; Collector
    security and data collected (ONTAP, StorageGRID, telemetry); private mode (dark
    site); the dashboard in NetApp Console and Digital Advisor (subscriptions,
    consumption, trends, timeline, MetroCluster, assets, alerts and monitors, health
    reports, service requests, volumes/objects, performance metrics); concepts (metrics,
    capacity types logical/physical/committed/consumed/burst, PSLs per storage type:
    unified, block-optimized ASA, AFX, object, CVO; capacity minimums, increments,
    increase/reduction rules, quarterly spend reallocation); add-ons (ADP/MetroCluster,
    burst 40/60%, DII, data tiering, NRNVC+SnapLock, U.S. Protected Support); SLOs
    (availability 99.999% with 5/10/25/50% credits, performance, sustainability,
    Ransomware Recovery Guarantee); billing (schedules, volume-type rules); Digital
    Advisor REST API; support.
    Sources (primary, vendor): https://docs.netapp.com/us-en/keystone-staas/index.html ;
    https://docs.netapp.com/us-en/keystone-staas/pdfs/fullsite-sidebar/Keystone_documentation.pdf ;
    https://docs.netapp.com/us-en/keystone-staas/concepts/service-levels.html ;
    https://docs.netapp.com/us-en/keystone-staas/concepts/burst-capacity.html ;
    https://docs.netapp.com/us-en/keystone-staas/concepts/pricing.html ;
    https://docs.netapp.com/us-en/keystone-staas/installation/vapp-installation.html ;
    https://docs.netapp.com/us-en/keystone-staas/integrations/dashboard-access.html ;
    https://docs.netapp.com/us-en/keystone-staas-2/concepts/service-levels.html (v2,
    legacy). Attempted but blocked (403): netapp.com/support-and-training/certification/,
    .../netapp-learning-services/certifications/ (+certified-technology-solutions/),
    netapp.com/en/insight/certification/, .../certification-program-policies/.
    Target bar: No Keystone exam exists, so the bar is expert command of the Keystone
    STaaS doc set: PSL/PSLI sizing per storage type, capacity types, burst and billing
    math, capacity change rules, Collector ops (standard/private/ASUP), Console dashboard,
    SLO credits, add-ons, Digital Advisor API, and v2 vs v3 differences.
  - Gap vs blueprint (pages mentioning each term, out of 28): Zero coverage: NetApp
    Console, PSLI, AFX, ADP/MetroCluster, DII/Cloud Insights, NRNVC/SnapLock, U.S.
    Protected Support, Ransomware Recovery Guarantee, sustainability SLO, private
    mode/dark site, ITOM Collector, operational models (partner/customer-operated,
    service provider/reseller), Keystone v3, health reports/alert monitors, the
    7777 /uber/health endpoint. Thin: PSL as a term 2, block-optimized/ASA 1, logical vs
    physical capacity 1, data tiering/FabricPool 1, AutoSupport 1, AIQUM 2, `keystone-
    collector-tui` ~1, 99.999%/service credit 2, refresh-token API 1, 20% burst 1
    (operations/faq.md:28 is correct), capacity reduction 4 (all wrong or vague).
    Present but wrong: Digital Wallet 9, BlueXP 17, service-level tables 2, burst 17
    (2x and high-water mark claims).
    Phase B should: (1) rebuild service-levels and how-it-works from the current PSL
    tables per storage type, with a clearly labelled v2 legacy table; (2) replace every
    `keystone-collector` systemctl/CLI/`keystone-config` example with documented
    TUI/journalctl ks-*/7777 health/yum-apt upgrade steps; (3) rewrite the API pages to
    the real Digital Advisor endpoints and refresh-token flow, and delete the auth0 and
    api.bluexp calls; (4) rename BlueXP to NetApp Console and Digital Wallet to Storage >
    Keystone across 18 pages; (5) add pages for billing (5-min records, schedules,
    volume-type rules), capacity change and reduction rules, add-ons, SLOs/credits,
    private mode, AutoSupport alternative, operational models, and v3 vs v2 (AQoS);
    (6) flag commercial numbers (USD 200K floor, credits) as contract-dependent.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.
- [x] storage/products/netapp/ontap
  - Audit (2026-11-25): 28 pages / 13,467 lines in docs/storage/products/netapp/ontap/
    (architecture 5, deploy 1, learning-path 1, operations 9 incl. morning-health-check,
    security 5, troubleshooting 5, plus index.md + release-notes.md). Biggest: scripts.md
    1,935, diagnostics.md 1,380, cli-reference.md 1,224, common-issues.md 1,138.
    snapmirror/ (28p) and snapcenter/ (28p) are siblings under netapp/, separate queue
    items; overlap only (SnapMirror named on 22/28 ONTAP pages). "Applies to:" on 27/28:
    "ONTAP 9.x" x22, "NetApp ONTAP 9.x" x2, "9.12-9.15" x1, "9.12+" x1, "9.10+" x1.
    Newest version cited anywhere: 9.15.1 (once); most cited 9.12 / 9.10 (5 each).
    release-notes.md table stops at 9.15.1, every row "Not yet verified" (template).
    Current ONTAP is 9.20.1 (docs.netapp.com release notes, PDF built 2026-11-24;
    9.16.1-9.20.1 all published) -> KB is 5 releases behind; ONTAP CLI ref is at 9.19.1.
    CLI disproven vs docs.netapp.com/us-en/ontap-cli (page 404 = not a current command):
    operations/procedures.md:698 `vserver nfs export-policy rule show` (real: vserver
    export-policy rule show); procedures.md:920,931 `cifs setup` (7-Mode; real: vserver
    cifs create); nfs connected-client show at procedures.md:701, cli-reference.md:622,
    common-issues.md:548,573, diagnostics.md:29,657, common-issues.md:115 (real: vserver
    nfs connected-clients show); `snapmirror lag show` cli-reference.md:864,
    diagnostics.md:33,941 (lag is a snapmirror show field); `vserver nfs check-client`
    cli-reference.md:619; `volume clone split status` cli-reference.md:308 (real: volume
    clone split show); `storage aggregate show-raidtree` cli-reference.md:233,
    diagnostics.md:319; `system health node-connectivity show` cli-reference.md:116;
    `storage failover interconnect show` diagnostics.md:24,261,296 (real: system ha
    interconnect status show); `vserver cifs password` common-issues.md:969 (real: vserver
    cifs domain password change/reset); `volume encryption show-key-id`
    security/encryption.md:128; `storage aggregate encryption rekey start/show/abort`
    encryption.md:202,205,220. Core stems checked OK (volume create, storage aggregate
    show-status, volume quota resize, event filter rule add, cluster ring show, etc.).
  - Cert research (2026-11-25): Target = NetApp Certified Data Administrator, ONTAP
    (NCDA). CURRENT exam is NS0-165, based on ONTAP 9.18.1; it replaced NS0-164 (which
    replaced NS0-163); NS0-164 only for candidates already scheduled (NetApp Learning
    Services staff answer, NetApp Community, ~Mar 2026). NetApp hosts an "NS0-165"
    practice test. 165 adds 9.18.1 topics: ANF/FSxN/GCNV, IPsec offload, S3 backup
    concepts (snapshots/restores), HA/interconnect encryption, ONTAP personalities
    (AFF vs ASA r2 vs AFX). Domains (staff-posted for NS0-163, 2023; "categories haven't
    changed in a few years" per 2025 staff reply): Storage Platforms; Core ONTAP (system
    mgmt, HA, SVM mgmt); ONTAP Storage (logical storage, efficiency); Networking;
    Storage Protocols & Connectivity (SAN, NAS, ONTAP S3 + troubleshooting); Data
    Protection (DP, business continuity, troubleshooting); Security (protocol security,
    hardening, in-flight/at-rest encryption, anti-ransomware); Performance (monitoring,
    troubleshooting). Delivery: Pearson VUE incl. OnVUE online. Cert valid 27 months
    (2023 staff post). NOT VERIFIED: domain weights, question count, minutes, pass score,
    price (www.netapp.com returns 403 to curl and WebFetch). Next tier: NCIE (Data
    Protection, SAN ONTAP, MetroCluster specialists; NCDA prerequisite) and Hybrid Cloud
    (NCHC) - current codes not verified (search snippets conflict: NS0-528/529,
    NS0-521/522).
    Sources (primary, vendor): https://community.netapp.com/community/discussion/464332/
    ncda-ns0-163-has-it-been-retired-and-replaced-by-ns0-164 ;
    https://community.netapp.com/community/discussion/445369/revamped-netapp-certified-
    data-administrator-ontap-professional-ncda23/p1 ;
    https://community.netapp.com/community/discussion/462449/ (NS0-163->164 thread) ;
    https://learningcenter.netapp.com/content/public/production/extra/certification/
    NS0-165-PRACTICE/story.html ; https://docs.netapp.com/us-en/ontap/release-notes/
    index.html ; https://docs.netapp.com/us-en/ontap/pdfs/sidebar/Release_notes.pdf ;
    https://docs.netapp.com/us-en/ontap/release-notes/whats-new-9181.html ;
    https://docs.netapp.com/us-en/ontap-cli/<command>.html (~45 pages probed) ;
    https://www.pearsonvue.com/us/en/netapp.html
    Target bar: pass NCDA NS0-165 (ONTAP 9.18.1) across all 8 domains, with every CLI
    example valid against the current ONTAP CLI reference.
  - Gap vs blueprint (pages mentioning each term, out of 28): Zero coverage: multi-admin
    verify, Active IQ Unified Manager, FlexCache, ASA r2 / AFX personalities,
    tamperproof snapshots, SnapMirror Cloud / S3 snapshot backup, ADP/root-data
    partitioning. Thin: FlexVol 1, SnapLock 1, FabricPool 1, ARP/anti-ransomware 1,
    IPsec 1, consistency groups 1, FlexGroup 2, broadcast domain/IPspace 2, SM active
    sync 2, FPolicy 2, ANF/FSxN/CVO/GCNV 2, qtree 3, quota 3, MetroCluster 3, NVE/NAE/NSE
    3, ONTAP S3 4, FlexClone 4, SVM-DR 5, efficiency 7, QoS 7, NVMe 8, System Manager 9.
    OK: SVM 22, SnapMirror 22, LIF 20, NFS 20, aggregate 19, SMB 18, AutoSupport 17,
    snapshot 17, upgrade 16, iSCSI 15, EMS 15, HA/takeover 11, RBAC 10, FC 10.
    Phase B should: fix the 12 disproven CLI stems above; retarget "Applies to" and
    release-notes.md to 9.18.1 (exam) / 9.20.1 (current) from docs.netapp.com; add pages
    for ONTAP personalities (AFF/ASA r2/AFX) + HA/interconnect & IPsec encryption,
    ARP + MAV + tamperproof snapshots, ONTAP S3 + S3 snapshot backup, FlexGroup/FlexCache/
    qtrees/quotas, networking (IPspaces, broadcast domains, failover groups),
    MetroCluster/SVM-DR/SM active sync concepts (link snapmirror/ rather than duplicate),
    FabricPool, AIQUM/Digital Advisor monitoring, cloud ONTAP (ANF/FSxN/GCNV);
    build an 8-domain NCDA study map in learning-path/.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.
- [x] storage/products/netapp/snapcenter
  - Audit (2026-11-25): 28 pages / 4,062 lines; subdirs architecture, deploy,
    learning-path, operations, security, troubleshooting (+ index, release-notes).
    "Applies to:" = SnapCenter 5.x (25), ONTAP 9.x (2). Version mentions top out at
    6.0 (6x) / 6.1 (3x); zero mentions of 6.2, the current release (docs index =
    6.2; release notes dated 10/28/2026 cover 6.2, 6.2.1, 6.2.2, 6.2.3). No cert
    (NCDA/NCIE/NS0-) mentions. release-notes.md is template "Unverified version
    history" (not evidence). STALE / CONTRADICTS NETAPP DOCS:
    - Invented cmdlets: 16 of 40 distinct Sm cmdlets the KB uses are absent from
      the SnapCenter 6.2 cmdlet reference (13 pages affected): Get-SmJob (20 uses;
      first learning-path/index.md:62, also troubleshooting/escalation.md:105),
      Get-SmJobDetails (escalation.md:108), Get-SmAuditLog (security/
      hardening.md:280-308; real: Get-/Set-SmAuditSettings,
      Start-SmAuditIntegrityCheck), Start-SmBackup (operations/
      cli-reference.md:36), Invoke-SmBackup + Add-SmBackup (learning-path/
      index.md:62; real: New-SmBackup), Get-SmSupportBundle (escalation.md:127;
      real: Get-SmLogs), Invoke-SmDiagnostics (troubleshooting/
      common-issues.md:7), Get-SmUser (security/authentication.md:58; real:
      Get-SmUsersAndGroups), Get-SmResource (operations/scripts.md:79; real:
      Get-SmResources), Add-SmResources (cli-reference.md:5; real:
      Add-SmResource), Add-SmRole (security/access-control.md:46; real:
      New-SmRole), Close-SmConnection (hardening.md:310), Set-SmEmailNotification
      (architecture/integrations.md:68; real: Get-SmSMTPServer family),
      Invoke-SmHostRefresh (security/encryption.md:231), Get-SmStorageResources.
    - Ports: deploy/index.md:65 "TCP 9090: SnapCenter SMCore service" is wrong
      (docs: 9090 = internal plug-in-host port, no firewall rule; SMCore =
      8145). architecture/ports.md:36,58 WinRM 5985/5986 not in NetApp table
      (docs: Windows plug-in install uses 135, 445 + MS dynamic RPC range).
      ports.md omits 8154 (Scheduler), 5672 (RabbitMQ), 3306 (MySQL repo),
      8147 (web app internal), 27216 (Oracle JDBC), 909 (Exchange NET.TCP).
    - Platform: security/encryption.md:29 says the web tier is "IIS on Windows
      Server" -- docs 6.2 also support SnapCenter Server on a Linux host
      (services snapmanagerweb / smcore / scheduler); ports.md:94 `systemctl
      status snapcenter` matches no documented service name.
    - ONTAP protocol: encryption.md:169 says SnapCenter 6.x uses ONTAP REST API
      -- docs 6.2: AFF/FAS/ASA connections use ZAPI by default, REST optional
      per ONTAP version; REST mandatory only for ASA r2 (no ZAPI).
    - diagnostics.md:188 `/api/3.0/version` -- docs' REST examples use
      /api/4.9/... paths; 3.0 path not verified.
  - Cert research (2026-11-25): No NetApp exam centres on SnapCenter. Closest is
    NetApp Certified Implementation Engineer - Data Protection Specialist
    (NCIE-DP): NetApp-issued Credly badge lists "SnapCenter", "Create backup
    schedules and policies", "Implement interdependencies", "Translate business
    requirements into policies", Data Replication, Disaster Recovery, System
    Manager, BlueXP; requires NCDA first; >=12 months ONTAP DP experience.
    Current NCIE-DP exam code NOT verified (netapp.com cert pages return 403 to
    curl and WebFetch; third-party sources disagree NS0-528 vs NS0-529, and a
    search snippet attributes NS0-529 to Hybrid Cloud Architect). NCDA is now
    NS0-165 (ONTAP 9.18.1; replaced NS0-164) per NetApp staff, confirmed under the
    sibling ontap item (coordinator-corrected; this agent found an older thread
    citing NS0-164); NCDA domains/
    weights not fetched (403). Overlap: sibling storage/products/netapp/ontap
    targets NCDA (Snapshot/SnapMirror/SnapVault basics) -- keep ONTAP-side DP
    there; this section owns app-consistent backup/restore/clone via SnapCenter.
    Lifecycle: SnapCenter 6.2.x current and actively released (6.2.3, Oct 2026);
    EOA/EOS dates not verified (support-site lifecycle needs login). NetApp
    steers VMware users to NetApp Backup and Recovery: SCV 6.2 adds "one click,
    non-disruptive migration from SnapCenter Plug-in for VMware to NetApp Backup
    and Recovery"; B&R docs offer "Discover Microsoft SQL Server workloads &
    optionally import SnapCenter resources". No SnapCenter Server EOA notice
    found.
    Sources (primary, vendor): docs.netapp.com/us-en/snapcenter/index.html;
    .../snapcenter/release-notes/release-notes.html; .../snapcenter/get-started/
    concept_snapcenter_overview.html; .../snapcenter/pdfs/fullsite-sidebar/
    SnapCenter_software_documentation.pdf (port table, ZAPI/REST, Linux
    services, TOC); docs.netapp.com/us-en/snapcenter-cmdlets/index.html +
    .../pdfs/fullsite-sidebar/SnapCenter_6_2_cmdlets.pdf (Nov 4 2025);
    docs.netapp.com/us-en/sc-plugin-vmware-vsphere/index.html +
    scv_releasenotes_whats_new.html; docs.netapp.com/us-en/
    data-services-backup-recovery/index.html; credly.com/org/netapp/badge/
    netapp-certified-implementation-engineer-data-protection-specialist
    (NetApp-issued); community.netapp.com ...m-p/462449 (older NS0-164 thread, NetApp
    community); pearsonvue.com/us/en/netapp.html (no DP code listed).
    Blocked (403): netapp.com/.../certifications/data-protection-specialist/,
    .../data-administrator/, .../ontap-data-administration/,
    netapp.com/insight/certification/.
    Target bar: NCIE-DP SnapCenter slice (policies/schedules, SnapMirror/
    SnapVault integration, restore/clone, DR) + SnapCenter 6.2 docs TOC as the
    expert bar: Server install (Windows+Linux), F5 HA, Server DR, repository,
    RBAC/certs/MFA, every plug-in (SQL, Oracle, HANA, Exchange, Windows/Unix FS,
    Db2, PostgreSQL, MySQL, SCV), ASA r2, ANF, upgrade, tech refresh, REST API.
  - Gap vs blueprint (pages mentioning each term, out of 28): Zero coverage: IBM
    Db2, MySQL plug-in, ASA r2, consistency groups, F5 HA / load balancing,
    SnapCenter Server DR, tech refresh, gMSA, Scheduler 8154 / RabbitMQ, Azure
    NetApp Files, FSx for ONTAP, 6.2 features. Thin: PostgreSQL 1, Unix FS 1,
    SnapMirror active sync 1, repository backup 2, backup verification 2,
    SnapLock 3, StorageGRID/object 3, NetApp Backup and Recovery/BlueXP 3, MFA
    3, Linux SnapCenter Server 4, CA certificate 4, log backup/PITR 5, SCV 7,
    HANA 7, Exchange 7. Adequate: resource group 19, policy 18, SnapMirror 17,
    Oracle 16, clone 13, SnapVault 13, REST 12, SQL 11, MySQL repo 11, RBAC 10.
    Phase B should: (1) bump Applies-to to SnapCenter 6.2.x and add 6.2 what's
    new; (2) rewrite cli-reference/scripts/escalation/hardening against the 6.2
    cmdlet PDF, deleting the 16 non-existent cmdlets; (3) replace ports.md with
    NetApp's table (fix 9090, add 8154/5672/3306/8147/27216/909/135/445/22);
    (4) add Linux SnapCenter Server install/services, F5 HA, Server DR +
    repository protection, tech refresh, upgrade paths; (5) add per-plug-in
    pages for Db2, PostgreSQL, MySQL, Unix FS, ASA r2/consistency groups, ANF;
    (6) fix ZAPI-vs-REST statement; (7) add a "SnapCenter vs NetApp Backup and
    Recovery" page covering the SCV one-click migration; (8) map content to
    NCIE-DP skills once the current exam code/objectives are verified (needs
    browser access to netapp.com).
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.
- [x] storage/products/netapp/snapmirror
  - Audit (2026-11-25): 28 pages, 6,253 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). "Applies to:" on 27/28,
    all generic ("SnapMirror" x21, "ONTAP 9.x" variants x6); none pins a release.
    Version mentions: 9.12 x5, 9.10 x4, 9.6 x3, 9.13.1 x3, 9.8 x2, 9.14 x2; zero
    mentions of 9.15.1+, 9.18.1 (NS0-165 basis) or 9.20.1 (current). Uses the old
    name SM-BC/SMBC; "active sync" on only 2/28 pages.
    CLI stems checked against docs.netapp.com/us-en/ontap-cli (200 = real).
    The 404s (command doesn't exist):
    `snapmirror history show` deploy/index.md:520, operations/health-checks.md:76,
    operations/procedures.md:61 (the real command is `snapmirror show-history`);
    `snapmirror status` operations/cli-reference.md:34;
    `snapmirror schedule show` operations/cli-reference.md:314;
    `snapmirror reverse-resync` learning-path/index.md:64;
    `snapmirror show summary` troubleshooting/diagnostics.md:384,403;
    `snapmirror cloud target modify` troubleshooting/known-issues.md:66;
    `security token create|show|delete` security/authentication.md:282,289,292;
    `security key-manager setup` security/encryption.md:183 (the real command is
    `security key-manager onboard enable`);
    `volume encryption show` security/encryption.md:225,243.
    Parameters that don't exist on real commands:
    `snapmirror create|modify -encryption-algorithm aes-256` and "SnapMirror TDE"
    security/encryption.md:10,41,50,78,279,312 (neither command page has an
    encryption parameter; in-flight encryption is set on the cluster peer:
    `cluster peer modify -encryption-protocol-proposed tls-psk`);
    `-max-transfer-rate` operations/faq.md:31, operations/cli-reference.md:121
    (the real parameter is `-throttle`, in KB/s);
    `snapmirror modify -compression true` operations/faq.md:47 (compression is
    set on the policy: `snapmirror policy ... -is-network-compression-enabled`);
    `security config modify -min-protocol-version` security/encryption.md:315
    (the real parameter is `-supported-protocols`).
    Wrong facts:
    the SM-S and SMBC "<5ms RTT" limit at architecture/how-it-works.md:57,93,94
    is wrong (docs say SM-S works where latency doesn't exceed 10 ms; active
    sync needs RTT under 10 ms);
    "-type StrictSync/Sync" at architecture/design-standards.md:44 is wrong (sync
    relationships are type XDP; Sync and StrictSync are policy names, of type
    sync-mirror and strict-sync-mirror);
    "ONTAP 9.12+ defaults to XDP" at deploy/index.md:255 is wrong (XDP is already
    the CLI default, and 9.12.1+ doesn't support DP-type relationships at all, so
    they must be converted before upgrading);
    "snapmirror create auto-creates the destination" at deploy/index.md:91 is
    wrong (you create the destination yourself; `snapmirror protect` is the
    command that creates destinations);
    "MirrorLatest gives a tighter RPO" at deploy/index.md:308 is wrong (the
    policy picks which snapshots are sent; the schedule sets RPO);
    port 11104 "between cluster management IPs" at deploy/index.md:248 is wrong
    (11104 and 11105 are TCP between intercluster LIFs);
    "UDP 11104-11105" at troubleshooting/diagnostics.md:253 is wrong (TCP);
    "Encryption not supported with MirrorAllSnapshots" at
    security/encryption.md:108 is invented;
    "destination must be equal or newer ONTAP" at operations/install-upgrade.md:29
    is wrong (the XDP interop matrix is bidirectional);
    "remove -schedule when creating XDP" at operations/cli-reference.md:153 is
    wrong (`-schedule` is a valid `snapmirror create` parameter);
    SnapMirror Cloud "ONTAP 9.12+" via the "cluster management LIF" at
    troubleshooting/known-issues.md:65 and architecture/ports.md:43 is wrong
    (the feature arrived in ONTAP 9.8; NetApp search snippets say it uses
    intercluster LIFs, but I did not fetch that page).
    The lag EMS event has three different names: snapmirror.lag.warn
    (design-standards.md:46), .warning (troubleshooting/escalation.md:236) and
    .threshold (escalation.md:425). None is verified.
    release-notes.md is template-generated and is not evidence.
  - Cert research (2026-11-25): Uses the NCDA facts the coordinator verified:
    the exam is NS0-165 on ONTAP 9.18.1, and the Data Protection domain covers
    DP, business continuity and troubleshooting. The next tier is NCIE Data
    Protection Specialist (replication and DR skills). Topics confirmed from the
    ONTAP data-protection docs:
    - Policy types (`snapmirror policy create -type`): async-mirror, vault,
      mirror-vault, sync-mirror, strict-sync-mirror, automated-failover,
      automated-failover-duplex and continuous. DP relationships support only
      async-mirror.
    - The default policy for XDP FlexVol relationships is MirrorAndVault
      (MirrorAllSnapshots when DP is specified). MirrorAndVault has rules
      sm_created 1, daily 7 and weekly 52; Unified7year adds monthly 84.
      XDPDefault is a vault policy (daily and weekly). The doc lists 19 default
      policies (Asynchronous, AutomatedFailOver[Duplex], CloudBackupDefault,
      Continuous, DailyBackup, DPDefault, MirrorAllSnapshots[DiscardNetwork],
      MirrorAndVault[DiscardNetwork], MirrorLatest, SnapCenterSync, StrictSync,
      Sync, Unified7year, XDPDefault).
    - Tries defaults to 8 and network compression defaults to false.
    - One SnapMirror license covers mirror and vault (9.3+). SM-S needs its own
      license on both clusters (ONTAP One). SnapMirror Cloud needs a Cloud
      license plus the async license.
    - SM-S (9.5+): Sync mode vs StrictSync mode (StrictSync fails I/O when
      OutOfSync), InSync/OutofSync with auto-resync, 10 ms latency. Limits per HA
      pair in 9.20.1: AFF 600, ASA 400, FAS 80, Select 40 (9.11.1 to 9.19.1: AFF
      400). Not supported: consistency groups, FlexGroup, MetroCluster, SnapLock
      and others.
    - Fan-out and cascade: any mix of DR, vault and unified. Only one sync leg is
      allowed in a fan-out (9.5+). A sync cascade (9.6+) must be async after the
      first hop. Long-term retention snapshots are allowed only on the last
      cascade hop.
    - SVM DR: `-identity-preserve` and `-discard-configs network`. Fan-out goes
      to 2 destinations at most (9.4+). SVM DR isn't version-independent.
    - Active sync (SM-BC before 9.15.1): AFF, ASA and ASA r2, with SAN on CGs and
      NAS on SVMs (9.19.1). Needs ONTAP Mediator 1.2+ in a third failure domain,
      or the Cloud Mediator (9.17.1+). RTT must be under 10 ms. Ports: 3260,
      11104, 11105 and 443 between intercluster LIFs.
    - Peering encryption: TLS-PSK is on by default for new peers from 9.6.
    - SnapMirror S3 (9.10.1+). SnapMirror Cloud (9.8+).
    Sources (primary, vendor): docs.netapp.com/us-en/ontap/data-protection/
    {supported-deployment-config-concept, snapmirror-synchronous-disaster-recovery-
    basics-concept, compatible-ontap-versions-snapmirror-concept,
    snapmirror-unified-replication-concept, snapmirror-svm-replication-concept,
    snapmirror-licensing-concept, convert-snapmirror-version-flexible-task,
    default-protection-policies-concept}.html; .../ontap/snapmirror-active-sync/
    {index, prerequisites-reference, network-port-requirements}.html;
    .../ontap/networking/ontap_port_usage_on_a_storage_system_overview.html;
    .../ontap/peering/{index, enable-cluster-peering-encryption-existing-task}.html;
    .../ontap/concepts/snapmirror-cloud-backups-object-store-concept.html;
    .../ontap/s3-snapmirror/index.html; docs.netapp.com/us-en/ontap-cli/
    {snapmirror-create, snapmirror-modify, snapmirror-show, snapmirror-policy-
    create, snapmirror-protect, cluster-peer-create, security-config-modify}.html
    plus 70 stem URL checks (200/404)
    Target bar: NS0-165 Data Protection domain plus NCIE-DP replication and DR,
    at the depth of the ONTAP 9.18.1/9.20.1 data-protection docs.
  - Gap vs blueprint (pages mentioning each term, out of 28): Zero coverage:
    mirror-vault, Unified7year, unified replication, identity-preserve,
    version-flexible, DP->XDP conversion, tls-psk peer encryption,
    `snapmirror release`, SnapMirror S3, load-sharing mirrors, ARP with
    SnapMirror, SM-S per-HA-pair limits, Cloud Mediator, active sync for NAS.
    Thin: async-mirror 1, XDPDefault 1, cascade 1, fan-out 2, FlexGroup 1,
    label/retention rules 1, `snapmirror restore` 1, network compression 2,
    sync-mirror/StrictSync 2, active sync name 2, MirrorAndVault 3, throttle 4,
    SnapMirror Cloud 4. Adequate: SVM DR 11, Mediator 12, cluster peer 13,
    intercluster LIF 15, lag-time 15.
    Phase B should: (1) fix or remove the 10 nonexistent stems and the 4 invented
    parameters, and rewrite security/encryption.md around cluster-peer TLS-PSK;
    (2) fix the wrong facts listed in the audit (10 ms RTT, XDP and policy type
    model, DP unsupported in 9.12.1+, TCP 11104/11105 between intercluster LIFs,
    bidirectional version interop, Cloud 9.8 and intercluster LIF);
    (3) add a policy-type and default-policy reference page with rules and keep
    counts; add unified replication, fan-out/cascade rules, version-flexible
    replication and DP->XDP conversion, SVM DR in depth (identity-preserve,
    discard-configs, the 2-destination fan-out limit), SM-S Sync vs StrictSync
    plus limits, active sync renamed from SMBC (CG, NAS, Mediator/Cloud
    Mediator, AUFO, ports 3260 and 443), SnapMirror Cloud and S3, and
    release/protect/restore workflows; (4) set "Applies to:" to ONTAP 9.18.1 and
    9.20.1 and add an NS0-165 DP-domain exam-prep page.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.
- [x] storage/products/netapp/superna-eyeglass
  - Audit (2026-11-25): 27 pages, 4,365 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). "Applies to:" 21x
    "Superna Eyeglass", 2x "2.x / 3.x for PowerScale (OneFS)", 1x "2.x", 2x
    "NetApp ONTAP 9.x" (release-notes.md:8, operations/faq.md:10). MISFILED:
    content is PowerScale DR (SyncIQ 19 pages/222 hits, PowerScale 19p, OneFS 15p,
    Isilon 7p); NetApp hits (27p) are mostly the `netapp` tag/asset paths, ONTAP
    7p, SnapMirror 2p. Section contradicts itself: index.md:4,9 says "NetApp
    PowerScale"; learning-path/index.md:32-89 describes an ONTAP CIFS-audit
    ransomware product; diagnostics.md:132 says "Contact NetApp support";
    diagnostics.md:414-415 uses "netapp-cluster1" as SyncIQ clusters. Versions
    inconsistent: "2.5.8/2.9.x" (faq.md:20, escalation.md:317) vs invented
    "v5.8.2 / 5.2.1 / 5.4.2.1" (escalation.md:101,190,291,427; diagnostics.md:118;
    backup-restore.md:132); release-notes.md table template-generated, unverified.
    Invented CLI: ~100 `igls` lines across cli-reference.md (8), diagnostics.md (37),
    escalation.md (46), backup-restore.md (6) use `igls synciq status`, `igls dr
    readiness`, `igls config replication status`, `igls version`, `igls dfs status`,
    `igls rapa status`, `igls failback list|run|status`, `igls clusters list`,
    `igls license`, `igls backup restore`, `igls support bundle` - none exist in
    Superna's CLI reference (real: `igls admin version|health|schedules`,
    `igls adv ...`, `igls app restore`, `igls appliance report`, `igls rsw`,
    `igls airgap`, `igls csm`). Invented ports: architecture/ports.md:24,42,72,90
    put web UI on 8081 (Superna: 443, 80 redirect); ports.md:29,57 claim LDAP
    636/389 + Kerberos 88 to AD (not in Superna table; AD auth proxied via SMB 445
    to PowerScale); missing 2011-2014 websockets, 53/123/25, 9090/5514 ECA,
    phone-home 443, ICMP. ports.md 8080 to PowerScale, 22, 111/2049 are correct.
    Recommend move to storage/products/dell/superna-eyeglass/ (beside powerscale)
    and rename title to "Superna Disaster Recovery Edition (Eyeglass) for
    PowerScale"; drop ONTAP ransomware narrative (that is Data Security
    Essentials for NetApp - separate product, could be a one-page stub under
    netapp/ if wanted).
  - Cert research (2026-11-25): No Superna certification exam found. superna.io
    nav, /partners and /support pages contain no training/certification/academy
    text; web searches found no Superna Academy or Superna exam (gated partner
    portal content not verifiable). Product facts verified: current docs portal
    docs.superna.io ("Cyberstorage for Dell", current 2.15.1, 2026-10-05; versions
    2.8.0-2.15.1 listed); manuals.supernaeyeglass.com marked as moving/retiring.
    Product = "Superna Disaster Recovery Edition (built on the Eyeglass platform)"
    for Dell PowerScale OneFS + SyncIQ only (DR not supported on ECS; DR Edition
    page names only Isilon/PowerScale). Sibling editions: Data Security Edition,
    Data Orchestration Edition, Enterprise AirGap, Data Security Essentials (the
    NetApp ONTAP offering: ransomware/audit, no DR). Separate "Superna 5.x"
    next-gen platform doc set exists (no version detail). Adjacent vendor exam
    (coordinator-verified): Dell D-PSC-DY-01 PowerScale Deploy - Install/Create
    Cluster 14%, Configure Post-Install 62%, Monitor/Troubleshoot 12%, Enable Data
    Protection 12% (SyncIQ/SnapshotIQ/SmartLock/CAVA) - only the SyncIQ slice
    overlaps. Fallback bar = Superna DR for Dell 2.15.1 doc TOC: Prerequisites
    (platform support, 4 vCPU/24 GB/198 GB appliance, scalability-to-RAM table,
    SCA0094, <15 ms admin latency, ports), Design Guide (DFS / Access Zone-IP Pool
    / per-SyncIQ-policy failover, 3-site), Installation + Upgrade (OVF/VHDX on
    VMware/Hyper-V/Nutanix, add clusters, OneFS upgrade procedure), Configuration
    Guide, Failover Guide, Readiness Guide (30+ validations, LiveOps), Integration
    Guide, API Guide (autonomous failover patterns), User Help/Use Cases (rehearsal,
    failback, recovery), Reference (CLI, compliance, advisories).
    Sources (primary, vendor): https://docs.superna.io/ ;
    https://docs.superna.io/dellcyber/disasterrecovery/ (+ /configuration/,
    /prerequisites/, /reference/, /user_help/, /installation_guide/,
    /reference/cli_guide/) ; https://docs.superna.io/dellcyber/ ;
    https://docs.superna.io/superna5x ; https://docs.superna.io/whatsnew ;
    https://docs.superna.io/whatsnew/dellcyber-2151 ;
    https://manuals.supernaeyeglass.com/project-eyeglass-administration-guides/HTML/eyeglass-cli-commands.html ;
    https://manuals.supernaeyeglass.com/project-eyeglass-administration-guides/HTML/eyeglass-ports-requirements-and-scalability-limits.html ;
    https://superna.io/ ; https://superna.io/superna-disaster-recovery-edition ;
    https://superna.io/netapp ; https://superna.io/partners ;
    https://superna.io/become-a-partner ; https://superna.io/support
    Target bar: No Superna exam; expert = can design, deploy, operate and execute
    every failover type in Superna DR Edition 2.15.x docs, plus D-PSC-DY-01 SyncIQ.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage:
    Failover Wizard, SPN, dual DNS delegation, Easy Auditor, AirGap, Runbook Robot,
    LiveOps, Hot/Hot-Hot/Cold, 3-site/multi-site, CSM, SCA0094, phone home,
    Hyper-V, Nutanix, `igls admin health`, `igls app restore`, "Disaster Recovery
    Edition" name, Data Security Edition. Thin: DFS 3, Access Zone 6, failback 4,
    reverse replication/reprotect 1, ECA 1, Ransomware Defender 2, REST API 4,
    pre/post-failover scripts 2, OVF/OVA 6, rehearsal/DR test 6, SmartConnect 8.
    OK-ish: SyncIQ 19, readiness 13, config replication 11, quota 12.
    Phase B should: (1) move section to storage/products/dell/superna-eyeglass/
    with redirects, rename to DR Edition (Eyeglass), fix tags/asset names; (2)
    delete ONTAP/ransomware learning-path text and NetApp "Applies to"; (3) replace
    every invented `igls` command with real ones from the 2.15.1 CLI guide; (4)
    rewrite ports.md from Superna's port table (443 UI, 8080 REST, 22, 445,
    2011-2014, 53, 123, 25, 9090/5514, ICMP); (5) standardize version to 2.15.x
    and drop 5.x build strings; (6) add pages for the three failover types +
    Failover Wizard, SPN/dual-delegation, readiness/LiveOps, failback/reprotect,
    3-site, scalability/RAM sizing, upgrade + OneFS upgrade procedure, backup
    (`igls app restore`), DR rehearsal; (7) regenerate release-notes from
    docs.superna.io/whatsnew.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.

### Storage — Pure
- [x] storage/products/pure/evergreen
  - Audit (2026-11-25): 28 pages, 7,071 lines. Subdirs: architecture, cli-reference,
    controller-upgrades, evergreen-one (1 nested page, 74 lines, which duplicates the
    sibling section storage/products/pure/evergreen-one), integration, learning-path,
    lifecycle, operations, scripts, security, standards, troubleshooting,
    vendor-support. "Applies to:" tally: 24 "Evergreen", 2 "Pure Storage",
    1 "Evergreen//Forever, Evergreen//Flex", 1 "...subscription programs". Names: the
    vendor rebranded as Everpure in 2026 (everpuredata.com, "Everpure FlashArray"); the
    KB has 0 pages that mention Everpure. Code blocks are mostly Purity//FA CLI
    (purearray 54, purevol 18, purealert 17, purepod/purepgroup 13), which overlaps
    storage/products/pure/flasharray, plus 18 invented `purecli` lines.
    Contradictions with vendor terms:
    architecture/how-it-works.md:44 says Evergreen is a hardware subscription "rather
    than purchasing hardware outright" and is FlashArray-only. Vendor: under
    Evergreen//Forever you buy (CAPEX) a FlashArray or FlashBlade//S and subscribe to
    upgrades. Evergreen//Flex is also owned hardware.
    how-it-works.md:49 says Flex "adds non-disruptive capacity and blade swap
    flexibility for FlashBlade". Wrong: Flex is owned hardware with usage-based
    billing (reserve commit billed in advance, on-demand in arrears), site-level
    pooling by controller model, data pack mobility and a >30% minimum commit.
    lifecycle/index.md:44 and operations/install-upgrade.md:36 call Flex a
    "Subscription lease". Wrong, the customer owns the hardware.
    how-it-works.md:48 and operations/faq.md:28 give Ever Modern as "every three
    years" but leave out that it comes with each 3-year renewal, that the //E family
    is every 6 years, and that it covers blades for FlashBlade. Ever Agile is missing
    (0 pages).
    faq.md:28: "DirectFlash module refreshes" included is not verified in that form.
    Vendor terms are capacity consolidation with up to 50% credit, and "storage
    expansion as needed" is bought.
    controller-upgrades/index.md:33-35,123-125,150: `purecli array list`,
    `purecli login` and ~/.purerc are invented. In vendor docs "purecli" appears only
    as an SSH user/prompt; the commands are purearray/purehw.
    operations/common-issues.md:406 sample output "Tier: Evergreen Premium" is
    invented (Pure1 API tiers: Evergreen//Forever, Evergreen//Foundation).
    operations/scripts.md:129 `.items[].consumed_tib` and the `/api/1.x` paths are
    not in the Pure1 API spec (real version strings: 1.0-1.7, 1.latest).
    NDCR steps and "<30 ms failover" (how-it-works.md:72-80,85): not verified.
    release-notes.md is a template table, not evidence.
  - Cert research (2026-11-25): no current Everpure exam centres on Evergreen.
    PEAK IT certifications: DSA, FASP, FBSP, FAIS, FBIS, FASS, FBSS, Cloud Specialist,
    Cyber Resilience Professional, Migration Specialist, Pure1 Professional, Portworx,
    Platform Architect Expert (PAE). Global Enablement architect exams:
    FAAA_005, FAAP_004.
    I fetched every PEAK "Exam Objectives" page. Evergreen shows up only as minor
    items:
    - The Architect overview lists Evergreen among PAE's covered products. PAE 1.01
      cites the "Effective Used Capacity (EUC) Reference Guide for Evergreen//One,
      //Flex and Everpure Cloud Dedicated".
    - Cloud Specialist 1.03: "Apply Evergreen//One and subscription models".
    - FAIS 2.02: "Configure Evergreen//One (EG1) entitlement".
    - Cyber Resilience 3.04: Evergreen//One cyber recovery SLA.
    The DSA, FASP and FBSP objectives have 0 Evergreen mentions. Exams: $200
    Associate, $300 Professional/Specialist, $400 Expert; valid 3 years.
    Fallback bar: Everpure's Evergreen//Forever and //Flex program terms (product
    pages, Forever data sheet) plus the Pure1 API subscription model. Verified as
    listed below.
    Sources (primary, vendor):
    https://www.everpuredata.com/products/evergreen-staas/forever.html
    https://www.everpuredata.com/products/evergreen-staas/flex.html
    https://www.everpuredata.com/content/dam/pdf/en/datasheets/ds-evergreen-forever-subscription.pdf
    https://www.everpuredata.com/products/evergreen-staas.html
    https://static.pure1.purestorage.com/api-swagger/Pure1-1.latest.spec.yaml
    https://academy.purestorage.com/student/activity/2133577-it-certifications
    https://www.everpuredata.com/content/dam/pdf/en/course-descriptions/peak-certification-guide.pdf
    https://www.everpuredata.com/partners/certifications/flasharray-architect-associate.html
    https://www.everpuredata.com/partners/certifications/flasharray-architect-professional.html
    https://support.everpuredata.com/api/khub/maps/SzT0h9SShXLlgrV2VEVyLw/topics
      (Certifications map, including PAE/FAIS/Cloud/CRP/DSA/FASP objective topics)
    https://support.everpuredata.com/api/khub/clustered-search ("purecli")
    Target bar: explain and defend Evergreen//Forever vs //Flex vs //One terms (Ever
    Modern 3y/6y-on-renewal, Ever Agile trade-in, Flex reserve/on-demand/pooling/
    data-pack mobility, guarantees) and report them from Pure1 (subscriptions API).
  - Gap vs blueprint (pages mentioning each term, out of 27, nested E//One page
    excluded): Zero coverage: Everpure, Ever Agile, Flat & Fair, Love Your Storage,
    zero data loss guarantee, no data migration guarantee, reserve commit, in arrears,
    data pack mobility, Evergreen//Foundation, EUC. Thin: Evergreen//Flex 8 (mostly
    wrong), on-demand 1, site-level/pool 2, renewal 10, 6-year //E cycle 0 explicit,
    Ever Modern 13 (ok). Phase B should: rewrite Forever/Flex definitions from vendor
    pages (ownership, Ever Modern conditions, Ever Agile, guarantees, Flex billing and
    pooling); remove `purecli` and invented API fields/versions, using Pure1
    /api/1.latest/subscriptions, subscription-licenses, subscription-assets and
    invoices instead; delete the nested evergreen-one/ page in favour of the sibling
    section; move generic Purity//FA ops/CLI content to the flasharray section and
    link to it; adopt Everpure naming.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.
- [x] storage/products/pure/evergreen-one
  - Audit (2026-11-25): 19 pages, 4,056 lines. Subdirs: architecture, cli-reference,
    integration, learning-path, lifecycle, operations (only index and faq), scripts,
    security, standards, troubleshooting, vendor-support. "Applies to:" tally:
    15 "Evergreen//One", 2 "Pure Storage", 1 "Evergreen//One STaaS",
    1 "...STaaS for FlashArray and FlashBlade". 0 pages mention Everpure (the 2026
    rebrand). Overlap: duplicated by storage/products/pure/evergreen/evergreen-one/
    index.md, and the code blocks use Purity CLI and esxcli (purearray 14, esxcli 13),
    which overlaps the flasharray section.
    Contradictions with the Product Guide (subscriptions from 2026-10-01) and the
    Terms of Use:
    architecture/how-it-works.md:41-45 and 68-70 use a "Reserved tier / Burst tier /
    Performance tier defined in the service agreement" model. Vendor model: Reserve
    Commitment plus On-Demand, with fixed catalog tiers (UBF Ultra/Premium/
    Performance/Capacity/Adaptive; UFFO Standard/Performance/Premium/Adaptive;
    UDR B&F, UDR F&O; E//One for AI). "Burst" in vendor terms means Overdrive, which
    is performance above the SLA with the SLA suspended for that period plus 6 h.
    how-it-works.md:69 "burst headroom": the vendor term is the Buffer Capacity SLA,
    25% of the higher of reserve or EUC, capped at 1 PiB.
    how-it-works.md:88 "raw host-written data": EUC is host-written data plus
    incremental unique snapshot data. known-issues.md:43 counts thin provisioning;
    wrong.
    lifecycle/index.md:73 "burst billing accrues daily and is invoiced monthly":
    vendor bills On-Demand in arrears each calendar quarter on average daily
    Effective Usable consumption. The reserve is billed in advance (monthly,
    quarterly or annual).
    lifecycle:103, troubleshooting/index.md:60 and operations/index.md:93 "30 days
    lead time": vendor requires 28 or 45 days notice for unforecasted growth.
    lifecycle:43 "typically 3-5 year term": vendor offers a one-year commitment; UDR
    and Medical Imaging have a 36-month minimum; AI has 12 months.
    The SLA set is incomplete: the KB has only availability, performance and
    "capacity" (evergreen/evergreen-one/index.md:24-26). Vendor: 8 standard SLAs
    (performance, availability 99.9999%, buffer capacity, energy efficiency, zero
    planned downtime, no data migration, zero data loss, service activation date)
    plus the cyber recovery & resilience and site rebalance add-ons. Paid Power &
    Rack is a separate SLA/commitment: an upfront cash payment, net-new contracts
    only, minimum reserve by tier. Credits run 3%-100% per the guide's tables.
    scripts/index.md and cli-reference/index.md:211: the fields reserved_tib,
    consumed_tib, burst_consumed_tib and committed_tib, the paths /api/1.x and
    /subscriptions/{id}, and the /api/1.0 base are invented. The real Pure1 API uses
    /api/1.latest (1.0-1.7) with subscriptions, subscription-licenses (reservation,
    on-demand usage), subscription-assets and invoices.
    how-it-works.md:51 "component replacement within agreed response time" as an SLA
    and faq.md:20 Pure1 menu path: not verified.
    release-notes.md is a template table, not evidence.
  - Cert research (2026-11-25): no exam centres on Evergreen//One. Minor objectives:
    Cloud Specialist 1.03 (E//One consumption models, EUC), FAIS 2.02 (configure the
    E//One entitlement), Cyber Resilience Professional 3.04 (cyber recovery SLA,
    snapshot add-on), PAE 1.01 (EUC reference guide). DSA/FASP/FBSP have none.
    Fallback bar: the Evergreen//One Product Guide and Terms of Use, plus the
    Knowledge Portal E//One pages (overview, getting started: Entitlement Agent via
    Pure1 Edge Services on Purity 6.7+, Resource/Org Admin; UBF tier table; PPR FAQ).
    Verified as listed below.
    Sources (primary, vendor):
    https://www.everpuredata.com/products/evergreen-staas.html
    https://www.everpuredata.com/products/evergreen-staas/pricing.html
    https://www.everpuredata.com/legal/evergreen-one-product-guide.html
    https://www.everpuredata.com/legal/evergreen-one-terms-of-use.html
    https://www.everpuredata.com/content/dam/pdf/en/solution-briefs/sb-evergreen-one-advanced-slas.pdf
    https://www.everpuredata.com/content/dam/pdf/en/solution-briefs/sb-evergreen-one-storage-as-a-service.pdf
      (downloaded, not read in detail)
    https://support.everpuredata.com/api/khub/maps/C9usWXiYSubggXwtxw_5QA/topics
      (+ topic content: evergreenone-02, getting-started, UBF/UFFO/UDR service,
      PPR FAQ, cyber resiliency SLA report)
    https://static.pure1.purestorage.com/api-swagger/Pure1-1.latest.spec.yaml
    https://support.everpuredata.com/api/khub/maps/SzT0h9SShXLlgrV2VEVyLw/topics
      (cert objective topics)
    Target bar: size, contract-read and operate an E//One license: tier choice,
    reserve vs on-demand billing, EUC metering, buffer, Overdrive, all 10 SLAs with
    credit math, PPR, entitlement agent, Pure1 subscription API.
  - Gap vs blueprint (pages mentioning each term, out of 19): Zero coverage: Everpure,
    EUC/Effective Used Capacity, Effective Usable, Ultra, Adaptive, UBF, UFFO, UDR,
    buffer capacity/25%, energy efficiency, Paid Power & Rack, zero planned downtime,
    no data migration, zero data loss, service activation, cyber recovery, site
    rebalance, Overdrive, Entitlement Agent/Edge Services, Workload Planner, reserve
    commit(ment), in arrears, Product Guide/Terms of Use. Thin: premium 1,
    on-demand 1, service credit 1, capacity tier 2; "burst" 12 (wrong term);
    99.9999 7 (ok). Phase B should: rebuild architecture/lifecycle from the Product
    Guide and ToU (tier tables, guaranteed performance formula, SLA/credit tables,
    billing cadence, EUC definition, buffer and notice periods, Overdrive, PPR,
    add-ons); replace "burst tier" with On-Demand; rewrite scripts against the real
    Pure1 /api/1.latest/subscription-licenses and subscription-assets schema; add an
    Entitlement Agent onboarding procedure; merge in or remove the duplicate nested
    page under evergreen/; adopt Everpure naming.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.
- [x] storage/products/pure/flasharray
  - Audit (2026-11-25): 28 pages, 10,460 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). Largest: cli-reference
    1,292, scripts 1,216, troubleshooting/common-issues 1,009. "Applies to:" tally:
    22x "FlashArray Purity 6.x", 3x "Pure Storage FlashArray", 2x "Purity//FA 6.x".
    Purity versions named reach only 6.6.x; the newest is 6.4.10. No mention of
    6.7-6.12. operations/faq.md:20 says "6.5.x is the current recommendation".
    The install-upgrade.md:31-33 lifecycle table (6.4-6.6, dates marked "est.")
    has not been verified. Hardware is stale: the only hardware refs are //X,
    //X70R4, //C, //E and //XL, with zero R5 / XR5 / CR5 / XL R5 mentions.
    "Everpure" brand: 0 pages.
    CLI accuracy, checked against public Everpure KB articles in
    support.everpuredata.com search plus py-pure-client. Disproved (the real
    command is documented):
    - `puresyslog`: real is `purelog create --uri`. Lines:
      security/authentication.md:531-537, security/hardening.md:510-516 and 723,
      troubleshooting/diagnostics.md:937.
    - `puredirectoryservice setattr`: real is `pureds setattr` and
      `pureds role setattr`. Lines: security/authentication.md:113, 218, 225, 290
      and 294, security/hardening.md:103 and 153.
    - `puretime set --timezone`: NTP is `purearray setattr --ntpserver`.
      Lines: deploy/index.md:126-127.
    - `puredns set --servers`: documented syntax is
      `puredns setattr --nameservers`. Line: deploy/index.md:121.
    - `puresnap list/eradicate/recover`: snapshots are listed with
      `purevol list --snap`, `purevol snap` and `purepgroup snap`. Lines:
      operations/backup-restore.md:180, 328, 515-581 and 643,
      troubleshooting/common-issues.md:615-689, troubleshooting/diagnostics.md:832,
      operations/scripts.md:411 and 1123, operations/common-issues.md:36,
      security/access-control.md:218-245 (audit-filter sample output).
    - REST: security/authentication.md:367-369 sends the raw API token as
      `x-auth-token`. In REST 2.x, POST /api/2.x/login takes an `api-token` header
      and `x-auth-token` is the session token (py-pure-client
      authorization_api_v_2_47.py). Lines 371-378 also use a cookie jar, which is
      misleading.
    Found in no public Everpure doc (likely invented, unconfirmed because the
    FA CLI Reference is login-gated):
    - `purediag --send/--output`: troubleshooting/escalation.md:214, 217 and 358,
      troubleshooting/diagnostics.md:133 and 880-883, troubleshooting/common-issues.md:985
    - `puresnmptrap`: security/access-control.md:356, security/hardening.md:301-362
    - `purekms`: security/encryption.md:80-90
    - `purectl`: troubleshooting/escalation.md:60
    - `purerepl`: learning-path/index.md:64
    - `pureadmin global ...` and its sample output (api-token-ttl etc.):
      security/hardening.md:164-180, security/authentication.md:298 and 446-458,
      operations/cli-reference.md:47-53
    Confirmed real: purevol create --size, purevol list --space/--snap, purehost
    create --iqnlist/--wwnlist/--nqnlist, purehost setattr --personality, purepod
    create/add --array/replica-link, purepgroup snap --replicate-now, purearray
    list --space/--controller, purearray connect, purealert list, pureds list,
    pureport list, purehw list, puredrive list, pureadmin create/list --api-token
    [--expose], pureaudit list, pureapp list, purepolicy, purevgroup, puremessage,
    pureconfig list. The 5 pypureclient calls in scripts.md (get_alerts, arrays,
    drives, hardware, pods) exist in FA_2_26. scripts.md:570 /api/2.26/login is valid
    but old; current REST is 2.59.
  - Cert research (2026-11-25): Pure Storage rebranded to Everpure. Exams are on
    the Everpure Academy, still under academy.purestorage.com. The admin-level
    target is "Everpure Certified FlashArray Storage Professional" (FASP). Format:
    60 scored MCQ plus ~20 unscored, 120 min, $300 USD, online proctored
    (ExamStudio/Honorlock, webcam, closed book). Valid 3 years; renew by retaking
    or with CEE/CPE credits. Retake waits are 14 days, then 60 days after 3
    fails. Recommended experience is 6-12 months on FA (the academy page says
    12-24). New questions are written to Purity//FA 6.7, and older questions
    stay where still valid.
    FASP domains and weights:
    - D1 Administration 30%: volume config and system space, array config and
      management incl. upgrades and release notes, 3rd-party integrations, host
      connections (FC/iSCSI, SAN design, jumbo frames, VMware host settings),
      security/authentication (API tokens, zoning).
    - D2 Monitoring 20%: Pure1, Meta forecasting, data reduction ratio,
      Pure1/GUI/CLI reports, storage-relevant capacity.
    - D3 Troubleshooting 20%: troubleshooting resources (ActiveCluster checklist,
      directory services, VM Analytics), port identification, alerts and
      predictive support, incorrect config (async replication).
    - D4 Data Resilience 17%: snapshots, replication config, policy management,
      SafeMode, replication technologies (ActiveDR, async, bandwidth).
    - D5 FlashArray File 13%: configuration and DNS, AD join, protocol access.
    No exam code and no pass score are published (CertMetrics score report only).
    Sibling exam "FlashArray Implementation Specialist" (FAIS): 60 scored plus ~15
    unscored, 120 min, $300, written to Purity//FA 6.11.x. Domains: Pre-Install
    27%, Install 27%, Upgrade 28%, Post-Install 18%. It targets root-level
    implementers and covers XR4/XR5/CR5/XL R5, DirectFlash Shelf, HWNDU, Fusion
    and EG1.
    Current Purity//FA: the newest line in Everpure's REST table is 6.12.4 (REST
    2.59, which matches py-pure-client FA_2_59, v1.99.0 of 2026-11-11). 6.10.x
    ships REST 2.47-2.54. 6.11.x exists (cited by the FAIS guide).
    Current hardware: FA//X R5 (X20/X50/X70/X90), //XL R5 (XL130/170/190), //C,
    //E. //CR5 is named in the FAIS guide. //ST is not on the product page and
    was not verified.
    Retired exams (validity ended Nov 1 2024 at the latest): Administration
    Associate, Implementation Associate, FA Implementation Professional, Support
    Associate, FA Support Professional. The architect track (FAAP_004) is
    partner-only, so it is not the target here.
    Sources (primary, vendor):
    academy.purestorage.com/student/activity/2164505-certification-fasp;
    academy.purestorage.com/student/activity/2133577-it-certifications;
    academy.purestorage.com/student/activity/2164533-certification-fais;
    everpuredata.com/content/dam/pdf/en/course-descriptions/flasharray-storage-professional-course-description.pdf;
    everpuredata.com/content/dam/pdf/en/course-descriptions/peak-certification-guide.pdf;
    support.everpuredata.com/api/khub/maps/SzT0h9SShXLlgrV2VEVyLw/topics/{dQ8i9Zup73d3oUgL6e~LTw,
    veVu5nPY0eqfmaxSqnFI3A,MCl34ZIQ8MXcpfit9pkLrA,7bslVND9Ylhz~b_7pIB1mg,
    OtM2F29TQKPl0v5myf21sg}/content (FASP/FAIS guides and objectives, archived
    exams);
    support.everpuredata.com/api/khub/maps/rtT95j~_523s5ozUAoVkRg/topics/YA0HfNTsds7sLgR9qpqjEg/content
    (REST versions);
    .../maps/8SmdZy_23DWXM8POgAGGeg/topics/k2jGG14NqI5SWbRTVd~FjQ/content (puresw
    upgrade); support.everpuredata.com/api/khub/clustered-search (CLI checks);
    everpuredata.com/products/block-file-object-storage.html; ds-flasharray-x.pdf;
    ds-flasharray-xl.pdf; github.com/PureStorage-OpenConnect/py-pure-client.
    Target bar: pass FASP (Purity//FA 6.7+ blueprint, 5 domains) from the KB alone,
    with the CLI and REST commands correct against current 6.12 / REST 2.59.
  - Gap vs blueprint (pages mentioning each term, out of 28):
    Zero coverage:
    - FA File / AD join / protocol access (13% domain; only 2 pages mention
      SMB/NFS in passing, 0 config)
    - CloudSnap
    - VM Analytics
    - jumbo frames / MTU (5 pages mention MTU but none cover jumbo-frame design)
    - puresw / self-service upgrade
    - Fusion, realms
    - purepolicy / policy management
    - SafeMode retention lock
    - Everpure rebrand
    - R5 hardware (XR5/CR5/XL R5)
    - Purity 6.7-6.12
    Thin:
    - vVols 1
    - Meta forecasting 2
    - NVMe-TCP 3
    - snapshot offload 3
    - host personality 3
    - NDU 4
    - async replication 6
    - QoS 6
    - ActiveDR 8
    - SafeMode 8
    - LDAP/pureds 8
    - zoning 7
    - hosts/host groups 10
    Adequate (>=13): volumes 19, snapshots 19, Pure1 20, ActiveCluster 17, pods
    15, mediator 13, pgroups 16, iSCSI 15, FC 17, alerts 17, RBAC 14, API token 13,
    space 13.
    Phase B should:
    (1) Fix every disproved CLI command listed above (puresnap, puresyslog,
        puredirectoryservice, puretime, puredns set, x-auth-token), then remove
        or source-check purediag, puresnmptrap, purekms, purectl, purerepl and
        pureadmin global.
    (2) Re-baseline "Applies to" on Purity//FA 6.7+ (6.11 LLR / 6.12 FR) and REST
        2.x. Rewrite faq.md:20 and the install-upgrade.md lifecycle table from
        vendor data.
    (3) Add a FlashArray File section (config, DNS, AD join, SMB/NFS, export and
        snapshot policies via purepolicy).
    (4) Add Pure1 Meta forecasting, capacity planning, VM Analytics and reports.
    (5) Add a puresw self-service upgrade procedure, plus SafeMode retention lock
        and pgroup SafeMode.
    (6) Expand ActiveDR, async replication, CloudSnap/offload and replication
        bandwidth.
    (7) Add host config depth: personality, jumbo frames, zoning, NVMe-TCP.
    (8) Update hardware to R5 and the Everpure naming.
    (9) Add a FASP domain-mapped study page with weights.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 5
    items). Queue file only.
- [x] storage/products/pure/flashblade
  - Audit (2026-11-25): 28 pages, 9,194 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). "Applies to:" 27 hits:
    20x "FlashBlade Purity//FB 4.x", 4x "Pure Storage FlashBlade", 3 other
    4.x variants. Highest Purity//FB release named is 4.4 (release-notes.md:25,
    operations/install-upgrade.md:35); exams are written to 4.5.x and cite User
    Guide 4.5.6. "Everpure" appears on 0 pages; "Pure Storage" 79 times.
    Hardware: FlashBlade//S named on 5 pages, //E on 2, //EXA 0, S100/S200 R2/
    S500 R2 model line 0 (one "S200" throughput aside, deploy/index.md:670);
    DFM/XFM/FIOM 0. release-notes.md is template-generated ("Unverified version
    history", line 18) -- not evidence.
    CLI is largely INVENTED: a "purefb <noun>" CLI appears on 681 lines across 18
    pages (operations/cli-reference.md 197 lines, e.g. :41 "purefb array show",
    :45 "purefb hardware show"; operations/procedures.md 64 lines;
    security/access-control.md:46-56 "purefb admin create --role ..."; "purefb
    login" on 9 pages, e.g. security/hardening.md:572; "pureflashblade" 7 lines).
    Everpure docs show purefs/puresubnet/purenetwork vip/purehw/puredrive/
    puresupport/pureobj* -- "purefb" appears there only as a file system name.
    Real commands are nearly absent: purefs 4 lines/1 page, purebucket 2/1,
    pureobjaccount/pureobjuser/puresubnet 0. REST: security/authentication.md:470
    uses /api/2.12/filesystems (the real path is /file-systems);
    architecture/integrations.md:172,224 filter alerts on state='unflagged'
    (valid states: open/closing/closed/waiting to downgrade; flagged is a
    boolean); integrations.md uses a literal "/api/2.x/" in its paths. The
    pypureclient calls in the KB (get_arrays/get_file_systems/get_blades/
    get_alerts/get_buckets/get_hardware/get_file_system_replica_links) exist in
    FB_2_30.
  - Cert research (2026-11-25): Everpure Academy has 3 FlashBlade exams: FB
    Storage Professional (FBSP), FB Implementation Specialist (FBIS), FB Support
    Specialist (FBSS; partner/support-oriented, objectives not pulled). FBSP: 60
    scored MCQ + ~20 unscored, 120 min, $300, online-proctored (webcam), closed
    book, valid 3 yr; new items written to Purity//FB 4.5.x; 6-12 mo FB
    experience. Domains: 1 Array Admin 20% (Fusion fleet create/join/leave,
    Servers, maintenance windows, identity services and built-in roles,
    networking incl. LAG/SMTP-TLS/NTP, REST API tokens and API clients,
    architecture: blades/DFM/XFM/FIOM, models, Zero Move Tiering); 2 Protocol
    Admin 30% (NFS incl. RapidFile Toolkit, SMB, S3 incl. lifecycle,
    data-path identity, S3 IdP, Servers vs identity services); 3 Monitoring 10%
    (Pure1 Manage assessment/reporting, on-box perf/capacity, shared metadata
    space); 4 Cyber Resilience 20% (file snapshots and policies, S3 versioning,
    SafeMode capacity/modify/disable, file replication failover/failback,
    fan-in/fan-out, object replication active-passive/active-active/cascading,
    erasure-coding parity overhead, encryption); 5 Troubleshooting 20% (perf/
    capacity, quotas, Always-on QoS, iperf, LAG/TCP/authority load balancing,
    POSIX/SMB ACL/NFSv4.1 ACL, LDAP/AD, alerts, purehw/puredrive/puresupport,
    phone home). FBIS: 60 scored + ~15 unscored, 120 min, $300, 4.5.x;
    implementation engineers, 3-5 yr storage + 6-12 mo Everpure + NAS.
    Domains: 1 Pre-install/upgrade 18% (power/rack/cable/uplink, PER/IWB
    validation, subnets/LAG/proxy/DNS/NTP/SMTP, OOB vs in-band mgmt); 2
    Single/multi-chassis install 22% (XFM 3200 vs 8400, //E EC vs EX chassis,
    heterogeneous DFM rules, upgrade "hops", data VIP); 3 Upgrades/conversions/
    expansions 38% (SC->MC, MC->6+ chassis, first-gen->//S NDU, blade/DFM
    add, evacuate, DFM consolidation); 4 Post-install (weight not printed, 22%
    by subtraction: healthchecks, VIP/LAG/VLAN, FEC, Fusion fleet, LDAP,
    LACP/LLDP/FEC troubleshooting). Current hardware: FlashBlade//S in
    //S100, //S200 R2, //S500 R2 (5U chassis, up to 12 PB raw), plus
    FlashBlade//E and FlashBlade//EXA. Latest REST in py-pure-client 1.99.0
    (2026-11-11) is FB 2.30. The newest GA Purity//FB release (4.6?) was not
    verified: release notes are not reachable through the public API.
    Sources (primary, vendor): support.everpuredata.com/api/khub/maps/
    SzT0h9SShXLlgrV2VEVyLw/topics (+ topic content PbCS0s29xcGptN8kNqjYFQ,
    me~z82n1PgLkppT43VOHLg, fIsjpeuReSXmVyd6ZXCW3g, rK3~p9jde9lj2F78sOIYTQ,
    ghotNMreap~HvXgoWaaanA, GhoGpC1DsLan8GZohvf6Dw, OtM2F29TQKPl0v5myf21sg);
    academy.purestorage.com/student/activity/2133577-it-certifications,
    .../2164506-certification-fbsp, .../2164787-certification-fbis; khub maps
    e_ocElfFXJDZdhWUpZlqQA (FB//S), WAuawOL9YY9Gp1puVzgosA (FB//EXA),
    ophqrikZf8p16y~nVCrUpw (FB REST API); topics V2wr2BIKrQgyJINkDTLSbg/
    ydnsDTy6U~J~tedVNxmkqw (Oracle FB config: purefs/purenetwork) and
    5fTkiPrPk30cfqHrJ~QswA/u1~JCgny3mc9KFXMgucihg (NVIDIA data VIP: puresubnet,
    purenetwork vip, purefs); khub clustered-search; github.com/
    PureStorage-OpenConnect/py-pure-client (FB_2_30 client, file_systems/alerts
    APIs, alert_v_2_20 model).
    Target bar: pass FBSP (admin, 4.5.x) with FBIS install/expansion depth as a
    stretch; every CLI/REST example is real Purity//FB syntax.
  - Gap vs blueprint (pages mentioning each term, out of 28): Zero coverage:
    Everpure 0, Fusion/fleet 0, Servers (FB object) 0, Zero Move Tiering 0,
    DFM/XFM/FIOM 0, //EXA 0, multi-chassis 0, erasure coding 0, QoS 0,
    fan-in/fan-out/cascading 0, FEC 0, iperf 0, RapidFile Toolkit 0.
    Thin: realms/multi-tenancy 1, EC/EX chassis 1, quotas 2, //E 2, Rapid
    Restore 2, object replication 3, S3 versioning 3, data reduction 3,
    lifecycle 4, maintenance window 4, SafeMode 5, snapshot policy 5, SAML/SSO
    5, //S 5, phone home 6, file replication 7, object store account 8, NDU 8.
    Broad but shallow: NFS 23, SMB 22, S3 22, file systems 20, snapshots 18,
    buckets 18, REST 24, Pure1 16, LAG 14, VIP 14, directory services 12.
    Phase B should: (1) rewrite operations/cli-reference.md and every "purefb"
    block (681 lines, 18 pages) to real Purity//FB syntax from CLI Reference
    4.5.x (confirmed: purefs, puresubnet, purenetwork, purehw, puredrive,
    puresupport, pureobj*; still to confirm: purebucket, pureobjaccount,
    purepolicy etc.); (2) fix the REST paths (file-systems, alert filters, a
    concrete version via GET /api/api_version); (3) rebrand to
    Everpure and move Applies-to to Purity//FB 4.5.x; (4) add architecture
    pages: blades/DFM/XFM/FIOM, //S100/S200 R2/S500 R2 vs //E (EC/EX) vs //EXA,
    erasure-coding overhead, encryption, Zero Move Tiering; (5) add Fusion fleet,
    Servers, realms and maintenance windows; (6) cover SafeMode capacity and
    disable, file and object replication topologies (fan-in, fan-out,
    cascading, active-active), failover/failback; (7) add S3 lifecycle,
    versioning, IdP, Always-on QoS, quotas, ACL models, RapidFile Toolkit; (8)
    give FBIS SC->MC/first-gen->//S/DFM evacuation procedures their own pages;
    (9) add a per-domain practice-question bank weighted 20/30/10/20/20.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered this item
    and the 9 others done alongside it, none touched docs/). Queue file only.
- [x] storage/products/pure/pure1
  - Audit (2026-11-25): 25 pages, 2,167 lines, 16 subdirs (alerts, architecture,
    capacity, cli-reference, deploy, design-standards, health, integration,
    learning-path, lifecycle, operations, performance, scripts, security, support,
    troubleshooting, vendor-support). "Applies to:" tally: "Pure1" x16, "Pure
    Storage" x2, "Pure1 cloud portal" x1, "Pure1 (cloud portal - no on-premises
    install)" x1. Uses "Pure Storage" throughout; "Everpure" on 0 pages (vendor
    rebranded; API spec and Knowledge Portal now say Everpure). No invented "pure1"
    CLI found (cli-reference is curl + PyJWT). API errors vs Pure1-1.latest spec
    (v1.7): subject_token_type is "urn:ietf:params:oauth:token-type:json_web_token"
    at security/index.md:87 and scripts/index.md:32 - spec requires
    "...token-type:jwt" (cli-reference/index.md:21 is correct). JWT payload at
    security/index.md:74-80 and scripts/index.md:18-23 sets aud="pure1:auth:mfa",
    sub, jti - spec: for Pure1 only iss (Application ID), iat, exp are required;
    aud/sub/kid are FlashArray/FlashBlade-only (aud = client id, not that string);
    spec says iat/exp in milliseconds, KB uses seconds (all 3 snippets incl.
    cli-reference/index.md:15). scripts/index.md:48 calls "/workloads" with
    anomaly_state/anomaly_type fields - no such endpoint or fields; real ones are
    /assessment/security/anomalies (+ /assessment/security/insights/arrays, /cves).
    cli-reference/index.md:35,38 use "?fields=name,capacity,space" - spec has no
    "fields" parameter and Array has no capacity/space (capacity comes from
    /metrics, /metrics/history). lifecycle/index.md:20 claims a v2 API at
    /api/2.x/ for tags/subscriptions - spec is single 1.x line (1.0-1.7 +
    1.latest; Pure1-2.0 spec URL 403); tags at /arrays/tags, subscriptions at
    /subscriptions in 1.latest. operations/faq.md:31 and lifecycle/index.md:30
    "API Registration" path is legacy-real (vSphere plugin docs) but exam now
    teaches API keys registered in Everpure IAM with role + scope.
    Features: "Pure1 Meta" (5 pages) and "Workload Planner" (1) do exist in
    Everpure docs (Cloud Dedicated Azure features page) but are not exam terms.
    release-notes.md:25,29 rows (2024.3 "AI-driven anomaly detection", 2022.3
    "ransomware assessment module GA") are template-generated, unverified.
    Not verified: SCIM provisioning (security/index.md:60,127), "Rotate Key"
    menu (lifecycle/index.md:30, troubleshooting/index.md:55), OIDC SSO
    (learning-path/index.md:80), Admin/Read-only role names (security/index.md:51-52).
  - Cert research (2026-11-25): Everpure Certified Pure1 Professional (P1P),
    Professional tier, no prerequisite; recommended 3-5 yrs industry + 2-3 yrs
    Everpure. Study-guide pages created 2026-10-12..20, revised 2026-10-23; new
    questions written to Purity//FA 6.9. Domains: 1 Mastering Unified
    Observability 30% (1.01 Fusion fleet mgmt/Fleet Administration/Topology View;
    1.02 alerts, notifications, health, SafeMode mgmt, Executive Dashboard; 1.03
    Resources/Performance/Capacity/Analytics/VM Analytics; 1.04 App/Data
    Intelligence, Assessments, AI Copilot, sustainability; 1.05 Mobile App,
    public APIs + auth, Reporting); 2 Managing Storage and Subscription
    Lifecycles 30% (2.01 appliance + subscription genealogy; 2.02 subscriptions;
    2.03 proactive recommendations; 2.04 Planning page, reserve-level
    simulations; 2.05 quotes/orders/install scheduling; 2.06 self-service Purity
    upgrades, Support Center); 3 Securing and Protecting Storage Environments
    20% (3.01 Everpure IAM unified roles; 3.02 Security + Data Protection
    Assessments; 3.03 anomaly detection incl. multi-dimensional admin-ops
    anomalies; 3.04 Protection pages: Snapshots, Periodic/Continuous Replication,
    ActiveCluster, ActiveDR; 3.05 Log Center, SIEM/OpenTelemetry); 4 Driving IT
    Automation 20% (4.01 AI Copilot; 4.02 Workflow Orchestration - triggers,
    Test recipe, run logs; 4.03 heterogeneous automation, Pure1 Manage MCP
    Server, On-Prem Agent). 20 public sample questions. Format (program-wide FAQ):
    multiple-choice, online-proctored with webcam, closed book; Professional
    exams $300 USD; valid 3 years, renew by retaking. Question count, duration,
    passing score: not published in the P1P guide (not verified). Note: the
    academy IT-certifications page as fetched by curl lists 12 certs and does not
    name Pure1 Professional (may be JS-rendered or not yet on the storefront).
    Sources (primary, vendor):
    https://support.everpuredata.com/api/khub/maps/SzT0h9SShXLlgrV2VEVyLw
    https://support.everpuredata.com/api/khub/maps/SzT0h9SShXLlgrV2VEVyLw/topics
    .../topics/aKhlbEwC9F~LoTcmmoMh2w/content (P1P study guide)
    .../topics/RTWJxvjJo6lujOIomJE1hQ/content (exam objectives)
    .../topics/GCRLl6Y4V38ojYrxA6cPww/content (study resources)
    .../topics/odSl9xbwv5PZJrwb0t6hpw/content (sample questions)
    .../topics/ZZtNzLlG8VZxt4OEY1pbvQ/content (recert, 3 years)
    https://academy.purestorage.com/student/activity/2133577-it-certifications
    https://static.pure1.purestorage.com/api-swagger/Pure1-1.latest.spec.yaml
    https://support.everpuredata.com/api/khub/clustered-search (feature lookups)
    Target bar: pass Everpure Certified Pure1 Professional (P1P, Oct-2026 guide).
  - Gap vs blueprint (pages mentioning each term, out of 25): Zero coverage:
    Topology View, Executive Dashboard, SafeMode, VM Analytics/VM Collector,
    App/Data Intelligence, AI Copilot, mobile app, appliance/subscription
    genealogy, Evergreen//One reserve, orders/install scheduling, Everpure IAM /
    unified roles, Security Assessment / security score, Data Protection
    Assessment, ActiveCluster/ActiveDR/replication pages, Workflow
    Orchestration, MCP server, Edge Services, "Everpure" name; self-service
    upgrade 1 (unrelated snapshot-restore line only). Thin: Fusion/fleet 1,
    sustainability 1, Log Center/SIEM/OpenTelemetry 1, subscriptions 2,
    recommendations 2, reporting 4, planning/simulation 6, anomaly 6 (mostly
    learning-path prose + a fake /workloads script). Phase B should: fix the 3
    auth snippets (token-type:jwt, iss/iat/exp in ms, drop aud/sub/jti for
    Pure1), replace /workloads with /assessment/security/anomalies, remove
    fields= and the v2 API claim, use /metrics(/history) for capacity; rebrand
    to Everpure where vendor UI does; build new pages per domain: fleet/Fusion
    + Topology View, alerts/notifications + SafeMode mgmt, Analytics/VM
    Analytics, AI Copilot, Assessments (security, data protection,
    sustainability), anomaly detection, Protection pages, Everpure IAM + API
    keys, subscriptions/genealogy/planning/reserve simulation/recommendations,
    orders + self-service upgrades, Log Center/OpenTelemetry SIEM, Workflow
    Orchestration + On-Prem Agent, Pure1 Manage MCP Server, mobile/Reporting;
    add a P1P exam-prep page mapping objectives 1.01-4.03 to KB pages.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered this item
    and the 9 others done alongside it, none touched docs/). Queue file only.

### Virtualization
- [x] virtualization/openshift
  - Audit (2026-11-25): 27 pages, 9,889 lines, 22 subdirs (architecture/{design-
    standards,how-it-works,integrations}, deploy, learning-path, operations/{backup-
    restore,cli-reference,health-checks,install-upgrade,procedures,scripts},
    security/{access-control,authentication,encryption,hardening}, troubleshooting/
    {common-issues,diagnostics,escalation}). Focus is general OpenShift Container
    Platform admin (IPI/UPI, oc, RBAC/OAuth, MCO, etcd, must-gather), NOT OpenShift
    Virtualization: 0/27 pages mention kubevirt/virtctl/VirtualMachineInstance/
    "OpenShift Virtualization" (0 pages in all of docs/ either). "Applies to:" =
    25x "OpenShift 4.x", 1x "OpenShift Container Platform 4.x", 1x "OCP 4.12-4.16"
    (troubleshooting/known-issues.md). Highest version cited anywhere is 4.16
    (mentions span 4.3-4.16; upgrade example uses 4.14.5) -> STALE: latest 4.x is
    4.22 (GA 2026-06-09, EUS to 2028-06-30/2029-06-30) and OCP 5.0 went GA
    2026-11-03; docs.redhat.com OCP landing now redirects to /5.0. 4.16 left EUS
    Term 1 on 2026-06-27. release-notes.md is template-generated, not evidence.
    CLI accuracy (checked vs OCP 4.22 "CLI tools" oc/oc adm reference):
    * security/authentication/index.md:287 `oc adm create-api-client-config` (with
      kubeadm path /etc/kubernetes/pki/ca.crt) -> not in the 4.22 oc adm reference
      (only create-bootstrap-project-template / create-error-template /
      create-login-template / create-provider-selection-template exist). Remove.
    * troubleshooting/known-issues.md:52 `oc get csr | grep Pending | oc certificate
      approve` -> no `oc certificate` command; it is `oc adm certificate approve`,
      and names must be passed (e.g. via xargs), not piped on stdin.
    * operations/install-upgrade/index.md:399 `oc patch co <op> --type=json` removing
      /status/conditions -> unsupported hack (status is operator-owned); no doc
      basis found; drop or mark as RH-support-only with no command.
    * ICSP: 5 pages use ImageContentSourcePolicy, 0 pages mention
      ImageDigestMirrorSet/ImageTagMirrorSet; 4.22 disconnected docs say ICSP is a
      deprecated feature. Rewrite to IDMS/ITMS.
    * Verified OK in 4.22 reference: oc adm certificate approve, oc adm groups sync
      (--sync-config/--confirm), oc adm top images, oc secrets link, oc create
      token, oc set data, oc policy scc-subject-review, oc import-image, oc adm
      upgrade --to-image (+ --allow-explicit-upgrade, in disconnected docs),
      project.config.openshift.io projectRequestTemplate patch.
  - Cert research (2026-11-25): Target = EX280, now titled "Red Hat Certified System
    Administrator in OpenShift" (renamed 2026-05-11 from "Red Hat Certified
    OpenShift Administrator"; Red Hat blog: only names changed, content/difficulty
    identical). Exam page: based on OCP 4.22, 3.0 h hands-on, product docs provided
    during exam; multiple exam versions in use (designated version objectives via
    LMS). Old URL .../ex280-red-hat-certified-openshift-administrator-exam returns
    404; live page is .../red-hat-certified-openshift-administrator-exam (the
    .../ex280-red-hat-certified-specialist-openshift-administration-exam URL
    redirects there). Objective domains: Manage OCP (web console, CLI, projects,
    images tags/digests, query/format/filter resources, events/alerts/logs, cluster
    health, troubleshooting, use product docs, + all Technologist-in-OpenShift
    tasks); Declarative resource mgmt (YAML manifests, Kustomize + overlays,
    secrets, configmaps); Deploy apps (templates, Helm charts, replica sets,
    labels/selectors, services, external access); AuthN/AuthZ (HTPasswd IdP,
    users, passwords, groups, permissions); Network security (SDN troubleshooting,
    routes, ingress, TLS internal/external, NetworkPolicy, non-HTTP/SNI apps,
    LoadBalancer service); Developer self-service (cluster resource quotas, project
    quotas, resource requirements, limit ranges, project templates); Operators
    (install/uninstall/delete); App security (service accounts, privileged apps,
    SCCs, secrets, app access to Kubernetes APIs, Jobs, CronJobs).
    Other: EX316 "Red Hat Certified Specialist in OpenShift Virtualization" (title
    unchanged, not in rename table), based on OCP 4.18, 4 h; objectives cover the
    virt operator via OLM, VM provisioning/access/RBAC, UDN/ClusterIP/NodePort/
    routes, Multus + NMState, storage/disk attach/detach, OADP backup/restore,
    templates + cloud-init, snapshots, OVA import, cloning via DataVolumes, live
    migration, node maintenance/drain, run strategy, probes/watchdog, eviction
    strategy, affinity/taints. Not a fit for this section's current content.
    Sources (primary, vendor):
    https://www.redhat.com/en/services/training/red-hat-certified-openshift-administrator-exam
    https://www.redhat.com/en/services/training/ex280-red-hat-certified-specialist-openshift-administration-exam
    https://www.redhat.com/en/services/training/red-hat-certified-specialist-openshift-virtualization-ex316
    https://www.redhat.com/en/blog/validate-targeted-expertise-major-updates-red-hat-certification
    https://access.redhat.com/product-life-cycles/api/v1/products?name=Openshift%20Container%20Platform%204
    https://access.redhat.com/support/policy/updates/openshift
    https://docs.redhat.com/en/documentation/openshift_container_platform/
    https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html-single/cli_tools/index
    https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html-single/disconnected_environments/index
    Target bar: pass EX280 (OCP 4.22) hands-on - every objective doable from KB
    pages alone, with oc commands valid on 4.22.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage:
    Kustomize 0, Helm 0, ClusterResourceQuota 0, route termination types
    (edge/passthrough/reencrypt) 0, `oc expose`/`oc create route` 0, Operator
    install via Subscription/OperatorGroup 0, batch Job 0, liveness/readiness
    probes 0, skopeo 0, ImageDigestMirrorSet 0, OpenShift Virtualization 0. Thin:
    Templates/oc process/new-app 1, oc adm groups 1, user create/delete + groups
    new/add-users 1, ResourceQuota 1, LimitRange 1, project request template 1,
    LoadBalancer svc 1, MetalLB 1, ImageStream 1, ReplicaSet 1, kind: Route/oc get
    route 1, CSV/operator uninstall 1, PrometheusRule/alerting 1, HTPasswd 2,
    CronJob 2, TLS service-ca/serving-cert 2, SCC 3, oc rollout 3. OK: NetworkPolicy
    4, OperatorHub/OLM 5, Alertmanager 5, oc create secret 6, image digests 6,
    selectors/matchLabels 6, must-gather 7, cluster-admin 9, ServiceAccount 13,
    jsonpath/custom-columns 13, ConfigMap 14.
    Phase B should: (1) bump all "Applies to:" to OCP 4.22 (note 5.0 GA) and drop
    4.12-4.16 examples; (2) fix the 3 invalid/unsupported commands above and move
    ICSP -> IDMS/ITMS; (3) add exam-shaped pages: Kustomize base/overlays, Helm +
    templates, routes (edge/passthrough/reencrypt, custom certs) + ingress +
    non-HTTP/SNI + LoadBalancer/MetalLB, HTPasswd IdP end-to-end (users, password
    change, groups, role bindings), quotas/ClusterResourceQuota/LimitRange/project
    template, operator install/uninstall/delete via OLM CLI+console, SA + SCC +
    privileged pods + API access, Jobs/CronJobs, probes, image tags vs digests;
    (4) add an EX280 objective-to-page map in learning-path/; (5) decide whether
    OpenShift Virtualization (EX316) needs its own section - the virtualization/
    parent implies it but none exists anywhere in the KB.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered this item
    and the 9 others done alongside it, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/aria-automation
  - Audit (2026-11-25): 27 pages, 5,631 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). "Applies to:" tally:
    18 "Aria Automation 8.x", 5 "VMware Aria 8.x", 1 "8.x (vRealize Automation)",
    1 "8.x / 9.x" (troubleshooting/escalation.md:15), 1 "8.x / 8.16+",
    1 "8.x / 2403+". Version mentions: 8.10-8.18 only; "VCF Automation" on 0 pages,
    so the whole section presents Aria Automation 8.x as current. 8.x
    constructs (cloud zones, flavor/image mappings, ABX, vIDM, Aria Suite
    Lifecycle) are covered; no VCF 9 construct is.
    Invented or unverified CLI/API (no Broadcom source found):
    `vracli restore list|start|status` operations/backup-restore.md:89-107 and
    `vracli backup status` operations/install-upgrade.md:94,119. Broadcom backup
    guidance is snapshot/image-based (KB 343821).
    `vracli cloud-account list|sync` deploy/index.md:184-185,204-205,316.
    `vracli cluster health` deploy/index.md:280, install-upgrade.md:148.
    `vracli rcs restart`, `vracli pg password set` operations/procedures.md:509-520.
    `vracli vidm config --host`, `proxy set --http`, `ntp set --servers`
    operations/cli-reference.md:148,193,204. KB 326114 documents
    `ntp show-config|status` instead.
    `/iaas/api/cloud-accounts/<id>/data-collection` architecture/integrations.md:34,
    `/iaas/api/data-collector-registrations` integrations.md:167, and
    `.../schedule-data-collection` cli-reference.md:643 are not in the IaaS API
    reference (it has `/iaas/api/data-collectors`).
    Auth flow: security/authentication.md:34,56 (jq `.token`),
    cli-reference.md:419-432 and diagnostics.md:103 (`.cspAuthToken`) take the token
    straight from /csp/gateway/am/api/login, and the pages disagree on the field
    name. Documented flow (KB 346005): `login?access_token` -> `refresh_token` ->
    POST /iaas/api/login {refreshToken} -> `.token`.
    authentication.md:50 says "8 hours"; KB 346005 says 25 min idle.
    Fabricated-looking ConfigMap `aria-automation-config` cli-reference.md:383-400.
    release-notes.md is a template ("Not yet verified").
  - Cert research (2026-11-25): In VCF 9 the product is "VCF Automation" (VCFA).
    Per the VCF 9.0 RN, the Assembler, Service Broker and Orchestrator UIs are
    merged into Consume / Design / Content & Policies menus. Orchestrator is now
    "VCF Operations orchestrator (previously known as VMware Aria Automation
    Orchestrator)". Org admins integrate IdPs of their choice. Org types are
    All Apps (Supervisor/VPC-based) and VM Apps (classic Aria-style cloud zones).
    Aria Automation 8.18.1 (2024-10-09) is the last 8.x release in the Broadcom
    build table; it still gets cumulative updates (8.18.1 CU #5 KB exists). EOGS
    for 8.18.x is 2027-10-11, and Broadcom recommends moving to VCF 9 / VVF 9.
    There is a dedicated exam: Advanced VMware Cloud Foundation 9 Automation
    (3V0-21.25), credential VCAP-VCF Automation. Guide dated Nov 2026: 60 items,
    pass 300 scaled, 135 min, Pearson VUE, $250, no VCP prerequisite listed.
    Objectives: 2.1 Supervisor and Supervisor NSX components; 3.1 tenancy
    deployment models, org types (All Apps vs VM Apps), regions / cloud zones /
    quotas / flavors / VM classes / images / extensibility.
    4.1 Provider Mgmt: portal, IdP, Regions, provider content libraries, rights
    bundles for Orchestrator, system/global roles, VCF Data Services, provider
    certs, org branding, create/delete org, Provider Consumption Org (PCO).
    4.2 Org Mgmt (All Apps): IdP, access control, integrations (Orchestrator,
    Git), certs and secrets, projects, governance policies, Namespace Class, VPCs
    and connectivity profiles, Private Transit Gateway IP blocks and IP quotas.
    4.3 Consumption: org content library, images, subscriptions, resource types,
    custom property groups, custom resources and resource actions, blueprints,
    Service Catalog, Day 2 actions, deploy/configure VCF Ops orchestrator,
    workflows, actions, plug-ins.
    5.1 monitor VCFA via VCF Operations, Provider Mgmt and All Apps orgs.
    Also: 2V0-17.25 Obj 4.4 "VCF: Consume and Automate" (12 VCFA bullets).
    The old 2V0-31.23 (Aria Automation 8.10, VCP-CMA 2024) is absent from the
    2026 VCF cert-paths PDF but not on the Jul-2025 retired list; current status
    not verified. 2V0-31.21 retired 2024-01-31.
    Sources (primary, vendor): docs.broadcom.com/doc/VCAP-Automation-exam-guide;
    broadcom.com/support/education/vmware/certification/Automation-9.0;
    docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide;
    docs.broadcom.com/doc/vmw-certification-paths;
    docs.broadcom.com/doc/vmware-retired-exams-certifications-and-badges;
    docs.broadcom.com/doc/vmware-vcp-cma-8.10-exam-preparation-guide;
    techdocs.broadcom.com VCF 9.0 RN (platform-whats-new, whats-new-vcf-automation,
    bill-of-materials); knowledge.broadcom.com KB 318130, 456708, 426100, 343821,
    326114, 346005, 389217; developer.broadcom.com VM Apps org /iaas/api/login
    (9.0) and Cloud Assembly IaaS API Cloud-Account / Data-Collector pages.
    Target bar: 3V0-21.25 VCAP-VCF Automation objectives (superset of 2V0-17.25
    Obj 4.4), keeping 8.18 content as a legacy/migration track to EOGS 2027-10-11.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: VCF
    Automation, provider management/portal, All Apps/VM Apps, Supervisor, rights
    bundle, Namespace Class, transit gateway, VM class, VKS, Data Services, org
    branding, Content Hub, VCF Operations orchestrator. Thin: organization/tenant
    2, region 2, VPC 1, VCF/Aria Operations 1, property group 2, custom form 1,
    IdP/OIDC/SAML 4, resource/Day-2 action 4, content source/library 5, Git
    integration 3, quota 7, provider 8. Legacy-heavy: cloud template/blueprint
    20, project 15, approval 15, policy 14, ABX 13, vIDM/WS1 Access 13,
    Orchestrator 10, cloud zone 9.
    Phase B should: (1) add VCF Automation 9.x pages: provider portal, regions,
    provider networking, orgs (All Apps vs VM Apps, PCO), IdP, VPC / transit
    gateway / IP quotas, namespace classes, content libraries, governance
    policies, blueprints and catalog, Day 2, VCF Ops orchestrator, monitoring via
    VCF Operations; (2) relabel existing pages as Aria Automation 8.18 (EOGS
    2027-10-11) and add an 8.x -> VCFA import/migration page (KB 426100); (3) fix
    or remove the invented vracli commands and IaaS paths listed above, rewrite
    auth to the KB 346005 refresh-token flow, and drop fabricated ConfigMaps and
    expected outputs; (4) replace the template release-notes table with the KB
    318130 build table.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered this item
    and the 9 others done alongside it, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/aria-operations
  - Audit (2026-11-25): 38 pages, 6,598 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). Largest: procedures.md
    682, troubleshooting/diagnostics.md 533, operations/health-checks.md 507,
    deploy/index.md 422. "Applies to:" all 8.x: "Aria Ops 8.x" 19, "VMware Aria
    8.x" 10, "Aria Operations 8.x" 6, 3 variants 1 each. Versions cited: 8.10-8.18
    only; zero pages mention VCF Operations, VCF 9, or Fleet Management (only 1
    says "Cloud Foundation"). Presents 8.x as current; no 9.0 rename/upgrade note.
    release-notes.md is the template "Unverified version history" table.
    Invented/wrong CLI and API (verified against Broadcom primary sources):
    - `vracli` (Aria Automation/Orchestrator appliance CLI, not Ops) used as the
      Ops CLI on 42 lines in 7 files: operations/cli-reference.md:25,28,31,68,74,
      123,126,158,164,199,202,228,275 (section headed "vcops-admin CLI" :19);
      operations/backup-restore.md:24-129 (12 lines); operations/scripts.md:43,47,
      51,84; troubleshooting/common-issues.md:17,60,141,182;
      operations/procedures.md:347,360,377; operations/health-checks.md:46,96;
      learning-path/index.md:56.
    - `vcops-cli.sh cluster-status|adapter-status` deploy/index.md:146,172,202,
      256,335,342,348,372,399 and `/usr/lib/vmware-vcopssuite/python/bin/
      vcops-admin` troubleshooting/escalation.md:143,146,166,173,283,293,297 are not
      in KB 413798; documented tools are `vrops-status` + `service vmware-vcops|
      api|analytics|collector|gemfire|vpostgres|vmware-casa ...` (vrops-status on
      0 pages). Cluster tool is sliceConfiguration/bin/vcopsClusterManager.py
      (KB 313533, located by search, not fetched).
    - Suite API paths absent from the VCF Operations 9.0 API reference:
      /suite-api/api/health troubleshooting/diagnostics.md:23,194,529;
      /api/analytics + /api/analytics/run troubleshooting/common-issues.md:117,123;
      /api/adapterinstances troubleshooting/diagnostics.md:209; /api/backups
      operations/backup-restore.md:85,89; /api/resources/count
      operations/health-checks.md:473; /api/notifications/test
      operations/procedures.md:303; /api/notifications/<id>/actions/test
      troubleshooting/common-issues.md:222; /api/auth/userquery
      security/access-control.md:97. Confirmed real: auth/token/acquire (11 uses,
      body username/password/authSource OK), deployment/node/status,
      auth/usergroups, alerts, alertdefinitions, adapters, adapterkinds,
      resources, resources/query, notifications/rules, versions/current.
    - Header `Authorization: vRealizeOpsToken` on 32 lines; 9.0 header scheme
      (OpsToken?) not verified from primary source.
  - Cert research (2026-11-25): Dedicated live exam exists: Advanced VMware Cloud
    Foundation 9 Operations (3V0-22.25) -> VCAP-VCF Operations; exam guide dated
    November 2026; 60 items, pass 300 scaled, 135 min, Pearson VUE; content based
    on VCF 9; only Section 4 testable (16 objectives); courses VCF Operations:
    Advanced Design / Advanced Configuration / Advanced Troubleshooting [V9.0].
    Objectives: 4.1 Day-2 tasks (Unified Cloud Proxies/Collector Groups, scale
    Ops/Logs/Networks, Automation Central jobs, RBAC, new integration); 4.2
    capacity (allocation vs demand models, reclamation: powered-off/idle VMs,
    snapshots, orphaned disks, exclusions; rightsizing policy; custom profiles);
    4.3 What-If (add/remove workloads, hosts, HCI hosts; migrate to VMware Cloud
    or public cloud; commit multiple); 4.4 cost (currency, provider/consumer,
    cost vs price, cost drivers, rate card, chargeback, billing); 4.5 policies
    (create/apply, hierarchy, assign to object); 4.6 workload optimization
    (business vs operational intent, host/cluster intent, Moderate/Consolidate/
    Balanced, buffer, Advanced Workload Placement w/ VCF Automation); 4.7 apps
    (custom groups, Service Discovery vs Managed vs open-source Telegraf, Business
    Applications); 4.8 management packs (install/configure, Kubernetes, MP
    Builder); 4.9 alerts, outbound plugins, notifications, custom alerts,
    troubleshooting workbench, Log Assist; 4.10 dashboards/views/reports; 4.11
    super metrics; 4.12 Ops for Logs (alert queries, dashboards, content packs);
    4.13 Ops for Networks; 4.14 Fleet Management (lifecycle scale/upgrade, cert
    mgmt, password mgmt, VCF SSO/Identity & Access); 4.15 license mgmt; 4.16
    compliance benchmarks, config drift, Audit Users. Baseline: 2V0-17.25
    Obj 4.2/4.3 (coordinator-verified). Legacy: VCP-CO 2V0-32.24 (vROps 8.x +
    Log Insight + vRSLCM; guide last updated 8/1/2025) — not the target; Broadcom
    retired list (July 2025) shows VCP-CO 2023 retired, 2V0-32.24 status not
    stated. Product: Aria Operations 8.18 EoGS 2027-10-11, Broadcom recommends
    upgrading to VCF Operations 9.0 (KB 422643). 9.0 sizing (KB 397782): XS/S/M/
    L/XL nodes, all nodes same size, HA tolerates 1 node failure, CA tolerates 1
    fault-domain failure + 1 witness node (2 vCPU/8 GB), CP/UCP Small/Standard.
    Sources (primary, vendor): docs.broadcom.com/doc/VCAP-Operation-exam-guide;
    docs.broadcom.com/doc/vmw-certification-paths;
    docs.broadcom.com/doc/vmw-vcp-co-8-x-exam-guide;
    docs.broadcom.com/doc/vcp-co-certification-details;
    docs.broadcom.com/doc/vmware-retired-exams-certifications-and-badges;
    docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide;
    knowledge.broadcom.com/external/article/422643 (8.18 EoGS);
    knowledge.broadcom.com/external/article/397782 (9.0 sizing);
    knowledge.broadcom.com/external/article/413798 (service CLI);
    knowledge.broadcom.com/external/article/389225 (token acquire);
    developer.broadcom.com/xapis/vcf-operations-api/9.0/ (endpoint pages +
    api-security-schema)
    Target bar: VCAP-VCF Operations 3V0-22.25 (all 16 Section-4 objectives), with
    2V0-17.25 Obj 4.2/4.3 as the VCP-level floor; content must be VCF Operations 9.
  - Gap vs blueprint (pages mentioning each term, out of 38): Zero coverage: VCF
    Operations, VCF 9, Fleet Management, Unified Cloud Proxy, Automation Central,
    Log Assist, orphaned disk, chargeback/showback, currency, business intent,
    operational intent, buffer, custom profile, Business Applications, Management
    Pack Builder, compliance benchmark, troubleshooting workbench, witness, fault
    domain, VCF SSO/Identity & Access, Service Discovery, configuration drift,
    custom views (as a feature), vrops-status. Thin: what-if 1, rightsizing 1,
    telegraf 1, rate card 1, content pack 1, allocation 2, demand 2, cost driver 2,
    policy hierarchy 2, custom group 3, compliance 3, cloud proxy 3, license 3,
    super metric 4, reclaim 4, lifecycle 4, symptom 6. Moderate: management pack
    10, remote collector 10 (legacy term), collector group 5, dashboard 16,
    report 11, notification 8, outbound 9, certificate 15, password 12, vSAN 12.
    Ops for Logs/Networks overlap (4.12/4.13) -> sibling queue items.
    Phase B should: (1) reframe section as VCF Operations 9 (8.18 as legacy, EoGS
    2027-10-11) and fix all Applies-to lines; (2) purge vracli / vcops-cli.sh /
    vcops-admin content and rebuild CLI page on vrops-status + service commands
    + vcopsClusterManager.py, verified per KB; (3) remove/replace the 8 unlisted
    Suite API paths and verify the 9.0 auth header; (4) add pages for capacity
    models + reclamation + rightsizing, What-If (all 6 scenario types), cost/
    rate cards/chargeback, policies + hierarchy, business/operational intent,
    app monitoring (Service Discovery, Telegraf, Business Applications), MP
    install + MP Builder, alerts/symptoms/notifications/outbound + workbench +
    Log Assist, custom views/reports/dashboards, super metrics, Fleet Management
    (lifecycle, certs, passwords, VCF SSO, licensing), compliance benchmarks +
    config drift + Audit Users; (5) architecture: node sizes, HA vs CA + witness,
    cloud proxy/UCP + collector groups per KB 397782; (6) exam-style scenario
    labs mapped to 3V0-22.25 objective numbers.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered this item
    and the 9 others done alongside it, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/aria-operations-for-logs
  - Audit (2026-11-25): 27 pages, 5,351 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). Largest:
    operations/procedures.md 892, operations/health-checks.md 486,
    troubleshooting/diagnostics.md 473, deploy/index.md 446, troubleshooting/
    escalation.md 382, operations/cli-reference.md 370. "Applies to:" all 8.x:
    "Aria Logs 8.x" 10, "VMware Aria 8.x" 7, "Aria Operations for Logs 8.x" 7,
    3 variants 1 each. Versions cited: 8.14.0 (18x), 8.10.2 (13x), 8.14.x, 8.2-
    8.18; one "9.1" mention. Zero pages mention VCF Operations for Logs, VCF 9,
    Log Management (9.1), VMSP or Fleet Management. Presents 8.x as current; no
    note that 8.18 -> 9.0 is fresh-deploy only, nor 9.1 rebrand. release-notes.md
    is the template "Unverified version history" table; its 8.14 row "vRLI
    rebrand to Aria" (release-notes.md:28) is wrong: the build KB already lists
    8.12 as "VMware Aria Operations for Logs" (8.10.2 last vRLI build).
    Current product facts (Broadcom primary): last 8.x build 8.18.7 (05/27/2026,
    build 25423541) per KB 325701; TechDocs 8.18 nav also lists 8.18.8 release
    notes (not opened). VCF 9.0 = "VCF Operations for Logs 9.0.x"; 8.18.x has no
    in-place upgrade to 9.0, fresh deploy, both run in parallel, log data
    transfer supported up to 90 days (KB 402314). VCF 9.1: Aria Ops for Logs
    "rebranded as Log Management", "built-in, containerized core service" on VCF
    Management Services Platform, accessed via VCF Operations > Operate > Logs
    (KB 442141); 9.0.x appliance -> 9.1 leaves two appliances, agents/syslog
    must be repointed, custom content packs must be converted to management
    packs (KB 443492); content packs "deprecated in VCF Operations 9.1" (KB
    443089); 9.1 rejects non-TLS syslog by default, TLS on 1514 (KB 454002).
    Invented/wrong CLI and API (checked against Broadcom primary sources):
    - `li-admin status|cluster-info|restart|log-collection-status|storage|
      cluster|stats|disk`: operations/cli-reference.md:17-29,254-256;
      deploy/index.md:155-156,164-168,354-374. No Broadcom source found
      (li-admin is a Logpoint SIEM console user). Likewise `/usr/lib/loginsight/
      application/bin/loginsight-cli config` operations/health-checks.md:183 and
      `loginsight-ls.sh --support-bundle` troubleshooting/escalation.md:155,166
      (public API has /api/v2/appliance/vm-support-bundles instead).
    - REST paths absent from the developer.broadcom.com Log Insight API
      operation index (v1 + v2/latest): /api/v2/cluster/nodes (25 uses, e.g.
      deploy/index.md:200,390, troubleshooting/escalation.md:66,88,
      operations/backup-restore.md:17, operations/scripts.md:18,
      operations/health-checks.md:190; v2 "cluster" has only /cluster/vips);
      /api/v1/cluster/nodes troubleshooting/diagnostics.md:30,138;
      /api/v2/cluster/stats operations/scripts.md:24,
      troubleshooting/common-issues.md:17, troubleshooting/diagnostics.md:144;
      /api/v2/alerts* (alerts exist only under v1) operations/backup-restore.md:
      55,102, operations/scripts.md:30,66, troubleshooting/common-issues.md:135;
      /api/v2/archiver + /api/v2/agents/groups operations/backup-restore.md:
      61,64; /api/v2/health, /api/v2/system/info (in error-fix tips deploy/index.md:419,
      operations/backup-restore.md:115); /api/v1/agents, /api/v1/content/
      contentpackmetadata, /api/v1/system/info, /api/v1/system/storage
      operations/cli-reference.md:181-193,263; /api/v1/events/query
      operations/cli-reference.md:83. Fabricated ingest response
      {"status":"success","eventCount":1,...} operations/cli-reference.md:170.
      Confirmed real: /api/v2/sessions (POST username/password/provider ->
      sessionId, ttl), /api/v1|v2/version, /api/v1|v2/notification/channels,
      /api/v1/alerts, /api/v2/events, /api/v2/events/ingest/{agentId},
      /api/v2/log-forwarder, /api/v2/vrops, /api/v2/vsphere, roles/datasets,
      Swagger at https://<host>/rest-api (8.18+).
    - Auth: HTTP basic `curl -u admin:<pw>` used on ~55 lines across 9 pages
      (heaviest operations/health-checks.md, scripts.md, backup-restore.md);
      Broadcom docs describe POST /sessions -> Bearer sessionId only; basic auth
      not documented. cli-reference.md does use Bearer (correct pattern).
    - Ports: "VAMI at https://<fqdn>:9543" troubleshooting/escalation.md:52,67,
      143 is wrong - 9543 is CFAPI over SSL (9000 cleartext) per KB 431771.
      `https://<vip>:9000/api/v1/version` operations/procedures.md:439 mixes
      cleartext ingestion port with HTTPS API. 1514 called non-TLS / "reliable"
      / "structured syslog" security/encryption.md:42, security/hardening.md:85,
      troubleshooting/diagnostics.md:198 vs Broadcom: 1514 and 6514 = syslog
      over TLS. diagnostics.md:211-213 sample output shows the agent process
      listening on 9543/1514 server-side (invented). Correct: 514 UDP/TCP,
      6514 TLS, 9000/9543 CFAPI, liagent.ini path, proto=cfapi.
    - Agent: deploy/index.md:288-290 `.bin -- --ip --port --ssl=yes` and
      `/etc/init.d/vmware-log-insight-agent` not found in Broadcom docs; KB
      395921/425006 use `rpm -i`, /var/lib/loginsight-agent/liagent.ini
      (hostname=, proto=cfapi, port=9543, ssl=yes, central_config), and
      liagentd service (diagnostics.md:285-305 liagentd usage is OK).
      Agent log path /var/log/vmware/loginsight-agent/ (diagnostics.md:289)
      not verified.
    - Not verified (no primary source found either way): "Elasticsearch"
      index tier architecture/how-it-works.md:25, troubleshooting/
      escalation.md:332; keepalived for ILB operations/procedures.md:428,441,
      operations/health-checks.md:185; Cassandra nodetool steps
      troubleshooting/common-issues.md:45-82; port 16520 cluster comms
      common-issues.md:97 (only seen in a search snippet of Suite Lifecycle
      docs).
  - Cert research (2026-11-25): No dedicated Logs exam. Primary target is
    Advanced VMware Cloud Foundation 9 Operations (3V0-22.25) -> VCAP-VCF
    Operations; guide dated November 2026; 60 items, pass 300 scaled, 135 min;
    content based on VCF 9; only Section 4 testable (4.1-4.16), Section 5 "NO
    TESTABLE OBJECTIVES"; courses VCF Operations: Advanced Design / Advanced
    Configuration / Advanced Troubleshooting. Logs-relevant objectives:
    4.1 "scale a VCF Operations for logs deployment" (+ configure a new
    integration, RBAC); 4.9 "upload a VCF log bundle with Log Assist" (+ alerts,
    notifications, troubleshooting workbench); 4.12 Log Event Monitoring and
    Analysis: "configure Aria Operations for Logs for event monitoring", "create
    an log event alert query in VCF Operations for logs", "manage dashboards in
    VCF Operations for logs", "manage content packs in VCF Operations for logs";
    4.16 "monitor user logons with Audit Users" (log-adjacent). Baseline
    2V0-17.25 VCF 9.0 Administrator (Nov 2026 guide; 60 items, 300, 135 min)
    Obj 4.3: "identify the use case for VCF Network Operations and VCF
    Operations (Logs)", "monitor log events in VCF Operations"; its MQC list
    names VCF Operations for Logs as a component. Legacy: VCP-CO 2V0-32.24
    (guide last updated 8/1/2025; vRLI 8.8-era objectives 1.4, 2.6, 3.2-3.3,
    4.5-4.6, 4.9, 4.12, 6.1, 6.5, 7.16-7.21: agents, retention/archiving,
    notifications, auth, upgrades) - not in current certification-paths PDF;
    not the target. Overlap with sibling aria-operations: same 3V0-22.25 exam;
    4.12 and the Logs bullet of 4.1 belong here; 4.9 Log Assist and the VCF
    Operations-side "monitor log events"/Operate > Logs UI straddle both
    sections - Phase B should cross-link, not duplicate. Note the exam still
    says "Aria Operations for Logs" in 4.12 while the product is VCF Operations
    for Logs (9.0) / Log Management (9.1); "Content in this exam is based on
    VCF 9" (version 9.0 vs 9.1 not stated).
    Sources (primary, vendor): docs.broadcom.com/doc/VCAP-Operation-exam-guide;
    docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide;
    docs.broadcom.com/doc/vmw-certification-paths;
    docs.broadcom.com/doc/vmw-vcp-co-8-x-exam-guide; knowledge.broadcom.com KB
    325701, 402314, 442141, 443492, 443089, 454002, 431771, 426748, 384445,
    425006, 395921; techdocs.broadcom.com aria-operations-for-logs 8-18 REST
    API page; developer.broadcom.com/xapis/vrealize-log-insight-api (latest,
    2.0, 1.0 operation-index; v2 sessions POST).
    Target bar: 3V0-22.25 Obj 4.12 + Logs parts of 4.1/4.9 at VCAP scenario
    depth on VCF 9 (Ops for Logs 9.0 / Log Management 9.1), with 2V0-17.25 4.3.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage:
    VCF Operations for Logs / VCF 9 0, Management Services Platform/VMSP 0,
    Fleet Management 0, management pack (9.1 content-pack replacement) 0, Log
    Assist 0, Cloud Proxy log collection 0, Swagger /rest-api 0, 8.18->9.0
    fresh-deploy/parallel-run migration 0. Thin: Log Management 1 (generic),
    agent groups/central config 1, extracted fields 2, VCF Operations
    integration 3, vCenter integration 3, support/log bundle 3, Aria Suite
    Lifecycle 4, Interactive Analytics/Explore Logs 6, ILB/VIP 7, dashboard 8.
    Moderate: cluster scale-out/worker node 10, CFAPI 10, retention/partitions
    11, archiving 12, forwarding 12, TLS syslog ports 12, content pack 14,
    RBAC roles/datasets 16, alert 22. Phase B should: (1) re-baseline the
    section on VCF Operations for Logs 9.0 and Log Management 9.1 (VMSP,
    Operate > Logs UI, Fleet Management deploy/scale) with 8.18.x as legacy
    (8.18.7/8.18.8, fresh-deploy migration, 90-day data transfer); (2) delete
    li-admin / loginsight-cli / loginsight-ls.sh and every API path not in the
    developer.broadcom.com index; switch all curl examples to POST
    /api/v2/sessions + Bearer; fix VAMI:9543, :9000 HTTPS and 1514 TLS errors;
    replace agent .bin flags with rpm + liagent.ini/central config; (3) write
    4.12 scenario labs: configure event monitoring, build a log alert query,
    manage dashboards, manage content packs (and 9.1 content-pack -> management
    pack conversion); 4.1 scale-out (add nodes, ILB/VIP); 4.9 Log Assist log
    bundle upload; 2V0-17.25 4.3 use-case comparison (Logs vs Network Ops);
    (4) verify unconfirmed internals (Elasticsearch, keepalived, Cassandra,
    16520) against 9.x TechDocs before keeping any; (5) cross-link with
    aria-operations rather than duplicating Operate > Logs content.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/aria-operations-for-networks
  - Audit (2026-11-25): 27 pages, 6,406 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting) + index/release-notes.
    "Applies to:" on 27/27 pages, all 6.x/8.x: "Aria Networks 6.x" 9, "Aria
    Operations for Networks 6.x" 8, "VMware Aria 8.x" 7, three other 6.x variants.
    Version mentions are all 6.x (6.5, 6.12, 6.14.0). Zero pages say "VCF
    Operations for Networks" or "Network Operations". The only 9.x hit is a dig
    banner. Largest pages: operations/procedures.md 992, cli-reference.md 694,
    deploy/index.md 543, troubleshooting/common-issues.md 506.
    INVENTED or WRONG CLI/API (checked against the developer.broadcom.com 9.1.2
    operation index and Broadcom KBs):
    (a) Invented /api/ni paths, not in the vendor index:
      /api/ni/datasources (no hyphen; real is /data-sources/<type>) and
        .../{id}/sync: cli-reference.md:408,418,422,694; common-issues.md:141,344;
        procedures.md:53,111,271,324,504.
      /api/ni/health: diagnostics.md:23,110,478.
      /api/ni/info (bare): diagnostics.md:114.
      /api/ni/system/version (real is /info/version): install-upgrade.md:66,137.
      /api/ni/collectors (real is /infra/nodes): deploy/index.md:224;
        install-upgrade.md:145; health-checks.md:50,344; cli-reference.md:619.
      /api/ni/problems (real is /entities/problems): cli-reference.md:478;
        scripts.md:38,144.
      /api/ni/alerts and /alerts/{id}/acknowledge: cli-reference.md:628,633.
      /api/ni/applications/{id}/security-groups[/export]: cli-reference.md:562,567;
        procedures.md:517.
      /api/ni/compliance/check: procedures.md:698,749.
      /api/ni/micro-segmentation/recommendations (real is
        /micro-seg/recommended-rules): scripts.md:59.
      /api/ni/groups/applications/{id}/ip-addresses: scripts.md:109.
      /api/ni/data-sources/{endpoint} is fine as a pattern.
    (b) Auth bodies with no "domain" object. KB 313764 says "domain" is mandatory,
      with domain_type LOCAL for local users: cli-reference.md:365,377;
      backup-restore.md:14,50. Correct form: authentication.md:65,
      diagnostics.md:120, scripts.md:26. The "24 hours" token lifetime at
      cli-reference.md:22 is unsourced. The API returns an expiry, and one older
      doc said 5 h.
    (c) Appliance CLI is invented as a Linux/systemd model: ssh ubuntu@ + sudo
      systemctl vrni-platform/nginx/cassandra/kafka/elasticsearch/postgres,
      ni-collector or vrni-collector (inconsistent), /var/log/app.log,
      /var/log/proxy.log, /var/log/vrni-platform/platform.log,
      /home/ubuntu/support/pairing.sh. Locations: cli-reference.md:20,30-35,
      71-86,149-160; deploy/index.md:145-153,216-240,460-497;
      common-issues.md:234-309; escalation.md:100. Vendor model (KB 416016,
      390092): log in as consoleuser for the restricted CLI (show-version,
      show-service-status). The support user runs
      sudo /home/ubuntu/check-service-health.sh -p -d.
    (d) Unverified: the VAMI on :5480 (diagnostics.md:427; escalation.md:70,186)
      and a hard-coded "default password" for consoleuser (procedures.md:892).
      Remove the password in Phase B.
    (e) The search-query examples (health-checks.md:84-90,252-261;
      procedures.md:216,236,584,941; cli-reference.md:464,473) use plausible
      "flows where ..." grammar, but tokens like `time_range = "last 15
      minutes"`, `source = physical` and `collector = "..."` are not verified.
      POST /api/ni/search exists, but its body schema was not checked.
    (f) The data-source model is pre-VCF 9 throughout. It misses that 9.x deploys
      via Fleet Management, that vCenter/NSX sources are added in VCF Operations
      (Administration > Integrations > Network Operations > "Activate Network &
      Flow Collection"), that VDS IPFIX is pushed by OfN, and that NetFlow/sFlow
      needs a dedicated Physical Flow Collector appliance.
  - Cert research (2026-11-25): Naming: "VCF Operations for Networks" (formerly
    Aria Operations for Networks, before that vRNI; KB 325702). Builds: 9.0.0
    (17-Jun-25), 9.0.1, 9.0.2 (20-Jan-26), 9.1.0.0 (12-May-26), 9.1.0.0100,
    9.1.0.0200, 9.1.1.0 (03-Sep-26). The 6.x line continues with 6.14.1
    (Aug-25), 6.14.2 (Feb-26) and 6.14.3 (28-May-26). The API reference "latest"
    is 9.1.2, with 9.1.1/9.1/9.0 also listed. No VCF Operations for Networks
    VCAP exists. The topic is a minority slice of three VCF 9 exams:
    3V0-22.25 Advanced VCF 9 Operations (guide Nov 2026; 60 items, 135 min,
    pass 300): obj 4.1 "scale a VCF Operations for network deployment" and
    obj 4.13 "monitor VCF networks with VCF Operations for Networks" (the only
    bullet under 4.13). The other 4.x objectives are VCF Ops/Logs, not OfN.
    2V0-17.25 VCP-VCF Administrator: obj 4.3 "identify the use case for VCF
    Network Operations and VCF Operations (Logs)" and "monitor networks using
    VCF Network Operations". OfN is also listed as a product in the MQC.
    3V0-25.25 Advanced VCF 9 Networking (guide Nov 2026): obj 4.12 "identify
    the appropriate VCF tool/product to monitor a VMware NSX implementation"
    and obj 5.1 "...to troubleshoot an issue in NSX". These are tool-selection
    items where OfN is a likely answer, but OfN is not named.
    The cert-paths PDF (Oct 2026) lists VCAP VCF Operations and VCAP VCF
    Networking tracks with no OfN-specific exam.
    Sources (primary, vendor):
      https://docs.broadcom.com/doc/VCAP-Operation-exam-guide
      https://docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide
      https://docs.broadcom.com/doc/vcap-networking-exam-guide
      https://docs.broadcom.com/doc/vmw-certification-paths
      https://knowledge.broadcom.com/external/article/325702
      https://developer.broadcom.com/xapis/vcf-operations-for-networks-api/latest/operation-index/
      https://knowledge.broadcom.com/external/article/313764/using-the-apiniauthtoken-api-to-obtain-a.html
      https://knowledge.broadcom.com/external/article/416016/how-to-check-version-of-vcf-operations-f.html
      https://knowledge.broadcom.com/external/article/390092/unable-to-run-ssh-commands-against-appli.html
      https://knowledge.broadcom.com/external/article/407642/netflow-or-sflow-flow-exports-from-3rd-p.html
      https://knowledge.broadcom.com/external/article/406689/operations-for-networks-add-data-sources.html
      https://knowledge.broadcom.com/external/article/442616/vcf-operations-for-networks-does-not-sho.html
    Target bar: 3V0-22.25 obj 4.1 (scale OfN) + 4.13 (monitor networks), plus
    2V0-17.25 obj 4.3 OfN bullets and 3V0-25.25 obj 4.12/5.1 tool selection.
    Rebaseline the section on VCF Operations for Networks 9.1.x.
  - Gap vs blueprint (pages mentioning each term, out of 27):
    Zero coverage: "VCF Operations for Networks" 0, "Network Operations" 0,
    Fleet Management 0, "Activate Network & Flow Collection" 0, scaling or adding
    platform/collector nodes 0, Physical Flow Collector 0, sFlow 0,
    pinboards/custom dashboards 0, path/VM-to-VM path 0, search-based
    alerts/intents 0, show-version 0, show-service-status 0,
    check-service-health/support user 0, HCX 0, databus 0, traceflow 0.
    Thin: VCF 9.x 1 (a false hit), consoleuser 1 (with an invented password),
    VCF Operations adapter/integration 1, /settings/backup 1, Kubernetes 2,
    license 2, 6.14 3, application discovery 4, micro-segmentation 6.
    Well covered (but on the 6.x model): collector 20, IPFIX 15, search 15,
    NetFlow 13.
    Phase B should: rename to VCF Operations for Networks 9.x and keep a
    lineage note (vRNI > AON 6.14.x > VCF OfN 9). Rewrite deploy/scale for
    Fleet Management, platform cluster and collector scaling (3V0-22.25 4.1).
    Rewrite data sources for VCF Operations integration: vCenter/NSX via
    Integrations, OfN-managed VDS IPFIX, a dedicated Physical Flow Collector
    for NetFlow (2055) and sFlow (6343). Add a "monitor VCF networks" chapter:
    search/flows, dashboards/pinboards, path, application discovery,
    micro-seg, alerts/intents (4.13, 2V0-17.25 4.3). Replace all invented
    /api/ni paths with ones from the vendor operation index. Fix auth bodies
    to include domain. Replace the systemd/ubuntu CLI with the consoleuser and
    support-user model. Delete the default-password claim. Add a
    "which VCF tool monitors/troubleshoots NSX" comparison for 3V0-25.25
    4.12/5.1.
    Overlap: aria-operations (VCF Operations) owns the 4.1 Unified Cloud Proxy
    material, policies, dashboards and the Network Operations integration
    toggle. Only aria-operations/architecture/integrations.md mentions OfN, so
    cross-link it. The nsx section (nsx/learning-path/index.md is its only OfN
    mention) owns 3V0-25.25. This section should hold the OfN-side "tool
    selection" content and link to nsx, without duplicating NSX config.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/aria-suite-lifecycle
  - Audit (2026-11-25): 27 pages / 5,424 lines; subdirs architecture(5), deploy(1),
    learning-path(1), operations(8), security(5), troubleshooting(5) + index,
    release-notes. "Applies to:" 15x "Aria LCM 8.x", 8x "Aria Suite Lifecycle 8.x",
    2x "VMware Aria 8.x", 1x "8.x / 2403+", 1x "(vRSLCM) 8.x". Versions cited are
    8.0-8.16 (8.12.1 x7, 8.16 x6, 8.14.x); 8.18 appears only in the template
    release-notes table ("Unverified version history"); zero mentions of VCF 9,
    VCF Operations, fleet management, Identity Broker, SDDC Manager, Patch 2.
    Invented/wrong CLI+API (checked vs developer.broadcom.com 8.16 API reference
    and the 8.18 programming guide):
    - /lcm/lcmservice/api/v2/environments|requests (real: /lcm/lcops/api/v2/
      environments, /lcm/request/api/v2/requests): how-it-works.md:70-71,
      authentication.md:99-114, health-checks.md:158,163, backup-restore.md:
      123-166, common-issues.md:291,296, scripts.md:45,51,179-199
    - /lcm/authz/api/v2/login + token flow (real prefix is /lcm/authzn/; guide
      documents Basic "Authorization" header, no login endpoint): how-it-works.md
      :69, authentication.md:93,148, health-checks.md:50, backup-restore.md:117,
      common-issues.md:285, scripts.md:39,94,172
    - "x-xenon-auth-token" header (not in 8.18 guide): authentication.md:98,146,
      health-checks.md:54-162, encryption.md:55,189,194,233, backup-restore.md:
      122-133, common-issues.md:290,295, scripts.md:44-188
    - /lcm/api/v1/* and /lcm/apis/status, /lcm/health (real health API:
      /lcm/health/api/v2/status): diagnostics.md:25-562 (11 lines),
      authentication.md:124, health-checks.md:31, escalation.md:65,88,307
    - `vracli` (an Aria Automation appliance CLI, not in any LCM doc fetched):
      cli-reference.md (23 lines, whole page), backup-restore.md:208,241,
      common-issues.md:234,245
    - systemd units vmware-vrlcm/-db/-certmanager, lcm-vmon, vra-dsc-service,
      lcm-support.sh, /var/log/lcm/*: not verified (no primary source found) --
      diagnostics.md:23-560, escalation.md:68-394, common-issues.md:252-274,
      deploy/index.md:147-484, health-checks.md:36,260,298, cli-reference.md:191-234
    Locker paths /lcm/locker/api/v2/passwords|certificates|certificates/import
    ARE real (Locker controllers). Mock outputs with 2024 dates/fake UUIDs.
  - Cert research (2026-11-25): Product is end-of-line. KB 403188: "Aria Suite
    Lifecycle 8.x (VRSLCM) is now known as VMware Cloud Foundation Operations fleet
    management in VCF 9"; its EOGS is aligned with other Aria products. KB 456708:
    Aria 8.18.x + VMware Identity Manager 3.3.7 End of Service Oct 11, 2027 (ASL
    8.18 not listed by name -> Oct 11 2027 by alignment). KB 390634: ASL has no
    upgrade to 9.0; ASL 8.18 Patch 2 upgrades Aria Ops 8.14+ to VCF Ops 9.0 and
    deploys the "VCF Operations fleet management appliance"; vIDM 3.3.x has no
    in-place upgrade and stays managed by ASL 8.x; VCF Identity Broker (VIDB) is
    new in 9.0, installed after VCF Ops/SDDC Mgr/mgmt vCenter are 9.0. KB 433436:
    Patch 2 via Settings > Binary Mapping > Patch Binaries, Settings > System
    Patches. KB 440630: VCF 9.1 removes the standalone Fleet Management Appliance;
    replaced by "Fleet Lifecycle" and "SDDC Lifecycle" services in VCF Management
    Services; vRSLCM+vIDM keep working with VCF Automation 9.1 until Day-2 move to
    Identity Broker, then decommission. No current exam targets ASL 8.x; old
    VCP-CO 2V0-32.24 (vRSLCM obj 1.2, 2.4, 4.2, 4.4, 4.6, 4.8) is 8.x-era.
    2V0-17.25 (guide dated Nov 2026; 60 items, 135 min, 300) lists "VCF Fleet
    Management" and "VCF Identity Broker" as MQC components; obj 4.2 VCF: Manage:
    differentiate Fleet Management capabilities in VCF Operations; configure
    Identity Management + RBAC; license mgmt; certificate mgmt; Password Management;
    import an existing vCenter; manage VCF lifecycle. 3V0-22.25 (Nov 2026; 60 items,
    135 min, 300; MQC "competent in all aspects of Fleet Management incl. identity
    & access, certificates, passwords, configuration drifts, lifecycle, security"):
    obj 4.14 Complete Fleet Management activities in VCF Operations: scaling a VCF
    Fleet Management - Lifecycle; upgrade components of a VCF Fleet; SSL certs via
    Certificate Management; passwords via Password Management; VCF SSO via Identity
    and Access Management. 4.15 VCF licenses via License Management. 4.16 Compliance
    Benchmarks + VCF Operations Config Drift.
    Sources (primary, vendor): docs.broadcom.com/doc/vmware-cloud-foundation-
    administrator-exam-guide; docs.broadcom.com/doc/VCAP-Operation-exam-guide;
    docs.broadcom.com/doc/vmw-vcp-co-8-x-exam-guide; knowledge.broadcom.com/
    external/article/{403188,456708,422643,390634,433436,440630,394324,447950};
    developer.broadcom.com/xapis/vmware-aria-suite-lifecycle-rest-api/{latest,
    8.14/Authentication-Provider-Controller, 8.16/<Environment, Locker-Password,
    Locker-Certificates, Locker-License, Health, Request, Authentication-User,
    Settings, VMware-Aria-Suite-Lifecycle-Update>-Controller}; techdocs.broadcom
    .com/.../aria-suite-lifecycle/8-18/vmware-aria-suite-lifecycle-programming-
    guide-8-18.html
    Target bar: 2V0-17.25 obj 4.2 + 3V0-22.25 obj 4.14-4.16 (VCF Operations fleet
    management / 9.1 Fleet Lifecycle), with ASL 8.18 kept as legacy/migration path.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: fleet
    management, VCF 9/9.0, VCF Operations, Identity Broker/VIDB, VCF SSO, SDDC
    Manager, Patch 2/system patch, PSPACK/product support pack, Fleet Lifecycle/
    VCF Management Services, VCF-mode, /lcm/lcops (the real API prefix). Thin:
    licence 4, inventory sync 3, drift 2, day-2 1, globalenvironment 1, 8.18 1.
    Present but 8.x-only: vIDM 15, locker 20, certificate 26, password 18, RBAC/role
    15, import 15, binary mapping 10, snapshot 13, LCM Cloud Admin/admin@local 6.
    Phase B should: reframe section as legacy ASL 8.18 (EoS Oct 11 2027) + migration
    to VCF 9.0 fleet management appliance and 9.1 Fleet Lifecycle; add Patch 2
    upgrade flow, ASL->VCF Ops import/upgrade, vIDM->Identity Broker transition,
    certificate/password/license mgmt in VCF Operations, config drift, vCenter
    import; rewrite all API examples to Basic auth + /lcm/lcops, /lcm/request,
    /lcm/health/api/v2/status, /lcm/authzn; delete cli-reference.md vracli content
    and unverified systemd/log names unless a primary source is found; replace
    release-notes table with verified 8.18 Patch history.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/esxi
  - Audit (2026-11-25): 27 pages, 8,915 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). "Applies to:" 27/27 say
    vSphere/ESXi 7.x-8.x; 0 pages target ESX 9.x (one "9.0" hit is a temperature).
    Version mentions: 7.0 U1-U3n, 8.0 U1-U3, 8.0 U2c, 8.0.2; no 8.0 U3x patch level,
    no 9.0/9.1. operations/faq.md:20 calls "ESXi 8.0 Update 3" the current
    recommendation (stale: VCF 9.1.2.0 shipped 24 Nov 2026; 5.2.5 ships 8.0 U3m).
    release-notes.md is template-generated, "Not yet verified" (not evidence).
    Biggest pages: operations/procedures (1,103), cli-reference (1,090), deploy (679).
    CLI accuracy vs ESXCLI 8.0.2 reference (686 commands parsed):
    invalid esxcli commands -
      `system settings advanced get` (real: `advanced list -o`):
        security/authentication.md:104,329; security/hardening.md:128,129,352,375
      `network ntp get` architecture/design-standards.md:29 (real: system ntp get)
      `vswitch standard portgroup add` deploy/index.md:201 (missing `network`)
      `network ip interface get` deploy/index.md:262
      `cluster get` deploy/index.md:525 (real: vsan cluster get)
      `system ssh get` deploy/index.md:679; `system ssh status` scripts.md:149
      `vsan health summary get` cli-reference.md:626; `vsan storage stats get` :631;
      `vsan network ipconfig list` :642; `vsan debug network test` :643
      `system service restart` cli-reference.md:706, common-issues.md:664
      `sched group list` cli-reference.md:739
      `hardware sensor(s) list` cli-reference.md:878-881, health-checks.md:301
      `hardware health get` procedures.md:58,69,80
      `system secpolicy domain join|leave` procedures.md:704,727 (only list/set)
      `system snmp restart` procedures.md:773
      `system stats memory get` common-issues.md:377
      `system ntp status` common-issues.md:663 (real: ntp test / ntp stats get)
      `hardware cpu get` escalation.md:92
      `network firewall ruleset get` access-control.md:300-302
      `system module parameters get` authentication.md:152 (real: parameters list)
      `storage nmp path set` escalation.md:280 (only `nmp path list` exists)
    Other suspects (not verifiable from vendor ref): PowerCLI `Invoke-VMConsolidation`
    common-issues.md:555,575,587; `Connect-VMHost` common-issues.md:682;
    `Apply-DrsRecommendation` how-it-works.md:144 (Broadcom DRS category shows
    `Invoke-DrsRecommendation`); `esxcfg-auth` authentication.md:146,172;
    `vim-cmd vimsvc/content/licenseManager ...` authentication.md:390;
    `/UserVars/TpmBiosDeviceEnabled` + `/var/run/tpm/tpminfo.json` hardening.md:352,375
    (real TPM checks `hardware trustedboot get`, `system settings encryption get`
    are used on 0 pages); hardening.md:186 says Secure Boot cannot be enabled
    after install (unverified). localcli 0 pages; vsish 1.
  - Cert research (2026-11-25): Target 2V0-16.25 VMware vSphere Foundation 9.0
    Administrator -> VCP-VVF Administrator (guide dated Nov 2026): 60 items, 135 min,
    passing 300 scaled, Pearson VUE proctored. MQC names "vCenter Standard, ESX,
    vSphere Supervisor), vSAN, VCF Operations, VCF Operations for logs". Testable:
    S2 2.1 Virtualization Fundamentals; 2.2 VMware Compute Fundamentals (deploy/
    configure vCenter and ESX; configure vSphere Cluster; deploy/configure VMs;
    manage VM via vCenter; Day 2 ops in vCenter; Content Libraries; secure
    workloads/infra using encryption); 2.3 Storage (vSphere storage, vSAN ESA/OSA,
    deploy vSAN, storage policies, resilience, space efficiency); 2.4 Network
    (differentiate VVF networking components); 2.5 VKS/Supervisor. S4 4.1 Deploy
    and Configure (VVF components/deployment, Supervisor); 4.2 Manage (Identity/
    RBAC, licensing, certificates, lifecycle of VVF); 4.3 Operate (VCF Operations/
    for Logs, incl. security hardening & compliance); 4.4 Consume/Automate. S1, S3,
    S5 have no testable objectives. Overlap: 2V0-17.25 VCP-VCF Administrator
    (60 items/135 min/300) obj 2.2 has identical compute bullets ("VCF compute
    components (vCenter and ESX)"). No vSphere/ESX VCAP exists: 2026 cert-paths
    PDF lists VCAP only by domain (VKS, VCF Automation, Operations, Storage,
    Networking, AI Resilient Infrastructure "Coming Soon") and role (VCF Admin/
    Support/Architect); no 3V0 code is printed. Legacy 2V0-21.23 (vSphere 8.x
    Professional, VCP-DCV 2024; 70 items/135 min/300; guide last updated
    1/25/2024) is NOT on the retired-exams PDF (last updated July 2025; it lists
    2V0-21.20 and 3V0-21.21 retired 31 Jan 2024); current bookability not
    verified. Naming: Broadcom TechDocs "VMware ESX 9.1.0.0100 Release Notes"
    (build 25433460, 05 Jun 2026; "VMware vSphere Hypervisor (ESX)", file names
    still "ESXi"); KB 379388 body uses "ESX". Versions: VCF 9.0 (17 Jun 2025),
    9.0.1.0, 9.0.2.0 (20 Jan 2026), 9.1.0 (12 May 2026), 9.1.1 (03 Sep 2026),
    9.1.2.0 (24 Nov 2026); 9.x version format Major.Minor.Maint.EEHH.Build (KB
    395110). ESXi 8.0 U3m build 25926933 in VCF 5.2.5 (19 Nov 2026). vSphere 8.0
    End of General Support 11 Oct 2027 (KB 459135). vLCM baselines (VUM) in 9.0:
    patching 9.x hosts via VUM blocked, ISO import/upgrade blocked, no new VUM
    clusters, no Rollup bulletins; 8.x hosts may still use VUM (KB 379388). Free
    ESX not offered in 9.0; free up to 8.0U3 (vSphere 9 FAQ).
    Sources (primary, vendor):
    https://docs.broadcom.com/doc/vmware-vsphere-foundation-administrator-exam-guide
    https://docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide
    https://docs.broadcom.com/doc/vmw-certification-paths
    https://docs.broadcom.com/doc/vmware-retired-exams-certifications-and-badges
    https://docs.broadcom.com/doc/vmw-vcp-dcv-8-exam-guide
    https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/release-notes/patch-releases-9-1-0-x/vsphere/esx/esx-9-1-0-0100-release-notes.html
    https://knowledge.broadcom.com/external/article/395110
    https://knowledge.broadcom.com/external/article/314608/correlating-vmware-cloud-foundation-vers.html
    https://knowledge.broadcom.com/external/article/459135/end-of-general-support-for-vsphere-80.html
    https://knowledge.broadcom.com/external/article/379388
    https://www.vmware.com/docs/vsphere9-faq
    https://developer.broadcom.com/xapis/esxcli-command-reference/8.0.2/namespace/
    esxcli_{system,network,hardware,vsan,storage,software,iscsi,vm,sched}.html
    Target bar: VCP-VVF Administrator 2V0-16.25 obj 2.2-2.4 + 4.2 (ESX host
    deploy/config, cluster, VM, storage, networking, encryption, RBAC, certs,
    lifecycle), cross-mapped to 2V0-17.25 obj 2.2; written for ESX 9.x with 8.0 U3
    deltas.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: ESX
    9.x/VCF 9 (1, false hit), content library (0), vSphere Configuration
    Profiles (0), Supervisor/VKS (0), vSAN ESA (0), storage policy/SPBM (0),
    vVols (0), memory tiering (0), execInstalledOnly (0), esxcli software
    component/baseimage (0), trustedboot/system settings encryption (0), localcli
    (0). Thin: vLCM image-based (2), Key Provider/KMS/NKP (1), vSphere HA (2),
    resource pools (2), Fault Tolerance (1), Proactive HA (1), Quick Boot (1),
    Auto Deploy (3), kickstart (1), VDS (4), DPU (1), vTPM (3), license (3),
    VCF Operations (2), encryption (4). Covered: esxcli (18), SSH/ESXi Shell (18),
    vMotion (16), syslog (16), VMkernel (15), baseline (12), VMFS (12), iSCSI
    (11), DCUI (11), host profiles (10), vLCM (10), DRS (10), lockdown (8),
    Secure Boot/TPM (5). Phase B should: retarget "Applies to" to ESX 9.x with
    8.0 U3 deltas and adopt the ESX name; fix the ~25 invalid esxcli lines above
    and verify PowerCLI/vim-cmd/TPM claims; rewrite lifecycle around vLCM images
    (baselines blocked for 9.x hosts) incl. `esxcli software component/
    baseimage`; add vSphere Configuration Profiles vs host profiles, content
    libraries, VM/host encryption + Native Key Provider + trustedboot, cluster
    HA/DRS/resource pools, VDS vs VSS, vSphere storage + SPBM, RBAC/certificates,
    and an objective-mapped 2V0-16.25/2V0-17.25 2.2 study page.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/horizon
  - Audit (2026-11-25): 27 pages / 5,052 lines; subdirs architecture, deploy,
    learning-path, operations, security, troubleshooting (+ index, release-notes).
    "Applies to:" 27/27 = generic Horizon 8.x (20 "Horizon 8.x", 5 "VMware Horizon
    8.x", 1 "8.x (2111+)", 1 "8 (2111+) / 2312+"). Newest release named anywhere is
    2312 (2406 only appears in a VMDK filename); zero mentions of 2503/2506/2512/2603
    (current ESB)/2606/2609 (current). "VMware Horizon" on 21/27 pages; "Omnissa" on
    1/27 (ports.md:123, a license-check row). Stale VMware/Broadcom pointers:
    escalation.md:8,13,148,176,204 send Horizon cases to Broadcom support (Horizon
    support is Omnissa now); diagnostics.md:38 mysupport.vmware.com;
    install-upgrade.md:123 + design-standards.md:150 interopmatrix.vmware.com. Every
    install path and log path uses the old VMware layout (C:\Program Files\VMware\
    VMware View\Server\tools\bin, C:\ProgramData\VMware\VDM\logs:
    diagnostics.md:125,148,240-241,358,374-377; escalation.md:101,241;
    procedures.md:560; integrations.md:117). Omnissa docs for 2609 give
    C:\Program Files\Omnissa\Horizon\Server\tools\bin and
    \ProgramData\Omnissa\Horizon\logs. release-notes.md is the template table
    ("Unverified version history"), it stops at 2312, and its dates are invented.
    CLI/API accuracy (checked against Omnissa 2609 docs, the Horizon REST swagger,
    the Omnissa.Horizon.Helper cmdlet index and the UAG REST swagger):
    - vdmadmin: the real options are -A (agent logging/IP override) -F -H -I -L
      (assign or remove a dedicated machine) -M -N -O -P -Q -R -S -T -U -V -X.
      INVENTED or misused: cli-reference.md:25,28,31 (-L -pools/-desktops), :34,37
      (-D does not exist), :44,47,50 (-entitlement), :57,60 (-assignments/-release),
      :63 (-N is domain filters, not unlock), :70,73,76,79 (-L -servers/-events);
      deploy/index.md:144,275,356,392 + learning-path:82 (vdmadmin -A -d <domain> as
      an "ADAM replication" check or log bundle); diagnostics.md:31,244,248,252,256
      (-L/-A/-S/-M "-list"); escalation.md:241.
    - vdmexport (-f -v -c -k -g) is used correctly. vdmimport has only -f -i -d -p
      -g, so -v and -u are INVENTED (backup-restore.md:222,225; cli-reference.md:110,
      113). Omnissa states that encrypted LDIF must be decrypted first with
      vdmimport -d -p.
    - PowerShell: the helper module is now Omnissa.Horizon.Helper. Horizon PowerCLI
      ships as a download zip per release ("horizon4powercli_2512" etc.), not from
      PSGallery, and is View-API based with View API deprecation announced (KB
      6000139). "Install-Module VMware.Hv.Helper" (cli-reference.md:230-231) is
      wrong, and health-checks.md:59 still uses the VMware.Hv.Helper name.
      Cmdlets that are not in the Omnissa.Horizon.Helper index: Get-HVDesktop
      (common-issues.md:111,114,133; scripts.md:54,77,164; health-checks.md:228,235;
      backup-restore.md:85), Get-HVSession (cli-reference.md:295-318), Get-HVFarmHealth
      (procedures.md:55), Get-HVConnectionServer (procedures.md:246). Real ones are
      Get-HVMachine, Get-HVLocalSession/GlobalSession, Get-HVHealth and
      Get-HVFarmSummary. Connect-AppVolumesServer (procedures.md:357) has no Omnissa
      source; App Volumes is REST-only on developer.omnissa.com.
    - Horizon REST (2609 spec, base /rest, 797 paths): /login,
      /monitor/connection-servers, /inventory/v1/desktop-pools|sessions|farms|
      machines and /inventory/v1/sessions/action/logoff all exist. INVENTED:
      /monitor/v2/sessions (diagnostics.md:294),
      /inventory/v1/sessions/{id}/action/logoff (cli-reference.md:373),
      desktop-pools/{id}/action/rebalance (:387) and .../action/refresh (:400). The
      real pool actions are schedule-push-image, apply-image, add-/remove-machines,
      etc. desktop-pools now runs to /inventory/v14.
    - UAG: the published REST spec (32 paths) has /v1/monitor/stats,
      /v1/monitor/support-archive and /v1/config/certs/ssl/{entity}. Not in the spec:
      /rest/healthcheck (diagnostics.md:26,174,391), /rest/v1/monitor/health
      (health-checks.md:84), /rest/v1/monitor/service/horizon (deploy/index.md:369),
      /rest/v1/config/logs/collect (diagnostics.md:191). PUT /rest/v1/config/certs/ssl
      is missing {entity} (encryption.md:27). The whole "hzedge" UAG CLI
      (cli-reference.md:118-198) and the systemctl uag/vmware-uag/vmware-uag-admin
      units (health-checks.md:143; cli-reference.md:220; hardening.md:63) look
      invented. "systemctl status vmware-appvolumes-ma..." (health-checks.md:165) is
      wrong because App Volumes Manager runs on Windows. The monitor/stats JSON
      sample (cli-reference.md:213) is fabricated output.
    - Ports (Omnissa 2609 "TCP and UDP Ports for Clients and Agents"): client to
      UAG/CS is 443 TCP(+UDP), 8443 TCP+UDP Blast through BSG, 4172 PCoIP. UAG/CS or
      a direct client to the agent is 22443 TCP+UDP Blast, 4172, 32111 USB and 9427.
      The agent connects to the CS on 4001/4002 JMS. KB WRONG: ports.md:36-37 (swaps
      8443 "fallback" and 22443 "primary" client to UAG); ports.md:39-40 (9427/32111
      client to UAG, which are tunnelled over 443); ports.md:49-50 (UAG to CS 8443/4001
      "JMS"); ports.md:63 (client to CS 8443 "JMS SSL"); ports.md:75-76 (JMS direction
      is agent to CS); known-issues.md:52 (22443 client to UAG); known-issues.md:79
      (JMS 4001/4002 "between Connection Servers"); procedures.md:294 (UAG to CS
      22443, should be UAG to agent); procedures.md:643 (32111 is not a CPA port);
      design-standards.md:62,67 (client/UAG to desktop on 8443, should be 22443);
      how-it-works.md:105 (22443 is "alternative via UAG"). Correct: integrations.md:105
      (Enrollment Server TCP 32111).
    - lmvutil (CPA) is never mentioned; Cloud Pod Architecture appears on 3/27 pages.
  - Cert research (2026-11-25): EUC certs are now Omnissa's own program, with exams
    at Pearson VUE, registration and credentials in Clarus, $250 USD per exam, and
    every credential valid 2 years. Tracks: OCA-H (administrator), OCE-H (engineer;
    launched 2025-12-10), OCDE-H (design; "coming soon"), OCPE (expert). OCAP and
    Specialist legacy exams are retired, and unexpired credentials still count.
    Mandatory training prerequisites were removed 2025-08-29.
    TARGET = Omnissa Horizon Administrator - 2025, exam 1H0_25, giving OCA-H: 65 items,
    scaled pass 274, 90-minute appointment, proctored by Pearson VUE (online or test
    centre). Minimum candidate: 18 months IT + 6 months Horizon. Item types: MC,
    multi-select, build-list, matching, drag-drop, point-and-click, hot-area. The
    guide (Oct 2026) publishes NO section weights. Sections: 1 Infrastructure
    Planning & Mgmt (install/config CS; Horizon Clients on Win/Mac/iOS/Android).
    2 Desktop/app/profile mgmt (golden images Win desktop/server/Linux; agent
    settings; OSOT; DEM agent; GPU-ready image; persistent/non-persistent pools; 3D;
    entitlements; RDSH farms, automated farms, app pools, load balancing,
    maintenance schedules; App Volumes packages via CLI and traditional, classic vs
    on-demand delivery, lifecycle, assignments, writable volumes; DEM UEM/computer
    environment + Smart Policies, folder redirection, Sync tool / Application
    Profiler / Helpdesk Support Tool; Horizon GPOs, OUs, service accounts).
    3 Monitoring & Optimization (infra/session perf; codecs BlastCodec/H.264/adaptive
    JPG-PNG; disable UDP behind SSL VPN; OSOT templates). 4 Troubleshooting
    (connection failures and event logs; provisioning/unreachable agents; log bundles
    via console and .bat; authN at UAG/CS/service account; Blast network issues;
    profile corruption, Helpdesk Tool; RTT/loss/latency; refresh/restart/recover/
    reset; DEM debug logs; App Volumes agent/console logs; Omnissa Access reports).
    5 Security & Compliance (console session timeouts, global/farm/app settings).
    6 Automation & Integration (Omnissa Access: purpose, AD group sync). Aligned
    courses: Horizon Administration and Operations; App Volumes and DEM.
    Next level: OCE-H = Horizon Engineer - 2025, exam 2H0_25: 65 items, pass 285,
    135 min, 7 sections (adds Scale & Recovery); minimum 5 years IT + 12 months
    Horizon, with OCA knowledge assumed.
    Old VMware exams: Broadcom's retired list shows 2V0-51.21 (Horizon 8.x) retired
    2023-07-31, 2V0-51.19 retired 2022-02-28, and VCP-DTM/VCAP-DTM 2023 badges
    retired. 2V0-51.23 / VCP-DTM 2024 is not on the Broadcom list because EUC moved
    to Omnissa; its fate is covered only by Omnissa's "OCAP/Specialist retired" FAQ
    (exact mapping not verified, since Tech Zone returned 403).
    Product status: Horizon 8 2609 (22 OCT 2026, server 8.20.0) is current; 2606
    (24 AUG 2026, 8.19.0); 2603 (14 APR 2026, 8.18.0) is the ESB that 2606/2609 agents
    pair with; 2512 (16 DEC 2025, 8.17.0). All docs now live at docs.omnissa.com /
    developer.omnissa.com.
    Sources (primary, vendor): https://www.omnissa.com/learning/ ;
    https://www.omnissa.com/oca-horizon-exam-guide/ ;
    https://static.omnissa.com/sites/default/files/OCA_Horizon_Exam_Guide_Oct_2026.pdf ;
    https://www.omnissa.com/oce-horizon-exam-guide/ ;
    https://static.omnissa.com/sites/default/files/OCE_Horizon_Exam_Guide.pdf ;
    https://docs.broadcom.com/doc/vmware-retired-exams-certifications-and-badges ;
    https://docs.omnissa.com/horizon8-rn-V{2512,2603,2606,2609}/Horizon8-ReleaseNotes ;
    https://docs.omnissa.com/Horizon-Administration-V2609/{vdmadminCommandOptions,
    vdmadminCommandUsage,ExportLDAPConfigurationData,ImportLDAPConfigurationData,
    RestoringHorizonConnectionServerConfigurationData} ;
    https://docs.omnissa.com/Horizon-Security-V2609/{Horizon8TCPandUDPPorts,
    TCPandUDPPortsforClientsandAgents,Horizon8TrueSSOPorts,Horizon8LogFiles} ;
    https://developer.omnissa.com/horizon-apis ; .../horizon-server/versions/2609/
    (+ rest-api-swagger-docs.json) ; https://developer.omnissa.com/horizon-powercli/
    download/ ; .../horizon-powercli/connect-hvserver/ ;
    https://developer.omnissa.com/uag-rest-apis/api-reference/ (+ rest-api-swagger.json)
    Provenance note (coordinator, 2026-11-25): 1H0_25/2H0_25 details come from the
    Omnissa exam-guide PDFs, which redirect unless a Referer header is sent; the
    research agent sent one. Coordinator re-checked only the public HTML learning
    page ($250 USD, legacy OCAP/Specialist exams retired). Re-confirm format from
    the exam-guide page in a browser before Phase B relies on it.
    Target bar: pass 1H0_25 (OCA-H): administer Horizon 8 2603 ESB/2609 end to end
    (CS, pools, RDSH, App Volumes, DEM, OSOT, UAG), plus the troubleshooting blueprint.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: App
    Volumes on-demand vs classic delivery 0; DEM folder redirection 0; DEM
    Sync tool / Application Profiler / Helpdesk Support Tool 0; Omnissa as vendor
    ~0 (1). Thin: Linux desktops/golden image 1; OSOT 1; DEM Smart Policies 1;
    Horizon Help Desk Tool 1; Horizon Cloud/Edge/Universal Broker 1; log bundle/
    DCT/support.bat 2; codecs (BlastCodec/H.264/JPG-PNG) 2; Cloud Pod Architecture 3;
    vGPU/3D 3; Omnissa/WS1 Access 4; True SSO 4; App Volumes packages 4; published
    apps 7; GPO/ADMX 7; golden image 8; writable volumes 8; Horizon Client
    platforms 8; session timeouts/global settings 8. Strong: Connection Server 25,
    UAG 23, Blast 22, App Volumes 17, entitlements 17, PCoIP 17, instant clones 15,
    DEM 14. Phase B should: (1) rebrand to Omnissa Horizon 8 and set Applies-to to
    2603 ESB / 2609, swapping in the Omnissa install/log paths, support links and
    the docs.omnissa.com/developer.omnissa.com links; (2) rewrite cli-reference.md:
    vdmadmin from the real -A..-X option table, vdmimport -d/-p/-i/-g, PowerCLI zip
    install + Omnissa.Horizon.Helper cmdlets only, REST paths from the 2609 swagger,
    delete hzedge and the fake UAG endpoints and outputs; (3) rebuild ports.md and
    design-standards/how-it-works/known-issues/procedures from the Omnissa port
    tables (8443 client to BSG, 22443 to agent, 4001/4002 agent to CS); (4) add
    pages for App Volumes packaging/lifecycle/on-demand + writable volumes, DEM
    (Smart Policies, folder redirection, Sync tool/AppProfiler/Helpdesk), OSOT, Linux
    and RDSH golden images, Blast codecs/UDP tuning, log bundles/DCT, Help Desk
    Tool, Omnissa Access sync, and console timeouts; (5) add an OCA-H blueprint map
    page (OCE-H as stretch) and replace the template release-notes table with the
    verified 2512-2609 rows.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/nsx
  - Audit (2026-11-25): 27 pages, 12,056 lines; subdirs architecture/ deploy/
    learning-path/ operations/ security/ troubleshooting/ (+ index.md,
    release-notes.md). Largest pages: operations/procedures.md 2,730 lines,
    operations/cli-reference.md 1,955. "Applies to:" on all 27 pages, all NSX-T 3.x
    and 4.x variants: 11 "VMware NSX-T 3.x / 4.x", 8 "NSX-T 3.x / NSX 4.x",
    6 "NSX-T 3.x · NSX 4.x", 1 "NSX 4.x", 1 "NSX 3.x / 4.x". Version mentions:
    NSX-T 3.x 37, NSX 4.x 26, NSX 3.x 4, 4.1.x 2, 4.0 2, 4.2.x 1. NSX 9 and VCF 9
    appear on 0 pages. The current release is NSX 9.1.2.0 (2026-11-24, build
    25929667) and the 4.x line is at 4.2.5 (2026-11-19). The KB stops at 4.1/4.2,
    so it is stale.
    faq.md:20 says "NSX 4.1.x or 4.2.x is the current recommendation", which is
    stale. design-standards.md:177 has a 4.2.x / ESXi 7.0 U3 / VCF 5.1 row that
    is not verified.
    release-notes.md:24-28 is the "Unverified version history" template, and
    every row is wrong. 4.1.2 says 2024-Q2 but shipped 2023-10-17. 4.1.1 says
    2023-Q4 but shipped 2023-08-15. 4.0.1 is not a release (4.0.1.1 shipped
    2022-10-13). 3.2.3 says 2022-Q3 but shipped 2023-05-09. 3.2.1 says 2022-Q1
    but shipped 2022-05-17. The table also has no 4.2.x or 9.x rows.
    INVENTED API: 239 /api/v1 or /policy/api/v1 path mentions were checked
    against Broadcom's swagger specs (Manager 9.1.0.0 and 4.2.3.0.0, Policy
    9.1.0.0). 22 distinct paths (37 mentions) are in neither spec:
    - security/authentication.md:30,88,160,215,226,297,73 has /aaa/session,
      /aaa/identity-sources, /aaa/ldap/search and /aaa/principal-identities.
      The real paths are policy /aaa/ldap-identity-sources[/{id}/search] and
      /trust-management/principal-identities.
    - security/access-control.md:129,175,179 has /api/v1/projects (real: policy
      /orgs/{org}/projects) and /aaa/principal-identities.
    - architecture/integrations.md:160,167 has /aaa/vidm/status (real:
      /node/aaa/providers/vidm/status).
    - security/encryption.md:187 has /api/v1/certificates.
    - /api/v1/fabric/nodes appears at authentication.md:30 and
      procedures.md:2180,2303,2448,2476,2530 (+1).
    - /node/support-bundles[/status|/download] appears at
      troubleshooting/escalation.md:217,222,226,250 and diagnostics.md:41,644,723.
    - procedures.md:1605,1633 has /administration/support-bundles/status and
      /download. The real call is /administration/support-bundles?action=collect.
    - /node/backups/create appears at cli-reference.md:178 and
      design-standards.md:213.
    - /pools/ip-pools/{id}/ip-allocations appears at common-issues.md:285 and
      how-it-works.md:342.
    - /api/v1/status appears at health-checks.md:255.
    - /api/v1/schema/* appears at authentication.md:73 and procedures.md:1953.
    - procedures.md:2118 has /transport-zones/{id}/transport-zone-profiles.
    - procedures.md:235,245 has policy /tier-1s/{id}/route-advertisement. Route
      advertisement is a Tier1 field (route_advertisement_types), not a
      sub-path.
    REMOVED IN 9.x: 14 more Manager API paths exist in 4.2.3 but are gone from
    the 9.1 spec (about 23 mentions):
    - /logical-routers: escalation.md:409, procedures.md:2206,
      scripts.md:323,327
    - /logical-ports: procedures.md:160,941
    - /loadbalancer/*: procedures.md:1819-1949
    - /vpn/ipsec/*: procedures.md:1970-2035
    - /traceflows: diagnostics.md:555,559, procedures.md:902,
      cli-reference.md:1504 (policy /infra/traceflows replaces it)
    INVENTED CLI: 271 get/set/del lines were checked against the NSX CLI Guide
    all-commands lists (9.1.0 and 4.2.3, about 1,560-1,730 commands each). 165
    lines match. 59 distinct forms (106 lines) are in neither guide:
    - get tunnel status / get tunnel endpoints: common-issues.md:70,73,76,
      diagnostics.md:219,220,654, cli-reference.md:311,317,586,592,635,
      how-it-works.md:100
    - get transport-nodes / get transport-node-status / get transport-node <id>:
      deploy/index.md:355,356,476, diagnostics.md:214,215,653,
      install-upgrade.md:33, cli-reference.md:208
    - get corfu-cluster status: common-issues.md:216, escalation.md:385,
      diagnostics.md:119, cli-reference.md:1755
    - set edge-cluster failover: hardening.md:72, procedures.md:384,
      cli-reference.md:974, how-it-works.md:181
    - set firewall rule N source-ip ... action allow: access-control.md:135-141.
      This does not exist; DFW rules are set through the policy API or UI.
    - set/get/del service syslog exporter(s): authentication.md:349,
      integrations.md:297,300,303, encryption.md:227,230,
      cli-reference.md:147-153. The real command is set/del logging-server ...
      proto ... level.
    - set service ntp server and get ntp servers: cli-reference.md:91,94 (real:
      set ntp-server)
    - get node cpu-usage / get node memory: common-issues.md:334,
      diagnostics.md:459,460, cli-reference.md:1025-1027
    - get nat rules / translations / rule stats: common-issues.md:340,
      cli-reference.md:1285-1341
    - get vpn ipsec|l2vpn session list: how-it-works.md:421,424 (real: get
      ipsecvpn ...)
    - other forms: get backup status|history, set backup schedule,
      get service manager backup, get ip-pool(s), get logs,
      get log manager follow, get certificates, get trust-objects,
      get clusters, get firewall stats, get dfw stats, get traceflows,
      get logical-port(s), get service dataplane stats,
      get interface X counters, set service load-balancer stop
      (cli-reference.md:18,175,525-534,912,1132-1135,1438,1500,1584-1587,
      1826-1828,1862-1864,1899-1902; hardening.md:42; diagnostics.md:451)
    The edge "get logical-router(s)", "get bgp neighbor summary" and
    "get route [detail]" are real. vsipioctl and summarize-dvfilter
    (deploy/index.md:671,674; hardening.md:156) and net-vdl2
    (learning-path/index.md:97) are ESXi shell tools, not NSX CLI, and are not
    verified. nsxdp-cli is not used in the KB.
  - Cert research (2026-11-25): The Broadcom 2026 cert-paths PDF lists VCAP VCF
    Networking as a domain-based VCAP. Its courses are VCF Networking: Advanced
    Design, Advanced Configuration and Advanced Troubleshooting [V9.0]. There is
    no VCP-level networking exam on the VCF 9 track; networking at VCP level is
    obj 2.4 / 4.1 of VCF 9.0 Administrator 2V0-17.25 (coordinator-verified).
    Exam 3V0-25.25 "Advanced VMware Cloud Foundation 9 Networking", VCAP-VCF
    Networking; guide dated November 2026. Format: 60 items, pass 300 scaled,
    135 min, Pearson VUE, based on VCF 9. Sections 1-2 have no testable
    objectives. Broadcom publishes NO per-objective or per-section weights.
    - Sec 3 Plan and Design:
      - 3.2 NSX architecture and components
      - 3.3 connectivity design (centralized vs distributed)
      - 3.4 multisite design in VCF
      - 3.5 NSX Fleet design considerations
      - 3.6 optimization and acceleration
      - (there is no 3.1)
    - Sec 4 Deploy, Configure, and Operate:
      - 4.1 Federation deploy in VCF
      - 4.2 configure NSX components
      - 4.3 Edge Cluster
      - 4.4 Tier-0
      - 4.5 Segment
      - 4.6 Tier-1
      - 4.7 VPC deploy and manage
      - 4.8 stateful services
      - 4.9 Projects and tenancy
      - 4.10 advanced integrations
      - 4.11 ops (syslog, backup and restore)
      - 4.12 VCF monitoring tool for NSX
    - Sec 5 Troubleshoot and Optimize:
      - 5.1 VCF troubleshooting tool
      - 5.2 infrastructure issues
      - 5.3 connectivity and routing
      - 5.4 ECMP and HA (simulations)
      - 5.5 logical routing packet walk (simulations)
    The MQC can design, install, configure, manage and troubleshoot gateways,
    segments, VPCs, routing, services and load balancing through UI, CLI and
    API, with 1-2 years of NSX and 2 years of enterprise networking.
    Legacy: NSX 4.x Professional V2, 2V0-41.24 (VCP-NV 2024); guide last updated
    2024-02-23. Format: 55 items, pass 300, 135 min. Sec 2 objectives 2.1-2.24
    (to DPU acceleration), Sec 4 objectives 4.1-4.13, Sec 5 objectives 5.1-5.3,
    no weights. It is not on the retired list (that list was last updated July
    2025, and 2V0-41.24 is absent). Its live status is not verified.
    Sources (primary, vendor): docs.broadcom.com/doc/vmw-certification-paths ;
    docs.broadcom.com/doc/vcap-networking-exam-guide ;
    docs.broadcom.com/doc/vmware-vcp-nv-exam-guide ;
    docs.broadcom.com/doc/vmware-retired-exams-certifications-and-badges ;
    knowledge.broadcom.com/external/article/317797 (NSX builds) ;
    knowledge.broadcom.com/external/article/410435 (unified VCF versioning) ;
    developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/x-references/
    and 4.2.3/x-references/ (nsx_api.json 9.1.0.0 and 4.2.3.0.0,
    nsx_policy_api.json 9.1.0.0) ;
    developer.broadcom.com/xapis/nsx-cli-guide/{9.1.0,9.0.2,4.2.3}/all_all_commands.html
    Target bar: VCAP-VCF Networking 3V0-25.25 (NSX 9.x in VCF 9: design, deploy
    and troubleshoot, including VPC, Projects, Federation and packet walk), with
    2V0-41.24 objectives as the fundamentals floor.
  - Gap vs blueprint (pages mentioning each term, out of 27):
    - Zero coverage:
      - VPC 0, Transit Gateway 0
      - VCF Networking / NSX 9 / VCF 9 0
      - segment profiles 0
      - stateful A/A 0, NAT64 0, reflexive NAT 0, DHCP relay 0, bridging 0
      - DPU/EDP acceleration 0
      - port mirroring / IPFIX 0
      - vDefend 0
      - VCF Installer / SDDC Manager 0
    - Thin:
      - Projects/multi-tenancy 1, Global Manager 1, Federation 2
      - OSPF 2, EVPN 2, packet walk/datapath 2, ECMP 4
      - DNS forwarder 1, L2 VPN 1, IPSec 4
      - Ops-for-networks 1, uplink profile 3
      - Policy vs Manager API 5, load balancer 6, VRF 6
    - OK:
      - DFW 22, BGP 18, Tier-0 17, Manager cluster 16, backup 16, TEP 15,
        segment 15, edge cluster 14, Tier-1 12, Geneve 12, BFD 10, syslog 9,
        traceflow 8, transport zone 7
    - Phase B should:
      - Rebase "Applies to:" on NSX 9.x in VCF 9 (keep 4.2.x as the VCF 5.x
        line).
      - Replace release-notes.md with the KB 317797 table.
      - Rewrite the CLI pages against the 9.1 NSX CLI Guide, removing the 59
        invented forms.
      - Move every API example to the Policy API, verified against the 9.1
        swagger: drop the 22 invented paths and the 14 removed Manager paths.
      - Add pages for VPC / Transit Gateway / Projects, Federation in VCF, NSX
        Fleet design, centralized vs distributed connectivity, stateful
        services (stateful A/A, NAT64, reflexive NAT), Edge-cluster and
        T0/T1 creation via VCF.
      - Add packet-walk and ECMP/HA failover scenarios (simulation items).
      - Add a page on VCF Operations (and Ops for networks) for monitoring and
        troubleshooting.
      - Add a page on DPU/EDP acceleration.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/powercli
  - Audit (2026-11-25): 26 pages, 4,361 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). "Applies to:" on all 26:
    "PowerCLI 13.x" x22, "VMware PowerCLI 13.x" x2, "13.x+" x1, "12.x / 13.x" x1.
    Version mentions: "PowerCLI 13" x32, 13.3 x2, 13.3.0/13.2/13.1/13.0/12.7/11 x1
    each, PowerShell 7 x5 / 5.1 x5. ZERO mentions of "VCF PowerCLI", VCF.PowerCLI
    or 9.x: the whole section predates the June-2025 rename. Every install command
    is `Install-Module VMware.PowerCLI` (deploy/index.md:59,62,81;
    troubleshooting/common-issues.md:120). 149 distinct Verb-Noun tokens; all VMware
    ones checked against VCF.PowerCLI 9.1.2 module nuspec tags + help XML:
    NOT IN ANY OFFICIAL MODULE (invented or community-only):
      Get-VsanClusterHealthSummary (real: Test-VsanClusterHealth) at
        operations/cli-reference.md:125, scripts.md:185, procedures.md:388,
        health-checks.md:104, install-upgrade.md:95,
        troubleshooting/common-issues.md:215;
      Get-NsxtSegment / Get-NsxtTransportNode (Nsxt module exports only Connect/
        Disconnect-NsxtServer, Get-NsxtService, Get-NsxtPolicyService,
        Get-NsxtGlobalManagerService) at architecture/integrations.md:27,30,
        how-it-works.md:56;
      Get-SrmRecoveryPlan / Get-SrmProtectionGroup / Get-SrmProtectedVM /
        Start-SrmRecoveryPlan / Start-SrmRecovery (Srm module = Connect/
        Disconnect-SrmServer only; API via VMware.Sdk.Srm Invoke-Srm*) at
        integrations.md:59,62,63,66, how-it-works.md:57;
      New-KeyManagementServer (real Add-KeyManagementServer), Test-/
        Set-VsanKeyManagementServer (real Set-KeyManagementServer),
        Invoke-VsanKeyRotation at security/encryption.md:102,105,108,44;
        Set-VsanClusterConfiguration -Cluster/-EncryptionEnabled are not
        parameters (encryption.md:41; real: Start-VsanEncryptionConfiguration);
      Invoke-VsanCommand (operations/faq.md:36); Get-Alarm (real
        Get-AlarmDefinition; operations/health-checks.md:134);
      Set-VMHostNtpServer (real Add-/Remove-/Get-VMHostNtpServer;
        troubleshooting/known-issues.md:66); Invoke-VMwareRestMethod
        (learning-path/index.md:36);
      module "VMware.VimAutomation.Horizon" + Get-HVPool/Get-HVDesktopMachine
        (how-it-works.md:59) - no such module; Gallery has
        VMware.VimAutomation.HorizonView 7.9.0 (not in VCF.PowerCLI deps) and the
        HV cmdlets are not in any Gallery PowerCLI module.
    WRONG MODULE ATTRIBUTION (how-it-works.md:52-60): Get-Datastore is Core not
    Storage; VMware.CloudServices is not vCD (Get-Org = VMware.VimAutomation.Cloud,
    Get-VApp = Core). Get-VM -VMHost (procedures.md:32, scripts.md:140) is not a
    documented parameter/alias in the 13.5.2 help XML (use -Location or pipeline).
    Verified real: Connect-VIServer, Get-View, Get-EsxCli -V2, Set-/
    Get-PowerCLIConfiguration (-InvalidCertificateAction/-Scope/-ParticipateInCeip/
    -DefaultVIServerMode/-ProxyPolicy), Get-Stat, Get-VIEvent, New-VICredentialStore
    Item, Get-VDSwitch/New-VDPortgroup, Get-VsanDisk/DiskGroup/View/Object,
    Get-Spbm*, Connect-NsxtServer, Connect-SrmServer, Connect-/Get-HCX* (case
    differs), Get-PowerCLIVersion, Apply-DrsRecommendation/Apply-VMHostProfile
    (aliases), Install-VMHostPatch, Get-OSCustomizationSpec.
    release-notes.md (flagged Unverified) vs Gallery publish dates: 13.3 2024-Q3 OK
    (2024-07-25), 12.7 2022-Q3 OK (2022-07-12); 13.2 "2024-Q1" wrong (2023-11-08),
    13.1 "2023-Q3" wrong (2023-04-18), 13.0 "2023-Q1" wrong (2022-11-22); "13.1 -
    VMware.PowerCLI umbrella module" false (umbrella exists from 12.x); table omits
    VCF PowerCLI 9.0 (2025-06-17), 9.1.0 (2026-05-12), 9.1.1 (2026-09-10),
    9.1.2 (2026-11-24) and VMware.PowerCLI 13.3.0.24145082/83 (Jun 2025).
  - Cert research (2026-11-25): NO PowerCLI exam exists. Broadcom cert-paths PDF
    lists only 2V0-13/15/16/17/18.25 + VCAP tracks; "PowerCLI"/"PowerShell" occur 0
    times in paths PDF, 2V0-17.25 (VCF 9.0 Admin) guide and 3V0-21.25 (VCAP VCF
    Automation) guide; 3V0-21.25 is VCF Automation (VCFA) UI/API, not PowerCLI.
    Fallback = Broadcom VCF PowerCLI 9.1 User's Guide + module cmdlet reference.
    Product facts: renamed "VCF PowerCLI" (formerly VMware PowerCLI) at 9.0 to follow
    VCF versioning; module VCF.PowerCLI (Install-Module -Name VCF.PowerCLI); Broadcom
    recommends uninstalling VMware.PowerCLI first (AllowClobber /
    SkipPublisherCheck for 13.3-or-earlier upgrades, new Broadcom signing cert).
    Latest Gallery: VCF.PowerCLI 9.1.2.25952617 (2026-11-24; sub-modules
    13.5.2.25952617; developer portal page still says 9.1.1); legacy
    VMware.PowerCLI frozen at 13.3.0.24145083. PowerShell 7.0.13+ required, 7.4+
    recommended, Windows PowerShell 5.1 deprecated in 9.0. New in 9.x:
    VMware.Vcf.SddcManager (Get-Sddc*, New-VcfOAuthSecurityContext), VMware.Vcf.Sso,
    VMware.VimAutomation.Vpc (NSX VPC), VMware.Sdk.Vcf.Installer/Ops, Connect-
    VIServer -VcfApiToken / -VcfOAuthSecurityContext; VMware.PowerCLI.VCenter lost
    10 cmdlets in 9.0 changelog; ImageBuilder Python 3.10+ (9.1.1).
    Sources (primary, vendor): https://docs.broadcom.com/doc/vmw-certification-paths ;
    https://docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide ;
    https://docs.broadcom.com/doc/VCAP-Automation-exam-guide ;
    https://developer.broadcom.com/powercli ;
    https://developer.broadcom.com/powercli/installation-guide ;
    https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/release-notes/vmware-cloud-foundation-9-1-1-0-release-notes/vcf-sdks--apis--and-clis-9-1-1/vcf-powercli-9-1-1-0-release-notes.html ;
    https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/release-notes/vmware-cloud-foundation-90-release-notes/platform-whats-new/whats-new-vcf-cli-api-sdk/vcf-powercli-changelog.html ;
    https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli.html
    (+ .../vmware-powercli-compatibility-matrix.html, .../configuring-vmware-vsphere-powercli.html) ;
    https://blogs.vmware.com/cloud-foundation/2025/06/24/introducing-vcf-powercli-9-0/ ;
    PowerShell Gallery OData + .nupkg for VCF.PowerCLI 9.1.2, VMware.PowerCLI
    13.3.0.24145083 and 26 sub-modules 13.5.2.25952617 (nuspec PSCmdlet_ tags +
    *-Help.xml parameter lists; 955 cmdlets/functions enumerated).
    Target bar: no exam - expert bar = VCF PowerCLI 9.1 User's Guide chapters 1-17
    (install/config/connect, vSphere, VCF API SDK, vSAN, VR/VLSR, NSX Policy, VCD,
    VCF Ops, VMC, support bundle) with every cmdlet/param valid in VCF.PowerCLI 9.1.2.
  - Gap vs blueprint (pages mentioning each term, out of 26): Zero coverage:
    VCF.PowerCLI/"VCF PowerCLI" 0, VcfApiToken/OAuth 0, SddcManager 0, Vpc 0,
    Get-NsxtPolicyService 0, Connect-CisServer/Get-CisService 0, Test-VsanClusterHealth
    0, ImageBuilder/Add-EsxSoftwareDepot 0, DeployAutomation 0, Invoke-VMScript 0,
    Copy-VMGuestFile 0, ContentLibrary 0, Get-ErrorReport/support bundle 0,
    RunAsync/Wait-Task 0, Get-AlarmDefinition 0, Add-VMHostNtpServer 0,
    Add-KeyManagementServer/Start-VsanEncryptionConfiguration 0, Get-Inventory 0.
    Thin: VMware.Sdk.* 1, Get-EsxCli 1, Get-Stat 1, OSCustomizationSpec 1,
    Connect-SrmServer 1, Connect-NsxtServer 2, VDSwitch/VDPortgroup 2,
    VICredentialStore 2, PowerShell 5.1 2, Get-VIEvent 3, Get-View 5, PowerShell 7 5.
    OK: Connect-VIServer 18, InvalidCertificateAction 12, Set-PowerCLIConfiguration 11,
    Get-Cluster 10, ExtensionData 9, Get-VsanDisk 7.
    Phase B should: (1) rebrand section to VCF PowerCLI 9.1.x, swap all installs to
    VCF.PowerCLI + migration/uninstall steps, PS 7.4 baseline, 5.1 deprecated;
    (2) replace every invented cmdlet listed above with the real one or the
    VMware.Sdk.* Invoke-* pattern (NSX Policy, SRM, vSphere REST); fix module table;
    (3) add VCF 9 content: SDDC Manager module, VcfApiToken/OAuth connect, VPC,
    VCF Installer/Ops SDK; (4) add Image Builder/Auto Deploy, guest ops, content
    library, async tasks, Get-ErrorReport; (5) rebuild release-notes.md from Gallery
    dates and Broadcom release notes; (6) add an audit check validating KB cmdlets
    against the cached Gallery cmdlet list.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/srm
  - Audit (2026-11-25): 27 pages, 4,846 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). "Applies to:" tally: SRM
    8.x / 9.x (16), SRM 8.x (6), vSphere 7.x / 8.x (3), Site Recovery Manager
    8.x / 9.x (1), SRM 8.x / vSphere Replication 8.x (1). Version mentions: "SRM 8.x"
    x36, 8.3-8.8 a few each, "SRM 9.0" x1 (release-notes only). ZERO pages use
    "Live Site Recovery", "VMware Live Recovery" or "Protection and Recovery", so the
    whole section presents SRM 8.x as current. The 4 security sub-pages are
    31-32-line stubs. release-notes.md has the "Unverified version history" template,
    and every date in it is wrong per KB 313905: 9.0 "2024-Q2" (actual 2024-03-19),
    8.8 "2023-Q4" (2023-09-21), 8.7 "2023-Q1" (2023-04-18), 8.6 "2022-Q3"
    (2022-10-11), 8.5 "2022-Q1" (2021-10-05). The "REST-only management" and
    "policy-based PGs" summaries are unverified. It has no 9.0.x/9.1 rows.
    Lifecycle (verified): SRM 8.8.0.3 (2024-02-08) is the last SRM-named build. VLSR
    9.0 shipped 2024-03-19 (build 23464738), up to 9.0.2.4. From 9.0.3 (2025-06-17) it
    is the converged "VMware Live Recovery" appliance (VLSR + vSphere Replication +
    vSAN Data Protection), up to 9.0.5.1 (2026-04-20). It was then renamed "VCF
    Protection and Recovery" 9.1 (2026-05-12; latest 9.1.0.0200, 2026-07-13). vVols
    deprecated in VCF 9.0: migrate vVols replication to ABR before P&R 9.1.
    Invented/incorrect content (vs the VLSR 9.0 Install & Config PDF):
    architecture/integrations.md:60-80: SRA install via scp + ./install.sh into
    /opt/vmware/srm/lib/adapters/ + `systemctl restart vmware-dr` is invented.
    Vendor: VAMI > Storage Replication Adapters > New Adapter > Upload the .tar.gz
    (SRA runs as a docker image), then Site Pair > Configure > Array Based Replication
    > SRAs > Rescan Adapters.
    operations/cli-reference.md:105-114 (/api/sessions, /api/groups, /api/plans,
    /actions/test) and operations/backup-restore.md:32-40 (/api/session,
    /api/recovery-plans, Bearer token) are invented paths. Vendor: POST
    /api/rest/srm/v1/session, GET /api/rest/srm/v1/pairings/,
    .../pairings/{id}/recovery-management/plans,
    .../plans/{id}/actions/recovery, POST .../pairings/{id}/remote-session, plus an
    OpenAPI spec at /api/rest/srm/<ver>/open-api.json and a separate
    /api/rest/configure/ gateway.
    operations/scripts.md:6,11 and operations/health-checks.md:6,11 cite PowerCLI
    `Get-SrmRecoveryPlan` / `Start-SrmRecoveryPlan -PlanMode Test`. Neither cmdlet
    exists: VMware.VimAutomation.Srm 13.5.2 ships only Connect-SrmServer and
    Disconnect-SrmServer, and the API is reached via .ExtensionData (the KB body code
    that uses ExtensionData is the right pattern). scripts.md is also an empty
    shell: no script body.
    deploy/index.md:119: "SRM setup UI at https://...:9086/" is wrong. The appliance
    is configured in the VAMI on 5480.
    9086 as the appliance site-pair channel (architecture/how-it-works.md:51,
    ports.md:24,52,96,109, deploy/index.md:45,60,72,424, index.md:27,
    cli-reference.md:21, known-issues.md:66) is wrong for the appliance. The vendor
    doc says all appliance services run behind a reverse proxy on 443, plus VAMI
    5480. 9086 appears only as the legacy *Windows* SRM SOAP API endpoint.
    ports.md:33,93 (9085 "SRM REST API") and 8095 (index.md:27, deploy:60,73,
    ports.md:44,95, diagnostics.md:255) are not in the vendor doc: not verified,
    likely invented.
    how-it-works.md:47 ("OVA appliance from 8.x+") is imprecise.
    troubleshooting/diagnostics.md:268-279 lists Windows log paths
    (C:\ProgramData\VMware\VMware vCenter SRM\Logs) as current. Appliance logs:
    /var/log/vmware/srm/ (vmware-dr-N.log), bundle via
    /opt/vmware/dr/bin/dr-support-linux.sh. common-issues.md:256 uses service
    `vmware-srm` and port localhost:13116 (vendor service names: srm-server,
    dr-configurator, dr-client, dr-rest, envoy-proxy).
    VR ports (10443, 44046 in ports.md:73-98, integrations.md:152,
    common-issues.md:149) are not verified here; defer to the sibling
    vsphere-replication item. Note the vendor VLSR doc gives 31031 + 32032 for enhanced
    replication, and the KB never mentions 32032.
  - Cert research (2026-11-25): No current or retired Broadcom exam centres on
    SRM/VLSR/Protection and Recovery. The 2026 VCF cert paths PDF (VCP-VCF
    Admin/Architect/Support, VCP-VVF, domain/role VCAPs for VKS, Automation, Operations,
    Storage, Networking; "VCAP VCF AI Resilient Infrastructure" listed as "Coming
    Soon", scope unpublished) has no DR exam. The 2V0-17.25 exam guide (VCF 9.0 Admin)
    has no Live Recovery/SRM objective; the only resilience item is "options for
    Resilience and Data Availability in VMware vSAN" (Obj 2.3). The retired list
    (updated July 2025) has zero SRM/Site Recovery entries. Fallback expert bar =
    VMware Live Site Recovery 9.0 Installation and Configuration PDF (full TOC
    verified, 28.9k lines extracted), updated to Protection and Recovery 9.1
    structure.
    Sources (primary, vendor):
    https://docs.broadcom.com/doc/vmw-certification-paths ;
    https://docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide ;
    https://docs.broadcom.com/doc/vmware-retired-exams-certifications-and-badges ;
    https://knowledge.broadcom.com/external/article/313905 ;
    https://knowledge.broadcom.com/external/article/426655 ;
    https://knowledge.broadcom.com/external/article/447296 ;
    https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0.html ;
    https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf ;
    https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-1.html ;
    https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-1/next-release-is-part-of-protection-and-recovery.html ;
    https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1.html ;
    https://www.powershellgallery.com/packages/VMware.VimAutomation.Srm/
    Target bar: Expert-level VLSR 9.0 / VCF Protection and Recovery 9.1 admin. Covers
    the VLSR 9.0 Install&Config guide end-to-end (deploy/pair/licensing/certs/offline +
    degraded modes, replication, mappings, placeholders, PGs, recovery plans, IP
    customization, reprotect, REST gateway, roles, interop, alarms, logs, security
    reference) plus 9.1 P&R scope (site recovery, operational/ransomware recovery,
    multi-tenant DR for VCF Automation, dashboards). No exam exists.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage: Live Site
    Recovery / VMware Live Recovery / Protection and Recovery naming (0), vSAN Data
    Protection (0), Live Cyber Recovery / ransomware recovery (0), vVols + its VCF 9
    deprecation (0), stretched storage (0), shared recovery site (0), enhanced
    replication / port 32032 (0), offline mode (0), degraded/suspended mode (0),
    dr-ip-customizer (0), Rescan Adapters / SRA docker upload (0), vmware-dr.xml (0),
    dr-support-linux.sh (0), Aria Orchestrator plug-in (0). Thin: placeholder datastore
    (2), licensing per protected VM / Advanced Cyber Compliance (2), priority groups
    (3), recovery steps/callouts/prompts (1), config import/export tool (1), FIPS (1),
    Aria Ops management pack (1), Connect-SrmServer (3), planned migration (5),
    reprotect (5), VAMI 5480 (5), REST API (7, all with wrong paths). Adequate by
    count: protection group (19), recovery plan (19), vSphere Replication (20), SRA
    (17), test recovery (16), inventory mappings (13), IP customization (10). Phase B
    should: rebrand the section to VLSR 9.0 -> VCF Protection and Recovery 9.1 with
    the verified lifecycle table (replace the release-notes template). Fix the
    port model (443 reverse proxy + 5480; drop 9086/9085/8095 for the appliance;
    add 31031/32032). Rewrite the SRA install, REST (/api/rest/srm/v1/...), PowerCLI
    (only Connect/Disconnect-SrmServer + ExtensionData) and appliance log/service
    content. Build out the 4 security stubs from the Security Reference chapter. Add
    pages for dr-ip-customizer CSV workflow, reprotect states/optimized reprotect,
    shared recovery site, stretched storage, offline/degraded modes, and the 9.1
    converged appliance (vSAN DP, ransomware recovery). Coordinate VR ports and
    enhanced replication content with the sibling vsphere-replication item.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/tanzu
  - Audit (2026-11-25): 27 pages, 8,385 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). Applies-to: "Tanzu 3.x"
    14, "Tanzu 2.x" 6, "VMware Tanzu" 3, 4 one-off TKG 2.x / vSphere with Tanzu
    7.x-8.x variants. No product called "Tanzu 2.x/3.x" exists in this sense;
    the section is pre-VCF-9 and mixes three products: vSphere with Tanzu / TKG
    Service (Supervisor), standalone TKG (tanzu management-cluster create,
    operations/install-upgrade.md:86, deploy/index.md:318) and TAP Cartographer
    (carto.run/v1alpha1, architecture/how-it-works.md:416). Versions named: vSphere
    7.0 U2+/8.x, NSX-T 3.1+, TKG 2.x, K8s 1.24/1.26/1.28/1.30. Zero mentions of
    VKS, vSphere Kubernetes Service, VCF 9, VCF CLI, NSX VPC, vSphere Zones,
    Foundation Load Balancer, Supervisor Services, v1beta2.
    release-notes.md:21-27 table (Tanzu 2.0-2.4, "TKG rebrand", 2022-2024) is
    template-generated and invented; flagged "Unverified version history".
    Accuracy findings (vs Broadcom TechDocs):
    - TKC v1alpha3 used as the provisioning API in operations/procedures.md:80,
      deploy/index.md:324, architecture/how-it-works.md:89. TechDocs 9.0 "About
      VKS Cluster Provisioning": v1alpha3 is "Deprecated" and "Starting with VKS
      3.7, the TanzuKubernetesCluster API is no longer supported"; use Cluster
      v1beta1 (recommended) or v1beta2 (latest). Only cluster.x-k8s.io use in the
      KB is a MachineHealthCheck (architecture/design-standards.md:364); no
      ClusterClass Cluster example anywhere.
    - operations/procedures.md:96-97 `spec.distribution.version: v1.26.5` in a
      v1alpha3 TKC: invalid. The v1alpha3 API reference has only spec.topology and
      spec.settings; version goes in topology.*.tkr.reference.name. Expected output
      at procedures.md:107-111 (STATUS/READY/REPLICAS columns) looks invented.
    - kubectl vsphere login: Broadcom 8.0 docs use `--server=<IP-or-FQDN>
      --vsphere-username ... --tanzu-kubernetes-cluster-name ...
      --tanzu-kubernetes-cluster-namespace ...`. KB uses `--username` (not the
      documented flag) at security/authentication.md:33-36,74-78,
      security/hardening.md:269, operations/procedures.md:39-40,128,346,
      operations/scripts.md:35-36; operations/cli-reference.md:146-149 passes both
      --username and --vsphere-username. deploy/index.md:237,276,400 use the
      documented flag. Current 9.x Supervisor login doc shows only VCF CLI
      (`vcf context create --endpoint <SUPERVISOR> --username <SSO-user>
      --ca-certificate <file>`; `--workload-cluster-name/-namespace` for VKS);
      KB has zero VCF CLI content.
    - operations/procedures.md:39-48 creates a vSphere Namespace with `kubectl
      apply` of a core v1 Namespace on the Supervisor; not the documented
      workflow (not verified whether self-service namespace template allows it).
    - deploy/index.md:61 + index.md:35 "VDS 7.0+ with HAProxy": VCF 9.0 Supervisor
      Models design page lists only NSX LB, Avi and Foundation Load Balancer;
      HAProxy is not mentioned (HAProxy pages found only in 8.0 docs).
    - deploy/index.md:318 error-fix tells Supervisor users to run `tanzu
      management-cluster create` and look in tkg-system: standalone-TKG advice in
      a Supervisor procedure.
    - tanzu CLI used throughout (cli-reference.md:36-98, install-upgrade.md,
      health-checks.md:116-166, procedures.md:316-370); VKS 3.8 RN documents the
      `vcf` CLI (vcf cluster class list, vcf addon replacing deprecated vcf
      package plugin). Not checked: VM class names best-effort-*, port table.
  - Cert research (2026-11-25): VCF 9 renamed the stack vSphere Supervisor +
    vSphere Kubernetes Service (VKS); VKS has its own release cadence independent
    of Supervisor/VCF numbering. Current: VKS 3.8.1+v1.37 (25 Nov 2026; 3.8.0 22
    Oct 2026; K8s 1.37, CAPI v1.14, CAPV v1.17; requires Supervisor K8s >= 1.33
    and VKS >= 3.5.0 to upgrade). Latest Supervisor 9.1.2 (24 Nov 2026, embeds VKS
    3.7.1). Dedicated exam exists: 3V0-24.25 "Advanced VMware Cloud Foundation 9
    vSphere Kubernetes Service" (credential VCAP-VCF VKS; guide dated Nov 2026;
    60 items, 135 min, pass 300). Courses: VKS Advanced Design / Configuration /
    Troubleshooting [V9.0]. Same VKS objectives also embedded in role VCAPs
    3V0-11.26 Admin (obj 4.30-4.34), 3V0-12.26 Architect, 3V0-13.26 Support (obj
    5.15-5.17), and in VCP-VCF Admin 2V0-17.25 obj 2.5, 4.1, 4.4. Old Tanzu certs:
    VCP-TKO 2023 retired 31 Dec 2023 (successor VCP-TKO 2024); TMC Specialist
    5V0-71.23 and Cloud Native Master Specialist 2024 retired 30 Jun 2025.
    VCP-TKO 2024 / 2V0-71.23 status: not verified (absent from retired list, which
    is dated Jul 2025, and absent from current paths PDF). Tanzu brand now =
    Broadcom app platform (Tanzu Platform 10.4 GA 24 Apr 2026: TAS, Platform Core,
    Hub); Kubernetes runtime is VKS under VCF.
    3V0-24.25 objectives: 1.1 VMs vs containers; 1.2 K8s architecture, networking,
    storage, service mesh, Helm; 1.3 reference architecture (NSX, VDS, Zones);
    2.1 Supervisor capabilities/services/topologies; 2.2 Supervisor networking
    VDS, NSX Segments, VPCs + load balancing; 2.3 storage policies, PVs across
    zones; 2.4 identity (external IdP, K8s admin creds); 2.5 Kubernetes releases +
    content libraries (subscribed, local, air-gapped); 2.6 CNIs, NSX objects, TLS
    certs, securing clusters; 3.1 LB size implications; 3.2 Namespace network
    options; 3.3 namespace ingress/egress; 3.4 Supervisor enablement process; 3.5
    service mesh; 4.1 create Supervisor with NSX VPC/NSX Segment/VDS + Avi; 4.2
    vSphere Namespaces and Zones; 4.3 Supervisor Pods / VM Service; 4.4
    Supervisor add-on services (Harbor, external-dns); 4.5 provision/delete/
    monitor/scale VKS clusters with kubectl and VCF CLI; 4.6 rolling updates; 4.7
    autoscalers; 4.8 package repos, standard packages, registry secrets, private
    registries; 4.9 snapshots; 4.10 upgrade Supervisor Service; 4.11 static/
    dynamic PVs + expansion; 4.12 workload models (pods, VMs, ingress, registries);
    4.13 Velero backup/restore to object storage; 4.14 edit YAML; 5.1 Supervisor/
    VKS provisioning, connectivity, namespace errors; 5.2 VM class, cluster plans,
    content library, storage, networking errors; 5.3 container, registry, trusted
    CA errors; 5.4 recover failed VKS upgrades; 5.5 monitoring and scaling.
    Sources (primary, vendor): docs.broadcom.com/doc/VMware-VCAP-VKS-exam-guide,
    docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide,
    docs.broadcom.com/doc/vcap-admin-exam-guide, .../vcap-architect-exam-guide,
    .../vcap-support-exam-guide, docs.broadcom.com/doc/vmw-certification-paths,
    docs.broadcom.com/doc/vmware-retired-exams-certifications-and-badges;
    techdocs.broadcom.com: VKS 3.8 RN (vcf-service-administration-and-development
    /9-1/release-notes/vks-release-notes/...-38-release-notes.html), vSphere
    Supervisor RN 9.1, About VKS Cluster Provisioning (9-0), TKC v1alpha3 API
    (vsphere-supervisor/8-0), Connect to Supervisor as SSO user (latest),
    Connect to TKG cluster with kubectl (8-0), vSphere Supervisor Models (VCF
    9.0 design); blogs.vmware.com VKS 3.7 (16 Jun 2026) and VKS 3.8 (2 Nov
    2026); support.broadcom.com advisory 37403 (Tanzu Platform 10.4).
    Target bar: 3V0-24.25 VCAP-VCF VKS (also covers VKS parts of 2V0-17.25 and
    3V0-11/12/13.26).
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage:
    VKS/vSphere Kubernetes Service 0, VCF 9 0, VCF CLI/vcf context 0, v1beta2 0,
    NSX VPC 0, vSphere Zones/multi-zone 0, Foundation Load Balancer 0,
    Supervisor Services 0, external-dns 0, Tanzu Platform 0. Thin: cluster.x-k8s.io
    1, ClusterClass 2, VKr 3, VM Service 1, autoscaler 1, service mesh 1, air-gap 2,
    vSphere/Supervisor Pod 3, HAProxy 3 (obsolete), VM class 5, content library 5,
    snapshot 5, Helm 5, Velero 7. Legacy-heavy: TanzuKubernetesCluster 11, tanzu
    CLI 14, kubectl vsphere login 9, Avi 11, Harbor 20, storage policy 11, vSphere
    Namespace 16, Pinniped/OIDC 11. Phase B should: rename/retarget the section to
    vSphere Supervisor + VKS (VCF 9.x, VKS 3.x own cadence) and move standalone
    TKG + TAP content out (or mark legacy); replace all TKC v1alpha3 manifests with
    Cluster v1beta1/v1beta2 + builtin-generic ClusterClass examples and document
    TKC retirement (retire-tkc label); replace tanzu CLI with VCF CLI (context,
    cluster, addon plugins) and fix `--username` to `--vsphere-username` in any
    kept kubectl-vsphere content; add Supervisor networking models (VDS+FLB/Avi,
    NSX Segment, NSX VPC), single vs three-zone, LB sizing; Supervisor Services
    (Harbor, external-dns) install/upgrade; VKr + content library incl. air-gap;
    VM Service and vSphere Pods; autoscaler, snapshots, PV expansion; Velero;
    troubleshooting per 5.1-5.5; delete invented release-notes table and replace
    with verified VKS/Supervisor version tables; drop HAProxy as current option.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/topics
  - Audit (2026-11-25): 53 pages, 15,429 lines, 15 subdirs (14 deep-dive topic dirs
    + scenarios/ with 37 scenario pages + index). Not cross-cutting design/licensing/
    DR content: it is vSphere-behaviour deep dives (HA admission control, isolation
    response, DRS/vMotion, failure domains, recovery/APD-PDL, contention, snapshots,
    storage latency, packet loss, NTP/DNS, maintenance risk, cluster validation,
    upgrade order, learning path) plus 37 cross-product troubleshooting/ops scenarios.
    "Applies to:" 53/53 = "vSphere 7.x / 8.x" (vSphere 7 reached End of General
    Support 2 Oct 2025 per KB 415405); zero pages target VCF 9 / ESX 9. Version
    mentions: "vSphere 7" x56, ESXi 5.0/6.5 x6, vSAN 8 x2, vCenter 8.0 x1, no 9.x.
    Naming: Aria on 30 pages, "VCF Operations"/"VCF Automation" 0, Tanzu/Supervisor/
    VKS 0, SRM 6 / "VMware Live Recovery" 0, Workspace ONE Access/vIDM 2,
    Skyline Health (vSAN) on ~15 pages, legacy links interopmatrix.vmware.com,
    docs.vmware.com, kb.vmware.com (all now 302 to Broadcom). Index says "25
    scenarios" (index.md:9, :23) but there are 37.
    Overlap with per-product rule: ha-admission-control, host-isolation-response,
    recovery-behavior duplicate internals/ha-deep-dive + products/vcenter
    (24 product pages mention admission control); drs-vmotion-behavior duplicates
    internals/drs-mechanics; upgrade-sequence-reference duplicates
    reference/lifecycle, reference/upgrade-readiness and products/*/operations/
    install-upgrade.md (21 product pages); storage-latency/snapshot-impact belong
    in products/vsan or products/esxi; learning-path overlaps products/*/learning-
    path. Scenarios are genuinely cross-product and can stay as the one justified
    cross-cutting area. Phase B should migrate topic dirs into product sections.
    Stale/invented (file:line):
    upgrade-sequence-reference/index.md:65-70 VCF order lists vCenter before NSX;
    Broadcom VCF 9.0 LCM order is SDDC Manager, NSX, vCenter, ESX, vSAN, after
    fleet mgmt components (VCF Ops fleet management, then VCF Operations) first;
    :36-45 Aria Suite Lifecycle/VIDM/"Aria Log Insight" chain is 8.x-only (VCF 9
    uses VCF Operations fleet management + VCF Identity Broker); :87 "ESXi within
    N-2 of vCenter" not a Broadcom rule (not verified, interop matrix governs);
    :89 "SRM must match vCenter version exactly" not verified, likely wrong;
    :98 "EVA migration" typo; :99 `esxcli vsan upgrade status` not verified;
    :79-82 dead-domain links. learning-path/index.md:77 "FTT=1 RAID-5 requires 4
    hosts" true only for OSA; ESA RAID-5 (2+1) min 3 hosts per techdocs;
    :106-116 Aria Suite naming (now VCF Operations / for logs / for networks).
    scenarios/vcf-sddc-manager-upgrade-stalled.md:112 "vcf-5.5.0" and :341
    "SDDC Manager: 5.4.1.0" invented (VCF 5.x ends at 5.2.5 per KB 314608).
    scenarios/psod-esxi-kernel-panic.md:219 points to kb.vmware.com.
    Licensing: section makes no licensing claims (only "assign licence key" UI
    paths, add-esxi-host-to-cluster.md:185,194, vmotion-failing.md:63); 0 pages
    mention per-core, VVF, VCF editions or perpetual.
  - Cert research (2026-11-25): Section is troubleshooting-heavy, so the best
    target is 2V0-15.25 VCF 9.0 Support (VCP-VCF Support; guide dated Nov 2026;
    60 items, pass 300, 135 min; only Section 5 testable, objectives 5.1-5.10),
    with 2V0-18.25 VVF 9.0 Support (same format, 5.1-5.9) as the vSphere-only
    sibling and 2V0-17.25 VCF 9.0 Administrator (2.2-2.4, 4.2-4.3) as umbrella
    for the deep-dive topic pages. Cert-paths PDF (2026) lists VCP: 2V0-13.25
    VCF Architect, 2V0-16.25 VVF Admin, 2V0-17.25 VCF Admin, 2V0-18.25 VVF
    Support, 2V0-15.25 VCF Support; VCAP by domain (VKS, VCF Automation, VCF
    Operations, VCF Storage, VCF Networking; AI Resilient "coming soon").
    Mapping (2V0-15.25):
    5.2 upgrade/conversion: vcf-sddc-manager-upgrade-stalled, vcenter-upgrade-
    failure, upgrade-sequence-reference, host-maintenance-patching
    5.3 workload domains/scale hosts: add-esxi-host-to-cluster (vxrail pages are
    Dell, out of scope)
    5.4 certs/passwords/identity: certificate-expiry-rotation, ntp-drift-sso-cert
    5.6 compute: esxi-host-disconnected, psod, vcenter-down, vcenter-ha-failover,
    vm-performance-degraded, vm-cpu-memory-contention, vmotion-failing, vm-
    snapshot-consolidation, ha-admission-control-breach, vm-inaccessible-ha-
    failover, host-profile-compliance-drift + topic dirs ha-admission-control,
    host-isolation-response, drs-vmotion, recovery-behavior, resource-contention,
    snapshot-impact, cluster-state-validation, time-dns-validation
    5.7 storage: vsan-disk-component-failure, vsan-capacity-alarm, vsan-stretched-
    split-brain, vsan-witness-unreachable, storage-apd, datastore-full,
    storage-vmotion, enable-vsan-encryption, storage-latency, failure-domains
    5.8 networking: nsx-connectivity-broken, nsx-dfw, nsx-edge-bgp, nsx-transport-
    node-prep, nsx-microsegmentation, network-packet-loss
    5.9 VCF Operations: aria-ops-alert-storm, capacity-planning (8.x Aria UI)
    No objective: dr-test-planned-failover, srm-replication-lag (VMware Live
    Recovery is a VCF add-on, not in 2V0-15.25/17.25 objectives)
    Sources (primary, vendor): docs.broadcom.com/doc/vmware-cloud-foundation-
    support-exam-guide; .../vmware-vsphere-foundation-support-exam-guide;
    .../vmware-cloud-foundation-administrator-exam-guide; .../vmw-certification-
    paths; techdocs VCF 9.0 BOM + LCM-of-core-components + vSAN 9.1 RAID-5/6
    page; knowledge.broadcom.com KB 313548 (16 cores/CPU min), KB 415405 (vSphere
    7 EOGS 2 Oct 2025), KB 314608 (VCF version list)
    Target bar: answer any 2V0-15.25 "given a scenario, troubleshoot" item for a
    VCF 9.0 fleet using VCF 9 names, UI paths (VCF Operations) and ESX 9 tooling.
  - Gap vs blueprint (pages mentioning each term, out of 53): Zero coverage: VCF
    9 / ESX 9 (0 real hits), VCF Operations 0, VCF Automation 0, fleet 0, VCF
    Installer/Cloud Builder 0, Identity Broker 0, Supervisor/VKS/Tanzu 0, VPC 0,
    Transit Gateway 0, HCX 0, log assist 0, Observability Workbench 0, vCenter
    import/convert 0, licence entitlement/expiry 0, Memory Tiering 0, Terraform 0.
    Thin: SDDC Manager 3, workload domain 1, vSAN ESA 2, availability zone 2,
    CSR 2, certificate authority/VMCA 2, log/support bundle 3, iSCSI 4, FC 4,
    VDS 5, NFS 6, VCF Ops for logs 4 (as Log Insight). Present: Aria 30, vMotion
    30, PowerCLI 27, NSX 26, certificate 23, DRS 22, SSO/identity 16, password 14.
    Phase B should: (1) move the 14 deep-dive dirs into products/vcenter|esxi|vsan
    and keep scenarios/ as the cross-product troubleshooting hub; (2) retarget
    "Applies to" to VCF/VVF 9.0 (keep 8.x notes), rename Aria->VCF Operations,
    SRM->VMware Live Recovery, ESXi->ESX for 9.x; (3) fix VCF upgrade order and
    the invented 5.4/5.5 versions; (4) add scenarios for the zero-coverage 15.25
    objectives: VCF Installer deploy failure, fleet add/remove instance, VCF 5.x
    ->9.0 upgrade and vSphere->VCF convert/import, licence assign/expiry,
    Identity Broker, VCF Automation orgs/Provider mgmt/Supervisor, NSX VPC,
    supplemental iSCSI/NFS/FC, log assist + Observability Workbench; (5) update
    index count 25->37 and dead VMware links.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/vcenter
  - Audit (2026-11-25): 27 pages, 7,284 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). Largest: procedures.md
    844, troubleshooting/common-issues.md 722, troubleshooting/diagnostics.md 632,
    deploy/index.md 567, architecture/how-it-works.md 525. "Applies to:" all
    7.x/8.x: "vSphere 7.x / 8.x" 19, "vSphere 7.x · 8.x" 6, "VMware vCenter 7.x /
    8.x" 2. Versions cited are mostly 7.x ("vSphere 7.x" 33 mentions); 8.x appears
    on a handful of lines; zero pages mention vCenter 9.0/9.1, VCF 9 or vSphere 9;
    VCF/SDDC Manager appears on 1 page (release-notes.md). faq.md:20 says "vCenter
    8.0 Update 3 is the current recommendation". Current per KB 326316: 9.1.2.0
    (2026-11-24), 9.0.2.0200 (2026-11-19), 8.0 U3m 8.0.3.01200 (2026-11-19);
    vSphere/vCenter 8.x EoGS 2027-10-11 (KB 459135, KB 456708).
    release-notes.md is the template "Unverified version history" table and its
    dates are wrong vs KB 326316: 8.0 U3 "2024-Q3" (actual 2024-06-25), 8.0 U2
    "2024-Q1" (actual 2023-09-21), 7.0 U3 "2022-Q1" (actual 2021-10-05); 8.0 GA
    and 8.0 U1 quarters are right; no 9.x rows.
    Invented/wrong CLI and API (verified against Broadcom primary sources):
    - REST paths absent from the vSphere Automation API reference (9.1.2):
      /api/vcenter/health/system architecture/how-it-works.md:401,
      operations/health-checks.md:215, troubleshooting/diagnostics.md:485,629 ->
      real is /api/appliance/health/system. /api/vcenter/deployment/backup/
      schedules?vmw-task=true operations/procedures.md:413 (labelled "manual
      backup") and /api/vcenter/deployment/backup/job :430 -> real are
      /api/appliance/recovery/backup/job (POST = manual backup) and
      /api/appliance/recovery/backup/schedules. Confirmed real: /api/session
      (6 uses), /api/vcenter/vm, /api/vcenter/host, /api/vcenter/identity/
      providers, /api/appliance/system/version; legacy /rest/com/vmware/cis/
      session (ports.md:106) and /rest/appliance/system/version
      (procedures.md:623) are old-style paths, not flagged as current.
    - Wrong certificate-manager paths: /usr/lib/vmware-vmcad/certificate-manager
      deploy/index.md:466,482; /usr/lib/vmware-vpx/bin/certificate-manager
      troubleshooting/diagnostics.md:243. KB 318946: /usr/lib/vmware-vmca/bin/
      certificate-manager (used correctly on 10 other lines).
    - lstool.py at /usr/lib/vmware-vmafd/bin/ on port 7080, used to "check STS
      expiry" operations/procedures.md:321,351: KB 322196 gives 7.x/8.x as
      /usr/lib/vmware-lookupsvc/tools/lstool.py ... localhost:7090 (7080 +
      vmidentity path is 6.x); lstool does not report STS expiry.
    - vdcrepadmin at /usr/lib/vmware-vmafd/bin/ operations/procedures.md:793;
      KB 410816 path is /usr/lib/vmware-vmdir/bin/vdcrepadmin. "dir-cli
      replication status" troubleshooting/known-issues.md:62 is not a documented
      command (KB 410816 uses vdcrepadmin -f showpartnerstatus).
    - "Use full path /usr/lib/vmware-vmafd/bin/service-control"
      deploy/index.md:526, operations/cli-reference.md:275: no source gives that
      path (KB 344633 runs service-control from the shell); not verified.
    - service-control service names not in KB 344633's 7.x service list:
      vmware-sts-idmd (6.x name) architecture/how-it-works.md:98,
      troubleshooting/common-issues.md:351,399, troubleshooting/diagnostics.md:415,
      security/authentication.md:269; vmware-sts operations/health-checks.md:38,
      131,147; vmware-sso troubleshooting/escalation.md:69; vmware-lookupsvc
      operations/health-checks.md:39,132 (list says lookupsvc); vmware-vmafd
      troubleshooting/common-issues.md:419 (list says vmafdd). vmware-stsd,
      vmware-vpxd, vmware-vpostgres, applmgmt, vsphere-ui, vmware-eam are real.
    - vmon-cli: KB 415673 documents `vmon-cli -l` and `vmon-cli -s <svc>`
      (RunState: STARTED / HealthState: HEALTHY). `vmon-cli --status` with
      supervisord-style "vpxd:vpxd RUNNING" output operations/procedures.md:376,
      388-395,628,643 and `vmon-cli --restart` :402 are not documented; the
      output format is invented.
    - `dir-cli user unlock --account ...` security/access-control.md:258,
      security/authentication.md:238, troubleshooting/common-issues.md:402: not in
      KB 326186, which unlocks via the vSphere Client or resets the password with
      /usr/lib/vmware-vmdir/bin/vdcadmintool option 3. Treat as invented until a
      dir-cli reference confirms it.
    - Not found in any Broadcom source (likely invented): `vmafd-cli
      get-tls-endpoint` security/hardening.md:35; `python3 /usr/lib/vmware-vcha/
      VcHaMgr.py state` operations/health-checks.md:48 (vCenter HA state is in
      the vSphere Client or the vcenter/vcha/cluster API); cron of
      /usr/lib/vmware-vami/scripts/backup.sh operations/health-checks.md:112
      (backups are scheduled in VAMI :5480 or the recovery/backup API).
    - IWA offered as a current identity source: security/access-control.md:67,
      operations/procedures.md:482, architecture/integrations.md:18. KB 314324: IWA
      deprecated in 7.0 and removed in vSphere 9.0.
    - Backup protocols (procedures.md:405 "NFS, SFTP, FTPS, HTTP, HTTPS") leave
      out FTP and SMB. KB 322371 lists FTP, FTPS, HTTP, HTTPS, SFTP (7.0; SCP on
      6.x), NFS, and SMB (6.7/7.0/8.0). KB 318731 says 9.0 still does file-based
      and image-based backup via VAMI :5480.
    - Zero pages for lsdoctor, vdt/VCF Diagnostic Tool, cmsso-util (all real:
      KB 320837 lsdoctor 6.7-9.x; KB 344917 VDT 2.2.3+ for 7.x/8.x/9.x, run as
      `python vdt.py`; KB 370062 `cmsso-util unregister|domain-repoint`, plus
      `cmsso-util break-elm` in vSphere 9).
  - Cert research (2026-11-25): No vCenter-only or vSphere VCAP exists. The 2026
    cert paths PDF lists only VCP-VCF Architect 2V0-13.25, VCP-VVF Admin
    2V0-16.25, VCP-VCF Admin 2V0-17.25, VCP-VVF Support 2V0-18.25, VCP-VCF
    Support 2V0-15.25, and domain VCAPs (VKS, VCF Automation, Operations,
    Storage, Networking, AI Resilient Infra "coming soon"); no 3V0-21.25.
    Primary target: VMware vSphere Foundation 9.0 Administrator (2V0-16.25) ->
    VCP-VVF Administrator. Exam guide dated November 2026; 60 items, pass 300
    scaled, 135 min, Pearson VUE; based on VVF 9 (vCenter Standard, ESX, vSphere
    Supervisor, vSAN, VCF Operations, VCF Ops for logs). Testable sections: 2
    and 4 only (1, 3, 5 have no testable objectives). No per-section weights
    are published (neither guide has percentages), so weights are not verified.
    vCenter-relevant objectives: 2.2 Compute Fundamentals (deploy/configure
    vCenter and ESX; configure a vSphere cluster; deploy/configure VMs; manage a
    VM through vCenter; Day 2 operations in vCenter; Content Libraries;
    encryption to secure workloads and infrastructure); 4.2 Manage (Identity
    Management + RBAC; license management; certificate management; lifecycle of
    VVF); also 4.1 (VVF deployment, Supervisor in a cluster) and 4.3 bullet
    "configure the integration with VVF components" (VCF Operations).
    Secondary: VCF 9.0 Administrator (2V0-17.25; guide dated November 2026; 60
    items, pass 300, 135 min). 2.2 covers deploy/configure vCenter and ESX, vSphere
    cluster, VMs, and managing VMs through vCenter (no Day-2/Content Library/
    encryption bullets). 4.2 adds Fleet Management in VCF Operations, Identity/
    RBAC, license, certificate, Password Management, "tasks and processes to
    import an existing vCenter into VCF", and VCF lifecycle.
    Legacy: VCP-DCV 2V0-21.23 (vSphere 8.x Professional; guide last updated
    1/25/2024; 70 items, pass 300, 135 min; leads to VCP-DCV 2024) is still
    downloadable. It is not on the retired list (last updated July 2025), which
    retires only 2V0-21.20 (2024-01-31) and VCP-DCV 2023. Whether 2V0-21.23 can
    still be booked today, and whether a 2V0-21.24 exists, is not verified. It is
    not the target because it is vSphere 8-based and 8.x reaches EoGS 2027-10-11.
    Product facts for Phase B (primary): VCF Identity Broker runs in Embedded or
    Appliance mode, only one per vCenter/VCF instance, and is set up at VCF
    Operations > Fleet Management > Identity & Access (KB 413884). vCenter RDU
    (Reduced Downtime Update) is the recommended vCenter update method in 9.0,
    via CLI installer/APIs, and supports vCenter HA (VCF blog "vSphere in VCF 9.0
    what's new"). ELM must be remediated before converge (VCF converge blog). KB
    370062 recommends splitting ELM after upgrading to vSphere 9 with `cmsso-util
    break-elm`.
    Sources (primary, vendor): docs.broadcom.com/doc/vmware-vsphere-foundation-
    administrator-exam-guide; docs.broadcom.com/doc/vmware-cloud-foundation-
    administrator-exam-guide; docs.broadcom.com/doc/vmw-certification-paths;
    docs.broadcom.com/doc/vmware-retired-exams-certifications-and-badges;
    docs.broadcom.com/doc/vmw-vcp-dcv-8-exam-guide; knowledge.broadcom.com/
    external/article/ 326316 (vCenter builds), 459135 (vSphere 8 EoGS), 456708
    (8.x end of service), 318731 (backup options), 322371 (backup ports/
    protocols), 344633 (service-control + service list), 415673 (vmon-cli),
    320837 (lsdoctor), 344917 (VDT), 318946 (certificate-manager), 326186 (SSO
    admin unlock), 322196 (lstool), 410816 (vdcrepadmin), 370062 (ELM split/
    cmsso-util), 413884 (Identity Broker modes), 314324 (IWA removal);
    developer.broadcom.com/xapis/vsphere-automation-api/latest/ (cis-session,
    vcenter-vm, vcenter-host, vcenter-identity-providers, appliance-health-system,
    appliance-recovery-backup-job, -schedules, appliance-system-version pages);
    blogs.vmware.com/cloud-foundation (2025/06/23 vSphere in VCF 9.0 what's new;
    2026/02/05 how to converge vSphere to VCF 9.0; 2025/06/19 VCF SSO)
    Target bar: VCP-VVF Admin 2V0-16.25 Obj 2.2 + 4.2 (vCenter 9.x), with the
    2V0-17.25 Obj 4.2 extras (password mgmt, vCenter import into VCF, Fleet
    Management) on top. Overlaps the esxi item on 2.2 (ESX deploy, cluster).
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage:
    vCenter 9.x/VCF 9/vSphere 9, VCF Operations, Fleet Management, VCF Identity
    Broker/VIDB, VCF SSO, import/converge vCenter into VCF, vSphere Supervisor,
    VKS/Kubernetes, vCenter Linking, cmsso-util/break-elm, lsdoctor, vdt, vCLS,
    vSphere Configuration Profiles. Thin: Identity Federation 1, EVC 1, reduced
    downtime upgrade 1, Host Profile 1, Content Library 2, password management 2,
    license 3, Enhanced Linked Mode 3, VM templates/clone 3, vmon-cli 3, ADFS/
    Entra/Okta 4, VM encryption/KMS/key provider 4, vLCM/lifecycle manager 4.
    Moderate: vSphere HA 6, baseline 6 (VUM baselines are unsupported in 9),
    vecs-cli 9, certificate-manager 9, file-based backup 9, VMCA 10, vCenter HA
    10, RBAC/privilege/global permission 11, DRS 12, vpxd 12, VAMI/5480 13,
    service-control 13, VAMI 18, vSphere Client 19, certificate 23, SSO/
    vsphere.local 23.
    Phase B should: (1) move the section to vCenter 9.0/9.1, keep 8.0 U3 as
    legacy with the 2027-10-11 EoGS, and replace release-notes.md with KB 326316
    data; (2) fix every flagged path, API and service name above, and remove IWA
    as an option; (3) add pages for VCF Identity Broker/VCF SSO (embedded vs
    appliance), Identity Federation, RBAC and global permissions; for license,
    certificate and password management in VCF Operations Fleet Management; for
    vLCM images and RDU; and for importing an existing vCenter into VCF
    (prechecks, ELM remediation; known-failure KBs 404182/429391/421768/429134
    were located by search, not fetched); (4) cover the 2.2 Day-2 topics:
    Content Libraries, VM encryption and key providers, cluster HA/DRS/EVC,
    and VM templates/clones; (5) add lsdoctor, VDT and cmsso-util (break-elm,
    unregister, domain-repoint) to the troubleshooting pages; (6) map each
    2V0-16.25 2.2/4.2 bullet to a page, and split Supervisor/VKS content with
    the esxi and VCF items to avoid duplication.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/vmware-cloud-foundation
  - Audit (2026-11-25): 27 pages, 5,223 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). "Applies to:" tally:
    13x "VCF 4.x / 5.x", 3x "VCF 4.x · 5.x", 1x "VCF 5.x", 10x "VMware vSphere
    7.x / 8.x" (wrong product line; template default on release-notes, faq,
    install-upgrade, scripts, how-it-works, integrations, design-standards,
    3 security pages). Zero VCF 9 coverage. Version mentions: VCF 4.x (22), 5.x
    (4), 5.2/5.1/5.0/4.5 (1 each); "VCF 9" appears once, as a YouTube button
    title (deploy/index.md:49) on a page that is otherwise all Cloud Builder.
    The whole section is VCF 4.x/5.x and is presented as current: Cloud Builder
    OVA + bring-up JSON (index.md:26-65, deploy/index.md:162-300), SDDC Manager
    UI, VI workload domains, VxRail as a validated system
    (learning-path/index.md:40). Per Broadcom VCF 9.0 product support notes,
    Cloud Builder is end of support (replaced by the VCF Installer), the
    Deployment Parameter Worksheet is replaced by VCF Installer UI/JSON, the
    SDDC Manager UI is deprecated, LCM moves to VCF Operations, and OBTU is now
    the VCF Download Tool. Current VCF is 9.1.2.0 (GA 24 Nov 2026; 9.0 GA 17 Jun
    2025; 9.1.0 12 May 2026; 9.1.1 3 Sep 2026). VCF 5.2.x is still in support
    (latest 5.2.5, 19 Nov 2026), end of service 11 Oct 2027 (KB 456708).
    VCF 4.x is end of general support (KB 314608). The 9.1 BOM still ships SDDC
    Manager (shown as "VCF Installer/ SDDC Manager"; 9.1.0.0 build 25371088),
    so SDDC Manager API content is not obsolete, but the KB versions need
    labels.
    release-notes.md: "Unverified" table is wrong against KB 314608: 5.1.1
    (2024-Q1) is not a vendor release; 5.0 is dated 2022-Q4 (real 1 Jun 2023);
    5.1 is 2023-Q3 (real 7 Nov 2023); 4.5 is 2022-Q1 (real 11 Oct 2022); and
    nothing after 5.2 is listed (5.2.1-5.2.5 and all of 9.x are missing).
    CLI/API invented or wrong. Checked against the developer.broadcom.com SDDC
    Manager API operation indexes (latest/9.1.x, VCF API 5.2.1, 5.1.0):
    - The SDDC Manager API requires a Bearer token from POST /v1/tokens (Tokens
      page: "access token has to be passed in the Authorization header as a
      Bearer token"; basic auth is not mentioned). The KB uses basic auth
      `curl -sk -u 'admin@local:...'` basic auth (57 calls; coordinator recount): deploy/index.md:310,351,357,418,506,
      577,583; procedures.md:92,120,223,296,333,389,454,510,556,601;
      health-checks.md:31,36; how-it-works.md:47,54,63.
    - These endpoints are in no index (latest, 5.2.1 or 5.1): /v1/credentials/
      rotate (deploy:354, how-it-works:51; the real call is PATCH
      /v1/credentials, which cli-reference.md gets right); /v1/certificates
      (deploy:419, how-it-works:64, health-checks:220,225; the real path is
      /v1/domains/{id}/certificates); /v1/system/health (health-checks:31);
      /v1/system/inventory/components and /snapshots (deploy:578,
      install-upgrade:83,157); /v1/sddcmanager (ports.md:112; the real path is
      /v1/sddc-managers); /v1/syslog-configuration (procedures:455);
      /v1/bundles/retrigger (procedures:334); /v1/upgradables/prechecks
      (procedures:297); GET /v1/backups (procedures:511, install-upgrade:151;
      only POST /v1/backups/tasks exists).
    - sos: the real path is /opt/vmware/sddc-support/sos (KB 385749/454898).
      diagnostics.md:463-520 uses an invented /usr/lib/vmware-sddc-support/sos.
      escalation.md:114,117,166,427 runs it via `python3`, which is not
      documented, and uses `--health-summary`, which is not in any fetched
      source. diagnostics.md:470 `--connectivity-check` was not seen in any
      fetched source. Confirmed options: --health-check, --collect-all-logs,
      --sddc-manager-logs, --zip, --log-dir, --vcf-mgmt-svcs-logs (9.1).
    - `vcf-support-bundle --type sddc` (escalation.md:204-225) is not a
      documented tool; KB 385749 documents only sos.
    - Service names contradict each other across pages: vmware-vcf-* units
      (diagnostics.md:110-136), `operationsmanager lcm domainmanager
      sddc-manager-svc` (escalation.md:340), and `sddc-manager.service` with a
      RHEL7 `el7_9` Java path and a nonexistent bundle "5.5.1.0"
      (cli-reference.md:159-183). None of these were verified.
    - cli-reference.md:32 says "authenticate with the vcf admin account" but
      the example uses administrator@vsphere.local.
    - learning-path/index.md:66 says cli-reference covers
      lcm-bundle-transfer-util, but that page never mentions it.
    - SDDC Manager on 9.0 drops /v1/system/precheck (LCM moved to VCF
      Operations), so the KB upgrade flows (install-upgrade.md,
      procedures.md:290-340) are 5.x-only and not labelled as such.
    - lookup_passwords is not present in the KB.
    Security pages are stubs (access-control, authentication and encryption
    are 24 lines each).
  - Cert research (2026-11-25): Primary target is 2V0-17.25 VCP-VCF
    Administrator (VCF 9.0; 60 items, scaled, pass 300, 135 min, Pearson VUE;
    blueprint per coordinator; aws/evs links here for the exam body). Broadcom
    cert-paths PDF (2026) lists the VCF VCP track as 2V0-13.25 VCP-VCF
    Architect, 2V0-17.25 VCP-VCF Administrator and 2V0-15.25 VCP-VCF Support,
    plus domain VCAPs (VKS, Automation, Operations, Storage, Networking;
    AI Resilient "Coming Soon") and role-based VCAPs. The role-based VCAP
    exam guides (all Nov 2026; 60 items, scaled, pass 300, 135 min, Pearson
    VUE; content based on VCF 9):
    - 3V0-11.26 Advanced VCF 9 Administrator (VCAP-VCF Administrator). Only
      Section 4 is testable, with 60 objectives: 4.1-4.9 vSAN (WLD vSAN,
      stretched, non-vSAN WLD storage, cross-cluster capacity sharing/storage
      clusters, encryption, data protection, Day-2, storage policies);
      4.10-4.18 vSphere (advanced settings, VMs, networking, CPU/memory/vCenter
      performance, monitoring, security, VM encryption, Trusted Env);
      4.19-4.29 VCF Automation Provider portal/orgs/PCO, All Apps org IdP,
      access, projects, governance, Namespace Class, VPCs; 4.30-4.34 Supervisor
      (NSX VPC/segment/vDS/Avi), add-on services, VKS updates, package repos,
      Supervisor upgrade; 4.35-4.43 VCF Operations Day-2, reclaim, rightsize,
      what-if, cost, policy, business/operational intent, business apps,
      alerts; 4.44-4.47 Fleet Management scale/upgrade, VCF SSO via Identity
      and Access Management, config drift; 4.48-4.60 NSX Federation,
      components, Edge cluster, T0, VRF, segments, T1, VPC, DHCP, NAT,
      projects/tenancy, integrations, syslog/backup.
    - 3V0-12.26 Advanced VCF 9 Architect. Sections 1-3 are testable: AMPRS,
      requirements/assumptions/constraints/risks, design decisions, VCF
      architecture options, Advanced Services, conceptual/logical/physical
      design, identity, consumption and monitoring strategy.
    - 3V0-13.26 Advanced VCF 9 Support. Only Section 5 is testable (5.1-5.19):
      vSAN/non-vSAN, ESX, vCenter, cluster, VM, Automation, Supervisor/VKS,
      VCF Ops CloudProxy/HA/adapters.
    MQC for all three: multi-region and/or multi-org VCF with vCenter, ESX,
    vSAN, NSX, VCF Identity Broker, VCF Automation, VCF Operations (Logs, Fleet
    Mgmt, Networks) and VKS. Recommended courses: VCF Storage/Automation/
    Operations/Networking/Compute + VKS "Advanced Configuration" (admin),
    "Advanced Design" (architect), "Advanced Troubleshooting" (support).
    Stretch target here: 3V0-11.26 (closest to a product section); 3V0-12.26
    is the design/deploy alternative. The coordinator-supplied 3V0-21.25 and
    3V0-22.25 (domain VCAPs) were not re-fetched in this pass.
    Sources (primary, vendor):
    https://docs.broadcom.com/doc/vmw-certification-paths ;
    https://docs.broadcom.com/doc/vcap-admin-exam-guide ;
    https://docs.broadcom.com/doc/vcap-architect-exam-guide ;
    https://docs.broadcom.com/doc/vcap-support-exam-guide ;
    https://knowledge.broadcom.com/external/article/314608/correlating-vmware-cloud-foundation-vers.html ;
    https://knowledge.broadcom.com/external/article/456708/upcoming-end-of-service-for-vsphere-8-vs.html ;
    https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/release-notes.html
    (+ .../9-1-0-0-release-notes/vcf-91-product-support-notes.html,
    .../vmware-cloud-foundation-bill-of-materials.html,
    .../vmware-cloud-foundation-9-1-2-0-release-notes.html) ;
    https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/release-notes/vmware-cloud-foundation-90-release-notes/platform-product-support-notes.html
    (+ platform-whats-new.html) ;
    https://developer.broadcom.com/xapis/sddc-manager-api/latest/operation-index/ ;
    https://developer.broadcom.com/xapis/vmware-cloud-foundation-api/5.2.1/operation-index/ ;
    https://developer.broadcom.com/xapis/vmware-cloud-foundation-api/5.1.0/operation-index/ ;
    https://developer.broadcom.com/xapis/sddc-manager-api/9.0/tokens/ ;
    https://knowledge.broadcom.com/external/article/385749 ;
    https://knowledge.broadcom.com/external/article/454898
    Target bar: 2V0-17.25 VCP-VCF Admin (VCF 9.0) fully covered; 3V0-11.26
    VCAP-VCF Admin as stretch; 5.x content kept but labelled legacy (EoS
    11 Oct 2027).
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage:
    VCF Installer (only a YouTube title), VCF Operations as a product (0; the
    6 hits are page titles "VCF Operations — ..." and a service name), Fleet
    Management 0, VCF Identity Broker 0, VCF Automation 0 (8 pages say "Aria"),
    Supervisor 0, NSX VPC 0, vSAN ESA 0, VCF Network Gateway 0, vCenter import
    / converge 0, VCF Ops config drift 0 (2 pages mean password/cert drift),
    vLCM images 0, ESX 9 / VCF 9 0, VCF Download Tool 0, cert/exam mention 0.
    Thin: VKS/Tanzu 2, storage policy 2, vSAN OSA 2, stretched cluster 2,
    license 3, compliance 3, NSX Edge 1, VxRail 1, logs/syslog 5, alerts/
    dashboards 5. Well covered (5.x-era): SDDC Manager 22, workload domain 20,
    lifecycle 18, certificate 18, health 18, RBAC/identity 14, password/
    credential 13. Phase B should:
    (1) rebuild deploy/ around the VCF 9 VCF Installer (deployment models,
    JSON spec, depot/Download Tool, converge/import of existing vCenter) and
    move Cloud Builder/workbook/bring-up to a clearly labelled "VCF 5.2
    (legacy, EoS 2027-10-11)" sub-page;
    (2) add VCF Operations fleet management pages (lifecycle, license, cert,
    password, identity/SSO via VCF Identity Broker, drift/compliance → Security
    Posture Management in 9.1, Health & Diagnostics, views/reports/alerts/
    policies);
    (3) add VCF 9 storage (vSAN ESA/OSA, storage clusters, policies,
    stretched), networking (NSX 9 VPC, Edge, T0/T1, VCF Network Gateway),
    Supervisor/VKS and VCF Automation (Provider/All Apps org) content, linking
    to the sibling product sections;
    (4) fix every invented CLI/API item listed above: Bearer token instead of
    basic auth, real endpoint paths, a single sos path, drop vcf-support-bundle
    and the made-up service units;
    (5) replace release-notes.md with the KB 314608 table (5.2.x + 9.0-9.1.2);
    (6) fix the 10 "vSphere 7.x/8.x" Applies-to lines and flesh out the 3
    security stubs;
    (7) add an exam-map page for 2V0-17.25 (aws/evs links here) and 3V0-11.26.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/vsan
  - Audit (2026-11-25): 29 pages, 12,961 lines; 6 subdirs (architecture 7, deploy 1,
    learning-path 1, operations 8, security 5, troubleshooting 5) + index.md and
    release-notes.md at root. "Applies to:" tally: all 29 say 7.x/8.x
    (17 "vSAN 7.x / 8.x", 8 "vSAN 7.x · 8.x", 3 "VMware vSAN 7.x / 8.x", 1 "7.x / 8.x
    (ESA and OSA)"). Version mentions: "vSAN 7" 38, "vSAN 8"/"8.0" 6, 6.x 8; zero
    mentions of vSAN 9 / VCF 9 anywhere. release-notes.md is the template table
    (flagged "Unverified version history"; 5 rows 7.0 U2-8.0 U3, no 9.x; ESA-GA and
    vSAN Max rows not checked this run) and still lists "vSAN SKU: Standard/Advanced/
    Enterprise/Enterprise Plus" (release-notes.md:41-42), which does not match VCF 9
    licensing (vSAN TiB entitlements via VCF Operations, per 9.0 What's New).
    Ops tooling is named "Aria Operations" on 7 pages, "VCF Operations" on 0.
    CLI accuracy, checked against Broadcom ESXCLI reference 7.0.0/8.0.1/8.0.3/9.0.0
    (union of 135 `vsan` commands): 77 occurrences of 26 `esxcli vsan` commands
    exist in none of them, e.g.
    `debug network test` x11 (troubleshooting/common-issues.md:32,125,159,312),
    `storage stats get` x9 (common-issues.md:271; diagnostics.md:271,282,324),
    `debug component list` x8 (common-issues.md:97; diagnostics.md:431,434,437),
    `debug resync throttle get|set` x12 (common-issues.md:186-187;
    operations/procedures.md:612,636,646; operations/cli-reference.md:38-39;
    architecture/resync-mechanics.md:203) - real is `vsan resync throttle get|set`,
    `resync get` x5 (troubleshooting/escalation.md:110,244,313,411),
    `debug object get` x4 (common-issues.md:94; diagnostics.md:33,395;
    operations/health-checks.md:218), `network ipconfig list` x4
    (common-issues.md:322; procedures.md:1304; cli-reference.md:489,651),
    `health summary get` x3 (cli-reference.md:137,434,888),
    `cluster rebalance start|stop|status` (procedures.md:861,878;
    resync-mechanics.md:63,81) - rebalance is PowerCLI Start/Stop-VsanClusterRebalance,
    `storage evacuate` (cli-reference.md:360,421), `perf query` (health-checks.md:316,
    353), `perf restart` (cli-reference.md:927), `health host get` (deploy/index.md:507),
    `debug resync start` (known-issues.md:57), `cluster hcl` (known-issues.md:65),
    `debug object repair` (escalation.md:393), `debug vmdk perf` (escalation.md:420),
    `commands` (diagnostics.md:244), `network tag add` (diagnostics.md:577),
    `storage check` (diagnostics.md:709), `module is available` (procedures.md:1677),
    `storage get` (procedures.md:2071), `object list` (component-states.md:111).
    The KB never uses real 8/9 namespaces: `storagepool` (ESA), `dedup`,
    `encryption`, `iscsi`, `network security`, `datastore`, `debug evacuation precheck`,
    `debug object health summary get`, `resync bandwidth get`.
    PowerCLI, checked against VMware.VimAutomation.Storage 13.5.2 (PSGallery manifest,
    150 cmdlets): not in module - Get-VsanFaultDomainConfiguration, Get-VsanResyncStatus
    (real: Get-VsanResyncingComponent/-Overview), Get-VsanClusterHealthSummary,
    Set-VsanResyncThrottle, Invoke-VsanEncryptionRekey, Invoke-VsanClusterKeyRotation,
    Get-VsanDiskFormatVersion (security/encryption.md:179; operations/scripts.md:844,
    1555; procedures.md:597,640,943,1358,1486,2046,2299,2322; health-checks.md:294,430;
    cli-reference.md:677,683). OK: Get/Set-VsanClusterConfiguration, Get-VsanSpaceUsage,
    New-VsanFaultDomain, Get-VsanView, Get-VsanStat, Get-VsanDisk(Group),
    Test-VsanClusterHealth.
    RVC: KB treats it as "legacy, available" (cli-reference.md:695-697;
    diagnostics.md:810-898) but never states it is deprecated in VCF 9.0. RVC names
    not in Broadcom KB 326527: vsan.health.health_check, vsan.health_check,
    vsan.cluster_list (cli-reference.md:882; real: vsan.cluster_info),
    vsan.test_network_perf, vsan.svg, vsan.debug (component-states.md:59 presents
    it as an esxcli error). Suspect fixes in error tables: `service-control --status
    vmware-rbd` as "RVC service" and `load_vsan_plugin` (diagnostics.md:895,897);
    `systemctl status|restart vsand/vsanvpd/cmmds/hostd` on ESXi hosts (~25 lines,
    e.g. component-states.md:58, procedures.md:351) - not verified, review in Phase B.
    vsantop: 0 mentions.
  - Cert research (2026-11-25): No vSAN-only exam exists. VMware vSAN Specialist
    (5V0-22.21) retired 2023-07-31 (retired list, updated Jul 2025); 5V0-22.23 is
    not listed in the retired PDF and not on the 2026 paths, so not current.
    The 2026 cert paths list a domain track, "VCAP VCF Storage" (Design/Config/
    Troubleshooting courses). Its guide (dated Nov 2026) is Advanced VMware Cloud
    Foundation 9 Storage (3V0-23.25), credential VCAP-VCF Storage: 60 items, pass
    300, 135 min, Pearson VUE, content based on VCF 9. MQC: 12-18 months of vSAN
    including ESA. No section weights are published. Sections and objectives:
    S1 Architectures: 1.1-1.2 HCI vs traditional storage (types, use cases);
    1.3 iSCSI/vSAN/NFS/FC/NVMe use cases.
    S2 Products: 2.1 OSA vs ESA; 2.2 vSAN components; 2.3 principal vs supplemental
    storage in a WLD cluster; 2.4 advanced vSAN features/services; 2.5 datastores
    and datastore clusters; 2.6 storage in a Supervisor context.
    S3 Plan/Design: 3.1 vSAN design for VCF; 3.2 vSAN sizing; 3.3 non-vSAN design.
    S4 Deploy/Configure/Operate: 4.1 vSAN cluster in a WLD; 4.2 stretched cluster in
    a WLD; 4.3 2-node; 4.4/4.10 vSAN Data Protection; 4.5/4.11 WLD on non-vSAN storage;
    4.6 cross-cluster capacity sharing + storage clusters; 4.7 encryption; 4.8/4.17
    File Service + shares; 4.9/4.18 iSCSI target/LUN; 4.12 datastore cluster;
    4.13/4.14/4.19 Day-2 tasks (vSAN, stretched, non-vSAN); 4.15 storage policy;
    4.16 Data Protection recovery plan.
    S5 Troubleshoot: 5.1-5.2 monitor vSAN and non-vSAN storage with VCF tools;
    5.3-5.4 troubleshoot vSAN and non-vSAN storage.
    Baseline: 2V0-17.25 obj 2.3, 4.1 and 4.3 (coordinator-verified; re-confirmed in
    the PDF). Product: VCF 9.0 vSAN What's New covers Live Recovery replication
    (RPO 1 min), licensing via VCF Operations (TiB), stretched compute-only + stretched
    storage clusters, client traffic separation, 500 file shares, Dying Disk Handling
    for cache drives. 9.0 support notes: RVC/rbvmomi deprecated in VCF 9.0 (use
    PowerCLI/DCLI/vCenter UI); OSA hybrid and OSA RDMA to be discontinued.
    ESXCLI 9.0.0 has a `vsan dedup` namespace. Current train is VCF 9.1 (vSAN 9.1.1.0,
    03 SEP 2026). 9.1 adds ESA Auto RAID-6, ESA Global Deduplication (cluster-wide,
    post-process, with encryption), shared storage clusters (OSA+ESA clients),
    stretched storage across vCenters, end-to-end encryption for disaggregated vSAN,
    site maintenance, replication seeding, retention schedules, cyber recovery,
    WSFC/RAC support, and the Native Object Store tech preview in 9.1.1.
    Sources (primary, vendor): docs.broadcom.com/doc/vmw-certification-paths;
    docs.broadcom.com/doc/vmware-retired-exams-certifications-and-badges;
    docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide;
    docs.broadcom.com/doc/storage-guide; TechDocs VCF 9.0 RN whats-new-vsan +
    product-support-notes-vsan; TechDocs VCF 9.1 whats-new-vsan; vSAN 9.1.1.0 RN;
    developer.broadcom.com/xapis/esxcli-command-reference/{7.0.0,8.0.1,8.0.3,9.0.0}/
    namespace/esxcli_vsan.html; knowledge.broadcom.com KB 326527 (RVC); blogs.vmware.com
    vSAN 9.0 announcement; PSGallery VMware.VimAutomation.Storage 13.5.2 manifest.
    Target bar: 3V0-23.25 VCAP-VCF Storage (VCF 9), with 2V0-17.25 obj 2.3/4.1/4.3
    as the floor.
  - Gap vs blueprint (pages mentioning each term, out of 29): Zero coverage: workload
    domain 0, SDDC Manager 0, principal/supplemental storage 0, VCF Operations 0
    (Aria Operations 7), Supervisor/CNS 0, datastore cluster/SDRS 0, vSAN replication/
    Live Recovery 0, global dedup 0, Auto RAID-6 0, storage pool 0 (disk group 24),
    TRIM/UNMAP 0, vsantop 0, Dying Disk Handling 0, traffic separation 0, any 9.x
    version 0. Thin: storage cluster/vSAN Max 2, compute-only/HCI Mesh/cross-cluster
    capacity 3, vSAN Data Protection/snapshots 3, iSCSI 3, data-in-transit 3, RVC 3,
    IOPS limit 2, object space reservation 1, striping 4, 2-node 5, File Services 6,
    data-at-rest 6, vLCM 7, fault domain 8, KMS/key provider 8. Adequate: stretched 18,
    storage policy/SPBM 17, witness 16, FTT 16, PowerCLI 14, ESA 13, OSA 13, dedup 12,
    RAID-5/6 11, compression 10. Phase B should: (1) re-base every page to vSAN 9.x
    (VCF 9.0 exam baseline + 9.1 deltas), with ESA as default and OSA as legacy;
    (2) fix or remove the 26 invented esxcli commands and 7 invented PowerCLI cmdlets
    listed above, and add the real `storagepool`/`dedup`/`encryption`/`iscsi`/
    `network security` namespaces; (3) mark RVC as deprecated in VCF 9.0 and drop the
    invented RVC names; (4) add VCF context pages: WLD vSAN deploy (SDDC Manager
    path to verify), principal vs supplemental storage (NFS/VMFS-FC/NVMe), datastore
    clusters, and Supervisor/CNS storage; (5) add storage clusters (vSAN Max rename
    unverified) + cross-cluster capacity sharing + compute-only stretched;
    (6) add vSAN Data Protection, replication, and recovery plans (obj 4.4/4.10/
    4.16); (7) add procedures for iSCSI targets/LUNs and File Service shares
    (SMB/NFS); (8) rewrite encryption to cover DaR vs DiT, OSA vs ESA flows, and key
    rotation via real commands; (9) cover monitoring with VCF Operations storage, vSAN
    health, vsantop, and proactive tests; (10) redo release-notes.md from TechDocs RNs
    (9.0 through 9.1.1) and drop the SKU glossary entry.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/vsphere-replication
  - Audit (2026-11-25): 27 pages, 5,742 lines, 6 subdirs (architecture, deploy,
    learning-path, operations, security, troubleshooting). "Applies to:" 24x
    "vSphere Replication 8.x", 3x "VMware vSphere 7.x / 8.x". Version mentions are
    8.x only (8.0-8.8, SRM 8.6/8.8); zero 9.x, zero Live Recovery 9.0.3+ or VCF
    Protection and Recovery 9.1. release-notes.md is the template "Unverified
    version history" table; 4 of 5 dates are wrong vs KB 319887 (8.8 is
    2023-09-21, not 2024-Q1; 8.7 2023-04-18; 8.5 2021-10-05; 8.4 2021-03-09).
    Invented or wrong content (Phase B must fix):
    - Ports: architecture/ports.md:30,62 (8043 = admin web UI; vendor: 8043 is
      vCenter->VR and VRMS->VRMS SOAP, 8.x only); :40 (31031 VR appliance->ESXi;
      vendor: ESXi(source)->VR server); :46,64,74 (10443 = VR pairing; vendor:
      Web Client->vCenter/Inventory Service, lists target datastores);
      :47,56,64,65 + how-it-works.md:161,285 + integrations.md:151-152,198 +
      deploy/index.md:62,73 + security/access-control.md:99 +
      security/encryption.md:35 (44046 = VRA<->VRA management/pairing or
      ESXi->ESXi fallback; 44046 is not in Broadcom's 8.x/9.0 port table); 32032
      (Enhanced, encrypted) and 902 (NFC) are absent.
    - REST: no API_VERSION segment and invented endpoints:
      security/authentication.md:95 (/api/rest/vr/authentication/token; vendor:
      POST /api/rest/vr/{ver}/session + x-dr-session header);
      security/encryption.md:101 (/api/rest/vr/ssl/certificate); .../vr/health
      and /vr/deployment (deploy/index.md:680, cli-reference.md:213,216,
      health-checks.md:63, diagnostics.md:179); :8043/api/sites, /api/vms,
      /api/health, /api/config/site, /api/vrs/instances (deploy/index.md:369,603,
      636; integrations.md:53; how-it-works.md:344,426). integrations.md:114
      ("SRM talks to VR only via VRA REST on 8043") is not verified.
    - PowerCLI: deploy/index.md:478 Get-VmReplication does not exist; real module
      is VMware.Sdk.Vr (Connect-VrServer, Invoke-Vr*/Initialize-Vr*); 0 pages.
    - RPO/MPIT: faq.md:28 and deploy/index.md:415 ("minimum 5 minutes") are
      outdated (1 min with Enhanced + ACC/SRM subscription);
      how-it-works.md:172 increment rule (5-min steps to 1 h, then 1 h) not
      verified; backup-restore.md:92 and how-it-works.md:223 "Default: 3
      instances" not verified. Instances 1-24 (deploy/index.md:417) is correct.
    - Compression: procedures.md:45 says CPU cost on the VRS; vendor says source
      ESXi compresses and the target ESXi decompresses.
    - Encryption: encryption.md:49,52 + learning-path/index.md:71 "AES-256,
      5-10% CPU" not verified; vendor states TLSv1.2 with mutual cert auth
      (source ESXi <-> target VR server), mandatory for Enhanced.
    - Roles/services: learning-path/index.md:35 calls VRA an "agent on ESXi";
      deploy/index.md:687,703 "hms.service - Hybrid Management Service" vs
      :313 "vSphere Replication Management Service" (inconsistent; systemd unit
      names not verified). Vendor model: one VR appliance per vCenter (VRMS +
      embedded VR server + vPostgres + Site Recovery UI + VAMI), optional
      additional VR servers, VR agent on ESXi.
  - Cert research (2026-11-25): No current or retired Broadcom exam centres on
    vSphere Replication. Certification paths PDF (2026) lists VCP-VCF Architect
    2V0-13.25, VCP-VVF Admin 2V0-16.25, VCP-VCF Admin 2V0-17.25, VCP-VVF Support
    2V0-18.25, VCP-VCF Support 2V0-15.25, domain VCAPs (VKS, Automation,
    Operations, Storage, Networking) and "VCAP VCF AI Resilient Infrastructure
    Coming Soon"; 0 hits for replication/recovery/SRM/disaster. 2V0-17.25 and
    2V0-16.25 guides: 0 hits (only "Resilience and Data Availability in vSAN").
    Retired list (updated July 2025): 0 hits. Lifecycle: VR 9.0 (2024-03-19)
    through 9.0.2.3 (2025-11-28) standalone; VMware Live Recovery appliance
    9.0.3 (2025-06-17, pulled) / 9.0.4 / 9.0.5 / 9.0.5.1 (2026-04-20) bundles VR
    + Live Site Recovery + vSAN DP; renamed VCF Protection and Recovery 9.1
    (2026-05-12), latest 9.1.2.0 (24 NOV 2026). Standalone VR/SRM appliances
    are deprecated in 9.1; VR 9.0.3+ supports only Enhanced replication; 9.1.x is
    the final release with MPIT for vSphere Replication. VR supports N-1 pairing.
    Fallback bar = Broadcom vSphere Replication 9.0 Administration TOC (verified)
    plus Protection and Recovery 9.1 replication chapters. Overlap with srm item:
    converged appliance, pairing, Site Recovery UI, reprotect, licensing.
    Sources (primary, vendor):
    https://docs.broadcom.com/doc/vmw-certification-paths
    https://docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide
    https://docs.broadcom.com/doc/vmware-vsphere-foundation-administrator-exam-guide
    https://docs.broadcom.com/doc/vmware-retired-exams-certifications-and-badges
    https://knowledge.broadcom.com/external/article?articleNumber=319887
    https://knowledge.broadcom.com/external/article/426655/build-numbers-and-versions-of-vmware-liv.html
    https://knowledge.broadcom.com/external/article/408127/steps-to-converge-to-vmware-live-recover.html
    https://knowledge.broadcom.com/external/article/444864/vcf-protection-and-recovery-91-transitio.html
    https://knowledge.broadcom.com/external/article/312798/port-numbers-that-must-be-open-for-vsphe.html
    https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0.html
    (+ 22 child pages under .../9-0/vr-help-plug-in-9-0/: administration,
    appliance components, how VR works, compression, system requirements,
    licensing, operational limits, install prep, additional VR servers,
    configure-a-replication, RPO, retention policy, MPIT, seeds, enhanced
    replication, network encryption, encrypted VMs, REST API list, REST site
    pairing)
    https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-1.html
    https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1.html
    https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/release-notes/protection-and-recovery-9120-release-notes.html
    https://blogs.vmware.com/PowerCLI/2023/06/managing-srm-and-vr-with-powercli-13-1.html
    Target bar: no exam; vendor-guide expert bar = VR 9.0 Admin guide TOC
    (install/pair, configure/reconfigure, RPO+MPIT, seeds, Enhanced vs legacy,
    encryption, compression, recovery, REST/PowerCLI, troubleshooting) re-based
    on Live Recovery 9.0.4+ / VCF Protection and Recovery 9.1.
  - Gap vs blueprint (pages mentioning each term, out of 27): Zero coverage:
    Enhanced replication, legacy replication, port 32032, 1-minute RPO,
    retention policy, MPIT deprecation, additional VR server, embedded vPostgres,
    NFC/902, VCF Protection and Recovery, convergence/unified appliance,
    x-dr-session/API version, VMware.Sdk.Vr/Connect-VrServer, vSAN snapshots and
    replication/vSAN DP, Storage DRS, TRIM/UNMAP. Thin: Live Recovery 1, cloud
    replication/Cyber Recovery 1, licensing 1, reprotect 1, network encryption 2,
    encrypted VMs 2, N-1 interop 2, Site Recovery UI 3, quiescing 4, MPIT 5,
    traffic isolation 5, compression 6, seeds 6. Covered: /api/rest/vr 8 (mostly
    wrong paths), VRMS 10, VAMI 5480 14. Phase B should: re-base the section on
    VR 9.0.x -> Live Recovery 9.0.4+ -> VCF Protection and Recovery 9.1 with a
    lifecycle page; rewrite ports.md and every port table from KB 312798; add an
    Enhanced vs legacy replication page (32032, direct host data path, mandatory
    TLS, 1-min RPO licensing, 9.0.3+ Enhanced-only); fix RPO/MPIT pages (24
    cap, retention math, MPIT final-release notice); replace invented REST and
    PowerCLI with /api/rest/vr/{ver}/session + x-dr-session and VMware.Sdk.Vr;
    correct appliance roles; replace release-notes table with KB 319887 builds.
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.
- [x] virtualization/vmware/products/vxrail
  - Audit (2026-11-25): 74 pages, 15,433 lines, 19 subdirs (operations 17,
    troubleshooting 11, hardware 7, lifecycle 7, vxrail-manager 7, architecture 6,
    security 5, 12 single-page dirs). "Applies to:" 36x "VxRail 7.x · 8.x",
    33x "VxRail 7.x / 8.x", 4x "Dell VxRail 7.x / 8.x", 1x "vSAN 7.x / 8.x".
    Version mentions skew old: 7.0.510 (13), 7.0.401 (11), 8.0.210 (6),
    8.0.200 (5), 8.0.300 (2); zero pages mention VxRail 9.x. Hardware is
    14G-only (E560, G560F); zero 16G models. release-notes.md carries the
    "Unverified version history" table (8.0.300/8.0.200/8.0.100/7.0.481/
    7.0.450 with quarters, all unverified; no 8.0.3xx later builds, no 9.x).
    integration/index.md:4,9 says "Dell EMC CloudIQ" (now Dell AIOps).
    Invented or unsupported CLI/API content (checked against Dell's own public
    API SDK dell/ansible-vxrail-utility 2.9.0 = VxRail 8.0.360, the Dell
    ansible-vxrail collection, and Dell/Broadcom KBs):
    - No `vxm-cli` tool found in any Dell source: cli-reference/index.md:251,255
      (`/opt/vmware/marvin/bin/vxm-cli`), scripts/index.md:1000,1010,1014.
    - The VxRail Manager services are `vmware-marvin` and `runjars` (Broadcom KB
      422437). `systemctl status/restart mystic` is invented:
      troubleshooting/common-issues.md:122-149, troubleshooting/diagnostics.md:30.
      `mystic` is the SSH user, not a service.
    - Logs: Dell KB 000190671 lists `/mystic/generateLogBundle.py -v`, output in
      /tmp/mystic/dc/ and the log /var/log/mystic/dc.log. /var/log/mystic/web.log
      appears in a search snippet of Dell KB 000213643, but that KB was not
      fetched. The KB's mystic.log, lcm.log and access.log are
      unverified: troubleshooting/diagnostics.md:109-163,461-463,480;
      common-issues.md:331,339. generateLogBundle.py appears on zero pages.
    - Auth: the Dell SDK uses HTTP basic auth only. The `/rest/vxm/v1/tokens` POST
      with an X-AUTH-TOKEN/Bearer JWT is invented: architecture/integrations.md:
      63-80.
    - Paths missing from the Dell SDK's 201 public paths: /v1/system/credentials/
      mystic (deploy/index.md:553), /v1/system/user/password
      (security/authentication.md:45, hardening.md:51), /v1/system/certificate[s]
      [/csr] (security/encryption.md:302,349; operations/procedures.md:928,941;
      real: /v1/certificates/csr, /v{1-3}/certificates/import-vxm),
      /v1/support/bundle[/status|/download] (troubleshooting/diagnostics.md:40,
      399-442; operations/cli-reference.md:106,279-302; real: /v1/support/logs,
      /support/logs/{logId}/download), /v1/support-assist/status
      (security/hardening.md:427; real: /v{1-3}/callhome/*), /v1/plugin/register
      (troubleshooting/common-issues.md:178), /v1/lcm/upgrade/plan
      (common-issues.md:240,287), /v1/lcm/bundle and /v1/lcm/precheck/status
      (operations/install-upgrade.md:106,190; operations/cli-reference.md:104-105,
      194,199; real: /v1/lcm/upgrade/upload-bundle, /v{1,2}/lcm/precheck),
      /v1/system/alerts and /v1/system/health (cli-reference/index.md:70,78;
      scripts/index.md:108,887).
    - The KB's real paths: /v1/system, /v1/cluster, /v1/hosts, /v1/lcm/upgrade
      (the SDK has v1 to v9), /v1/cluster/expansion and /v1/requests/{id}. The
      request bodies and outputs for them (operations/procedures.md:315-330,
      with a made-up expansion_id) are unverified.
    - `Get-VxRail`/`Invoke-VxRailApi` (scripts/index.md:70,840) are local
      wrapper functions, not Dell cmdlets. The Swagger UI/spec at
      /rest/vxm/api-doc(.html|/vxrail_public_api.yaml) appears on zero pages.
    - lifecycle/rollback-planning.md is titled "rollback" but its diagram (:17-37)
      is a node-replacement flow. Dell KB 000310965 says an updated cluster
      "can't be downgraded".
  - Cert research (2026-11-25): Dell Proven Professional lists three current
    VxRail exams plus one achievement. D-VXR-OE-02 "VxRail Operate" (marketed as
    Operate v3; live since 2026-08-07, replacing D-VXR-OE-01 Operate v2, which
    retired 2026-08-06 per the OE-01 page notice): Management 30% (add/replace/
    remove nodes; create/manage VMs; manage VxRail operations), Maintenance &
    Monitoring 34% (software updates via VxRail Manager; backup of VxRail
    components; REST API tasks; cluster monitoring/health checks),
    Troubleshooting 36% (generate/collect logs; verify network connectivity/
    config; respond to VxRail and vSAN alarms; replace failed components). The
    overview also names node expansion/replacement, vSAN policy mgmt, network
    config, certificates, passwords, Secure Connect Gateway (SCG) and capacity
    monitoring. D-VXR-DY-02 "VxRail Deploy": Pre-deployment 30% (node discovery
    prep, customer-managed vCenter prep, requirements, pre-install validation
    errors), Deployment 40% (method choice, deploy, node expansion, vSAN errors,
    iDRAC node/disk health, troubleshoot), Post-deployment 30% (validation,
    software upgrade, SCG setup, file-based backup, failed expansion). D-VXR-DS-01
    "VxRail Design": Requirements 20%, Design 60% (Live Optics, VxRail Sizer,
    EIPT, data protection/HA), Post-design 20% (VxRail Configuration Portal).
    D-VCFVXR-A-01 "VCF 5 on VxRail Implementation and Upgrade" is an achievement
    (web-based, single 100% topic list, VCF 5/vRLCM-era). All three exams: English
    and French, proctored via Pearson VUE/OnVUE, practice tests offered.
    Question count, duration, passing score and the v3 recommended-training list
    are NOT shown on the pages, and no D-VXR-OE-02 description PDF was found
    (likely names returned 404). The prior OE-01 PDF (2024) listed VxRail 8.0,
    vSphere/vSAN/vCenter 8.0, the REST API at 10%, and courses ESCPXD06622,
    ESCPXD06623 and ESCPXD05505. Product state: Dell's doc list has VxRail 9.x.x
    and 8.0.x lines, "VCF 9.x on Dell VxRail 9.x.x" release notes and support
    matrix (login-gated), and 16G models VE-660, VE-6615, VP-760, VS-760, VP-7625,
    VD-4000r/z/w and VD-4510c/4520c. Broadcom KB 450374 says vSphere 9.1 (VxRail)
    to VCF 9.1 (VxRail) needs VxRail Manager 9.1+ and a Dell RPQ. Dell KB
    000310965 (modified 2026-05-06) says 8.0.x to 9.0 needs a VCF/VVF
    subscription on every node, and perpetual licences do not entitle the 9.0
    update. The exact latest build numbers are not verified (release notes need a
    login). Overlap: the 2V0-17.25 VCF 9.0 Administrator blueprint was not
    re-fetched in this run. The vSAN content (policies, health, ESA, stretched
    cluster) is shared with the KB vsan/vcenter sections and should be cross-linked
    there, not duplicated.
    Sources (primary, vendor):
    https://learning.dell.com/content/dell/en-us/home/certification-overview/certificationandbadges.html
    https://learning.dell.com/content/dell/en-us/home/certification-overview/available-exams.html?exam=D-VXR-OE-02
    ...available-exams.html?exam=D-VXR-DY-02 ; ?exam=D-VXR-DS-01 ;
    ?exam=D-VCFVXR-A-01 ; ?exam=D-VXR-OE-01 (retirement notice) ; ?exam=D-VXR-DY-01
    https://learning.dell.com/content/dam/dell-emc/documents/en-us/DellVxRailOperatev2ExamDescription.pdf
    https://www.dell.com/support/manuals/en-ca/vxrail-software/vxr_p_vxrail-doc-list-doc/?lang=en-us
    https://www.dell.com/support/kbdoc/en-gp/000310965/vxrail-licensing-implication-when-upgrading-from-vxrail-8-0-x-to-9-0-x
    https://www.dell.com/support/kbdoc/en-my/000190671/dell-vxrail-how-to-collect-vxrail-appliance-log-bundle-on-vxrail-4-7-x-and-7-x
    https://knowledge.broadcom.com/external/article/450374/transitioning-from-vsphere-91-vxrail-to.html
    https://knowledge.broadcom.com/external/article/422437/vxrail-managers-marvin-and-runjars-servi.html
    https://knowledge.broadcom.com/external/article/384807/get-api-restvxmv1system-failing-with-acc.html
    https://github.com/dell/ansible-vxrail-utility (git clone, 2025-08-25, SDK 2.9.0)
    https://github.com/dell/ansible-vxrail (git clone, 2025-08-25, VxRail 8.0.360)
    Target bar: D-VXR-OE-02 VxRail Operate (admin level). DY-02 is secondary for
    deploy pages. DS-01 is out of scope beyond a design-tools stub.
  - Gap vs blueprint (pages mentioning each term, out of 74): Zero coverage:
    VxRail 9.x / VCF 9 on VxRail (0), VVF (0), 16G models VE-660/VP-760/VE-6615/
    VP-7625/VD-4000 (0), Dell AIOps (0), VxRail Configuration Portal (0), vLCM
    mode (0 by "vLCM"), LCM advisory report/online updates (0), Swagger
    api-doc (0), dynamic/satellite nodes (0), generateLogBundle.py (0), Live
    Optics/Sizer/EIPT (0). Thin: VCF (3), SCG / Secure Connect Gateway (1;
    SupportAssist 14 is the old name), vmware-marvin/runjars (1), node removal
    (3), customer-managed vCenter (3), node discovery/RASR (4), power control/
    shutdown (5), vSAN ESA (2), 2-node (3), Ansible (1). Covered: iDRAC 35,
    certificate 27, health check 26, alarm/event 21, REST API 19, expansion 19,
    SolVe 19, password 19, mystic 19 (mostly wrong service usage), stretched/
    witness 9, storage policy 9, file-based backup ~10. Phase B should:
    (1) delete or rewrite every invented CLI/API item listed above (vxm-cli,
    mystic service, /v1/tokens bearer auth, about 15 non-existent paths), using
    the Dell SDK path list (.cache/cert-phase-a/vxrail/sdk_paths.txt) and the
    on-box /rest/vxm/api-doc as the reference, and teach API versioning (v1 to v9
    lcm/upgrade, v1 to v16 hosts). (2) Re-baseline "Applies to" to VxRail 8.0.x
    / 9.x, add 9.x and VCF 9 on VxRail plus the licensing/RPQ constraints, and
    replace release-notes.md with a sourced or explicitly empty table.
    (3) Add 16G hardware. (4) Add OE-02 domain pages: node add/replace/remove,
    LCM via VxRail Manager (vLCM mode, advisory report, online bundles), file-based
    VxM backup/restore, log collection (UI + generateLogBundle.py), alarms/event
    codes, failed-component replacement, SCG, password/certificate rotation and
    cluster shutdown. (5) Rename CloudIQ to Dell AIOps. (6) Fix the
    rollback-planning page mismatch. (7) Add a DY-02 deploy path (Configuration
    Portal, node discovery, customer-managed vCenter prep, pre-install
    validation errors).
  - site_audit (2026-11-25): 72/72 clean (full run, 72 checks; one run covered these 15
    items, none touched docs/). Queue file only.

## Phase B+ (not queued yet)

Gap analysis, content fill, practice questions, labs, tutorials, etc. — queued once
Phase A is far enough along to know what's actually being targeted per section. Don't
jump ahead of Phase A.

## Phase B1 — accuracy fixes (started 2026-11-25)

User decision 2026-11-25: fix accuracy before adding exam content. For each section, use
its Phase A entry above as the defect list. Rules:
- Wrong with a verified vendor equivalent -> replace it (cite the source in the commit or
  a page "Sources" line).
- Invented / wrong with NO verified replacement -> remove it; leave a one-line pointer to
  the real vendor doc (a URL actually fetched). Nothing known-wrong stays on the page.
- Stale versions: update "Applies to:", "current recommendation" lines, version tables and
  release-notes.md to verified current data (keep older versions labelled as legacy).
- Removing a bash block removes its output block too; a corrected command keeps an output
  block that is either vendor-documented output or a short labelled "see vendor doc" note
  (Check 55). Never invent output.
- Accuracy only: no new exam-coverage pages yet (that is Phase B2).
- Each class of verified-invalid command/path goes into scripts/known_invalid_commands.py
  so site_audit Check 73 keeps it from coming back.
Batches of ~5 sections per run (user decision); audit 100% before each commit.

- [x] virtualization/vmware/products/nsx
  - B1 (2026-11-25): accuracy fixes applied and vendor-verified; rules in scripts/known_invalid_commands.py; audit 73/73. Follow-up: illustrative sample output under already-valid commands not yet swept.
- [x] virtualization/vmware/products/esxi
  - B1 (2026-11-25): accuracy fixes applied and vendor-verified; rules in scripts/known_invalid_commands.py; audit 73/73. Follow-up: illustrative sample output under already-valid commands not yet swept.
- [x] virtualization/vmware/products/vcenter
  - B1 (2026-11-25): accuracy fixes applied and vendor-verified; rules in scripts/known_invalid_commands.py; audit 73/73. Follow-up: illustrative sample output under already-valid commands not yet swept.
- [x] virtualization/vmware/products/vsan
  - B1 (2026-11-25): accuracy fixes applied and vendor-verified; rules in scripts/known_invalid_commands.py; audit 73/73. Follow-up: illustrative sample output under already-valid commands not yet swept.
- [x] storage/products/netapp/ontap
  - B1 (2026-11-25): accuracy fixes applied and vendor-verified; rules in scripts/known_invalid_commands.py; audit 73/73. Follow-up: illustrative sample output under already-valid commands not yet swept.
- [x] automation/ansible
  - B1 (2026-11-28): accuracy fixes applied; agents checked against vendor docs, coordinator re-checked a sample of rules per section on vendor pages; rules in scripts/known_invalid_commands.py. Follow-up: items listed as unverified in the change report, and sample output under already-valid commands.
- [x] automation/github-actions
  - B1 (2026-11-28): accuracy fixes applied; agents checked against vendor docs, coordinator re-checked a sample of rules per section on vendor pages; rules in scripts/known_invalid_commands.py. Follow-up: items listed as unverified in the change report, and sample output under already-valid commands.
- [x] automation/powershell
  - B1 (2026-11-28): accuracy fixes applied; agents checked against vendor docs, coordinator re-checked a sample of rules per section on vendor pages; rules in scripts/known_invalid_commands.py. Follow-up: items listed as unverified in the change report, and sample output under already-valid commands.
- [x] automation/python
  - B1 (2026-11-28): accuracy fixes applied; agents checked against vendor docs, coordinator re-checked a sample of rules per section on vendor pages; rules in scripts/known_invalid_commands.py. Follow-up: items listed as unverified in the change report, and sample output under already-valid commands.
- [x] automation/terraform
  - B1 (2026-11-28): accuracy fixes applied; agents checked against vendor docs, coordinator re-checked a sample of rules per section on vendor pages; rules in scripts/known_invalid_commands.py. Follow-up: items listed as unverified in the change report, and sample output under already-valid commands.
- [x] backup/products/commvault
  - B1 (2026-11-28): accuracy fixes applied; agents checked against vendor docs, coordinator re-checked a sample of rules per section on vendor pages; rules in scripts/known_invalid_commands.py. Follow-up: items listed as unverified in the change report, and sample output under already-valid commands.
  - B2 (2026-12-31): added plans, workloads, cyber resilience, and a certification map. Facts read in
    Commvault's 11.44 guides, with a source link per section. Not run on a real CommCell. Commvault
    still publishes no exam objectives; the course portal needs a sign-in, so the map follows the
    public course catalog. Not covered: Clumio, Storage Accelerator, Arlie, Indexing Advanced, SaaS
    menus, Google Workspace, SAP HANA, Nutanix, AWS and Azure machines. The 11.44 guides disagree on
    menu names (Manage > Plans or Policy > Plans; Backup destinations or Storage policies).
- [x] backup/products/netbackup
  - B1 (2026-11-28): accuracy fixes applied; agents checked against vendor docs, coordinator re-checked a sample of rules per section on vendor pages; rules in scripts/known_invalid_commands.py. Follow-up: items listed as unverified in the change report, and sample output under already-valid commands.
  - B2 (2026-12-30): added policies and lifecycle policies, jobs and images, tuning, detection,
    WORM and isolation, and the COH-284 exam map. Facts read in Cohesity's 11.3 guides, with a
    source link per section. Not run on a real NetBackup server. Exam page checked again the same
    day; the domain weights are from the 9-2025 guide. Not covered: appliances (COH-285, guides
    not on docs.cohesity.com), disk staging, universal shares, Snapshot Manager, frozen tapes.
    The 11.3 guides disagree on SIZE_DATA_BUFFERS for Windows (bpsetconfig or touch file).
- [x] backup/products/veeam
  - B1 (2026-11-28): accuracy fixes applied; agents checked against vendor docs, coordinator re-checked a sample of rules per section on vendor pages (plus all 28 Veeam cmdlets); rules in scripts/known_invalid_commands.py. Follow-up: items listed as unverified in the change report, and sample output under already-valid commands.
  - B2 (2026-12-30): added backup methods, NAS/agents/plug-ins, Veeam ONE, Recovery Orchestrator
    and DataLabs, malware detection, and the VMCE+ v13 exam map. Facts read in Veeam's guides,
    with a source link per section. Not run on a real Veeam server. Not covered in depth: CDP
    policies, plug-in setup step by step, Orchestrator plan steps, and Veeam ONE sizing.
- [x] cloud/aws
  - B1 (2026-11-28): accuracy fixes applied; agents checked against vendor docs, coordinator re-checked a sample of rules per section on vendor pages; rules in scripts/known_invalid_commands.py. Follow-up: items listed as unverified in the change report, and sample output under already-valid commands.
- [x] cloud/aws/evs
  - B1 (2026-11-28): accuracy fixes applied; agents checked against vendor docs, coordinator re-checked a sample of rules per section on vendor pages; rules in scripts/known_invalid_commands.py. Follow-up: items listed as unverified in the change report, and sample output under already-valid commands.
- [x] cloud/azure
  - B1 (2026-11-28): every `az` command and option checked against Microsoft's CLI reference
    (names, options, required options); health scripts no longer report success when Azure
    queries fail; retired services updated (Update Management, MMA, ID Protection risk
    policies, NSG flow logs, Basic SKUs, ADE, State Configuration). Rules in
    scripts/known_invalid_commands.py. Not run against a live Azure subscription. Follow-up:
    release-notes.md table still unverified; sample output under already-valid commands,
    PowerShell/KQL blocks, "Azure AD" naming, SVG text, and whether `security assessment
    create` really exempts built-in recommendations.
- [x] compute/linux
  - B1 (2026-11-29): targeted review, not a line-by-line check. All 243 bash blocks pass
    `bash -n` (placeholders substituted); config and PowerCLI blocks relabelled. Fixed unsafe
    find/rm cleanup, PAM (authselect), sudo rules that give full root, SSH lockout risk, LUKS
    header and dd warnings, Veeam install steps, sos report, and release versions. Commands
    were not run on live RHEL or Ubuntu systems. Follow-up: RHEL 10 and Ubuntu 26.04 checks
    (the "Applies to" lines are unchanged), command options, other hand-edited system-auth
    snippets, veeamconfig and recovery-media commands, known-issues rows, mcelog, sample
    output, SVG text.
- [x] compute/linux/mysql
  - B1 (2026-11-29): targeted review against the MySQL 8.4 manual. Replaced the lag alert,
    which missed stopped replicas (tested with fakes: healthy, late, stopped, server down, not
    configured). Fixed unsafe innodb_force_recovery, replication-skip, GRANT ALL and chmod
    advice, features removed in 8.4/9.0, the 8.0 install package, and release data. The backup
    script was fixed in a03e206eb4. Not run on a live MySQL or MariaDB server. Follow-up:
    move the PostgreSQL and SQL Server content out of mysql/operations (health-checks,
    backup-restore); split out MariaDB; check every command on 8.4 and 9.7; sample output;
    XtraBackup versions; pt-table-sync safety; SVG text.
- [x] compute/linux/postgresql
  - B1 (2026-11-29): targeted review against the PostgreSQL manual. Replaced the lag alert
    (silent when the server was down, the replica was disconnected or it was no longer a
    replica; false alarm when the primary was idle). Script logic tested with fakes; the SQL
    has NOT been run on a real server. Fixed VACUUM FULL advice for full disks, the `trust`
    login fix, the false PG 17 TDE claim, archive overwrites, backwards autovacuum advice,
    forced Patroni failover, index queries, recovery.conf and release data. Also fixed
    copies of shared advice in the MySQL and SQL Server pages. The backup script was fixed
    in a03e206eb4. Follow-up: run the new SQL on PG 15-19; move or merge the copied
    MySQL/PostgreSQL/SQL Server content; update installs to a newer major version (they
    use 16, still supported); pg_upgrade steps, sample output, pt-table-sync, SVG text.
- [x] compute/windows-server
  - B1 (2026-11-29): targeted review against Microsoft docs. **No PowerShell or batch code
    was run** (no PowerShell on this Mac; a portable download was blocked by the permission
    check). Fixed the W32Time service name, the all-RAW-disks command, the RC4/DES cipher
    steps, Windows LAPS commands, the RDP lockout risk, event log queries, the "$Server:"
    parse error, certificate and service monitor failure handling, and batch exit codes.
    Also fixed "$_:" in automation/powershell, and the SQL Server backup script (it could
    delete old backups after a failed backup). Follow-up: run these scripts on a test
    Windows server, and check whether the old cipher steps created the wrong keys;
    Windows Server 2025 pass ("Applies to" unchanged); Get-EventLog
    in active-directory and sql-server (AD pages also mix "Directory Service" and
    "Directory Services"); New-Item -Force on registry keys; PowerCLI module name;
    sample output; SVG text.
- [x] compute/windows-server/active-directory
  - B1 (2026-11-29): targeted review against Microsoft docs. **Nothing was run on a domain
    controller.** Removed -authSysvol from the non-authoritative restore. Fixed restores
    that brought back every match, the one-block SYSVOL migration (the last stage can't be
    undone), FSMO seizure and metadata cleanup, repadmin /P (pushes outward), dcdiag
    /test:all, plaintext DC passwords, the event log name ("Directory Service"; confirm on a real DC), and schema and functional-level
    data. Follow-up: test all recovery steps in an isolated lab, including the
    authoritative restore; Server 2025 pass; check other AD cmdlets, the stale-account
    reports and GPO link script; SVG text.
    **Site-wide:** replace passwords typed into examples (ConvertTo-SecureString "...").
    Found in vmware (vcenter, horizon, service-accounts), cyberark, ldap-integration,
    security-monitoring, certificates, ldap/binds, snapcenter and automation/powershell.
- [x] compute/windows-server/sql-server
  - B1 (2026-11-29): targeted review against Microsoft docs. **No SQL or PowerShell was
    run.** Fixed the blocking alert (EXEC can't take an expression), availability group
    queries that use columns the view doesn't have, file-space queries, forced failover,
    TDE key backup order, restore tests that used REPLACE, event log queries, example
    passwords and release data. Fixed shared copies in the MySQL and PostgreSQL pages, plus
    the PostgreSQL promote steps (trigger file removed in 16; fence the old primary first).
    The backup script was fixed in 3b6d48dc2f. Follow-up: run every query and alert on a
    test instance, including Database Mail and an availability group; confirm event log
    source names (especially for named instances); SQL Server 2025 pass; move the copied
    MySQL/PostgreSQL content; Get-EventLog in two linux runbooks; SVG text.
- [x] itsm/confluence
  - B1 (2026-11-29): targeted review. The database backup never created a file (a comment
    after "\\" ended the command early) but printed success and deleted old backups; also
    fixed on 2 Nutanix pages, with a site-wide rule. Replaced the restore and rollback
    steps that deleted the live database or install before checking the backup, the
    page cleanup script (endless loop when Confluence was down; deletes are now from a
    reviewed CSV), and the bcrypt password reset. Audit scripts now stop on errors.
    Backup, restore, rollback, cleanup and audit-export logic tested with fakes; **not run
    on a real Confluence or PostgreSQL server**. Follow-up: full restore test;
    check REST paths (permission audit, plugins, CQL) and token rotation on 10.x/11.x;
    plugin cache path; curl -u admin:password examples; split Cloud from Data Center
    ("Applies to" says both); Nutanix ncli syntax; SVG text.
- [x] itsm/git
  - B1 (2026-11-29): targeted review. The secret scanner marked every repo clean (invalid
    regex hidden by 2>/dev/null, and its count was lost in a pipeline). Replaced and tested
    with real Git: deleted, merge-commit, bare, normal-clone and unreadable repos; the
    report never includes secrets. Also fixed and tested: GitLab clones skipped when names
    repeat, the backup check ignoring bad packs, and webhook status codes. Fixed from the
    docs, NOT run: history rewrites (git-filter-repo not installed), GitLab restore order,
    mirror warnings and credential advice. Follow-up: run those on test systems; check
    other Git/GitLab/GHES commands, LFS audit script (gawk only), GHES backup-utils
    status; sample output; SVG text.
    Also fixed the PowerStore snapshot cleanup (always reported "Deleted: 0" and ignored
    failed deletions; tested with fakes). For the powerstore item: check whether
    /volume_snapshot is a real API path, and remove curl -k.
- [x] itsm/jira
  - B1 (2026-11-29): targeted review. Replaced the snapshot backup (it archived an empty
    folder and left the snapshot behind), log rotation that sent HUP to Java (which starts
    a shutdown), bulk changes that ran by default and hid failures, the stale report that
    always failed, and restore and rollback steps that deleted live data before checking
    the backup. Removed an unverified XML backup API call. Script logic tested with
    fakes; **not run on a real Jira, PostgreSQL or LVM server**, and the logrotate
    change was checked against docs only. Follow-up: full restore test; check REST paths
    (plugins, reindex) and paging on 10.3/11.3; index path and cluster reindex steps;
    MySQL requirements; split Cloud from Data Center; sample output; SVG text.
- [x] itsm/servicenow
  - B1 (2026-11-29): targeted review against ServiceNow's docs (Brazil, read from the
    ServiceNow/ServiceNowDocs GitHub repo). Fixed bulk close (bad date filter; ServiceNow
    ignores invalid conditions by default) and the same risk in temporary admin cleanup;
    glide.basicauth.required advice (it was backwards); MID Server firewall rule that
    dropped all other outbound traffic; MID status, export, import and work note scripts
    that hid failures; CLI commands that are not built in. Also fixed the Jira firewall
    rules, missed in the Jira review (they blocked SSH). New REST scripts tested with
    fakes; **nothing run on a real instance, and the server-side JavaScript was not
    run**. Follow-up: other property names, tables and fields in security/ (cookies, SSL
    check, sys_ip_range, syslog_transaction, encryption_type, CredentialResolver); MID
    Server file paths; procedures/ curl calls (no -f); OAuth password grant example;
    decommission steps (check backups and IDs before deleting); curl -k; emergency-change
    and emergency-changes duplicates; supported releases; sample output; SVG text.
- [x] san/brocade/fabric-os
  - B1 (2026-11-29): targeted review against the 9.2.x command reference and the 10.0.1
    release notes. Fixed health, ISL, zoning audit and backup checks that could report
    success after a failure (the health check also cleared port counters); invalid backup
    and restore commands; restore steps (disable, reboot, existing zoning, Virtual Fabric
    file); firmware `-s`, wrongly called non-disruptive; default zone, `cfgdisable`,
    `cfgsave` and `cfgdelete` advice. Scripts tested with fakes, and the zoning audit on
    Broadcom's sample output; **nothing run on a real switch, and the Ansible change was
    not run**. Follow-up: the batch and PowerShell scripts; other sample output and error
    tables; RADIUS/TACACS+ pages for 10.x (both block the upgrade); restore order on
    Virtual Fabrics; 10.x command differences; SVG text. Host-key checks are also turned
    off on MDS, DCNM, Ceph and NetApp pages (NetApp is outside this batch).
- [x] san/brocade/sannav
  - B1 (2026-11-29): targeted review against the 3.0.1 release notes, user guide,
    install guide and REST API guide. Replaced the sannav and sannav-admin commands
    (3.0.x uses sannavcc) and the /rest/ API paths (now /external-api/v1/). Replaced
    the zone export, which saved errors and still deleted old exports, with snapshots
    that stay in SANnav. Fixed the firmware check, which read Fabric OS patch letters as
    pre-releases. Rewrote backup, restore, rollback, OS update and upgrade path advice.
    Scripts tested with a fake API; **nothing run on a real SANnav server, and TLS
    was not tested**. Follow-up: "Applies to" labels (23 say FOS 9.x); log paths and
    service names; keytool/cacerts steps in security/authentication; other web
    interface menu names; ports and architecture (Podman); sample output; SVG text.
- [x] san/cisco/cisco-dcnm
  - B1 (2026-11-29): targeted review. Added end-of-support warnings (11.5: 2026-04-30;
    11.0-11.4: 2025-10-31) on 5 pages and corrected "DCNM 12" (it is NDFC, released in
    2021). Replaced a restore that dropped databases before checking the backup, pg_dumpall
    backups that could hide failures, the zone export that deleted good files, the
    login check that always passed, the text-based firmware check, and API examples
    with no certificate checks. Uses appmgr backup and switch commands instead. Encryption
    steps tested with fakes; **nothing run on a real DCNM server or switch**.
    Follow-up: end-of-support warnings on the other pages; "Applies to" labels;
    dcnm-server and keystore steps; database queries, log paths and ports; other
    sample output; move NDFC content to san/cisco/nexus-dashboard; SVG text.
- [x] san/cisco/mds
  - B1 (2026-11-29): targeted review against Cisco's 9.x zoning, domain, interface and
    monitoring guides and upgrade technote 118952. Fixed install all shown as a
    "pre-check" (it can start the upgrade); the missing 9.4(1a) stop and CSCwo03706
    warnings; zone commit shown as a check, and run before activation; tips to deactivate
    the zoneset, delete VSANs or delete aliases; enhanced zoning wrongly called
    default-deny; fcdomain restart disruptive in a read-only block; and checks that
    hid SSH errors or always read CPU as 0%. Post-change checks now compare port names
    and pWWNs. Scripts tested with fakes; **nothing run on a real switch, and the Ansible
    changes were not run**. Follow-up: the batch and PowerShell scripts; the 9148S and
    other older models (check their upgrade images); checkpoint command; IVR steps;
    cli-reference (1,200+ lines), sample output and error tables; "Applies to" labels;
    recommended release; SVG text.
- [x] san/cisco/nexus-dashboard
  - B1 (2026-11-29): targeted review against Cisco's 4.3.1 backup, troubleshooting and
    release note pages. Replaced acs commands that Cisco's troubleshooting guide doesn't
    list (including acs backup), ndadmin logins, changes made with kubectl (Cisco says it
    is read-only) and a tip to delete Elasticsearch indices. Rewrote backup and restore:
    a restore can't be undone, needs the same version, and renames the cluster on 4.3.1;
    encryption keys can't be recovered. Added acs reboot clean warnings (CSCwt42224).
    Removed the zone export that deleted good files (a site-wide rule now covers this
    exact cleanup command), the report that emailed 0 problems after an error, the
    text-based firmware check, and API examples that turned off certificate checks. Old
    export and report tested with fakes; **nothing run on a real cluster**. Follow-up: rewrite
    the pages written for 3.x separate services (install, architecture, ports, app names,
    menu names); read the upgrade chapters (they need a browser), 3.x support dates and
    recommended release; "Applies to" labels (27 say MDS); sample output; SVG text.
- [x] security/certificates
  - B1 (2026-11-29): targeted review using OpenSSL, Microsoft, CA/Browser Forum and
    Oracle docs. Fixed the key match check (two failures looked like a match, and the
    sample output showed the MD5 of nothing as a success); a CA backup that hid failures;
    a restore that unpacked straight into /; AD CS restore order, and a backup script that
    ignored failed commands; certutil -CRL used as a check (it publishes); passwords in
    commands. The same key check was replaced site-wide (13 pages, 10 of them outside
    this section), as was a Linux backup example showing an empty file's hash. Also
    fixed expiry checks with no SNI or exit code; OCSP -noverify; SMTP on 465.
    Tested with real OpenSSL 3.6, real gpg (throwaway key) and local TLS servers; **the
    Windows steps were not run, and nothing was run on a real CA**. Follow-up: keytool
    steps (default cacerts password); the remaining PowerShell; CDP/AIA settings in
    pki-deployment; OCSP is now optional for public CAs; sample output (including an R3
    example); the FAQ template question; -pass pass: in other sections; made-up hashes
    in the NetApp deploy, MDS TACACS and Git container examples; SVG text.
- [x] security/products/cyberark
  - B1 (2026-11-29): targeted review. **The vendor docs could not be read**:
    docs.cyberark.com returned 404 for every URL tried, and community.cyberark.com and
    live.paloaltonetworks.com returned 403. Those blocks were not bypassed. Search
    summaries disagreed about failover, so unverified recovery steps were removed
    instead of replaced: PACLI exports used as Vault backups, copying recprv.key from
    the Vault, robocopy over the live database, and dbparm.ini replication and
    failover. Fixed psPAS scripts (an alert that could miss failures, wrong date
    methods and recording command, ambiguous account lookups, passwords in scripts)
    using psPAS and Microsoft docs. **No PowerShell was run, and nothing was run on a
    real Vault.** Recovery steps have no audit rules yet because no vendor source
    could be read. **Follow-up (high priority): someone with vendor access must add
    verified backup, restore, failover and failback steps.** Also: the 3 Bearer
    headers in escalation; other REST paths; ports; upgrade and hardening pages;
    release versions and the Idira rename; sample output; the DR overview diagram
    (unverified). The diagram showing recprv.key on the Vault was deleted; SVG text on
    the recovery page was checked.
- [x] security/products/venafi
  - B1 (2026-11-29): targeted review against the vendor's 26.1 Administration and
    Installation Guides (Venafi TPP is now Trust Protection Foundation), the vcert README
    and source code, and Microsoft docs. Added the encryption key, which the backup list
    left out (the data can't be accessed without it), and HSM keys. Fixed a nightly SQL
    job that couldn't make backups. Replaced recovery steps that copied files over a new
    install, edited a connection file, skipped the service broker check and used a
    service name not in the guide. Deleted an outdated backup diagram. Fixed advice to
    revoke live certificates, an admin role that isn't in the guide, skipped certificate
    checks, passwords in commands and vcert commands. The new expiry report passed 22
    tests with a fake API; **no SQL or PowerShell was run, and nothing was run on a real
    server**. Follow-up: newer guides (26.2); the other roles and permissions; the
    other scripts listed on the scripts page (only the expiry report has code); SQL
    Server Agent alerts and job schedules; other vcert examples, menu names and REST
    calls; "Applies to" names; sample output; the architecture diagram.
- [x] storage/products/ceph
  - B1 (2026-11-29): targeted review against docs.ceph.com (latest): releases, OSD
    removal, PG repair, monitors, full disks, cephadm upgrades and hosts, RBD, mirroring,
    pools, and 3 security notices fixed in 20.2.4/19.2.6. Replaced forced OSD removal
    (`purge --yes-i-really-mean-it` skips the safety check), unsafe PG, full-disk, monitor
    and restore steps, and tips to delete pools, images or file systems to clear errors.
    Fixed releases, upgrade rules and the cephadm download, and replaced old sample output
    under changed commands. New scripts (health, snapshots, settings export) passed 28
    tests with fake commands; **nothing was run on a real cluster**. Follow-up: Red
    Hat/IBM versions, security notices and support; the made-up keys and other sample
    output; other commands, scripts and thresholds; client key replacement steps;
    encryption, RGW, CephFS and mirroring setup; and the "Applies to: Reef" labels.
- [x] storage/products/dell/apex-storage-as-a-service
  - B1 (2026-11-29): read all 26 pages and edited 23. Removed unsupported APIs (5
    hosts), billing scripts, roles, menu steps, response times, versions, made-up output
    and 3 diagrams. Dell's AIOps API guide 1.1.0 doesn't mention APEX billing. Used Dell's
    SCG 5.x VE port list (443 and 8443 out, 5700 in). Removed `scg`, `dsagw` and `dcicli`
    as UNVERIFIED (not proven invalid). New scripts: AIOps health (43 tests), host details
    (14 tests) and a Windows example (syntax only). **Nothing was run on real systems.**
    Also fixed: `Get-WinEvent -StartTime` (CyberArk, Veeam), redirect order (Nutanix, FoD,
    MySQL), and Nutanix NCC reporting success when it didn't run (9 tests).
    **Dell's sites refuse automated requests (403): don't fetch them with any tool.** No
    rule uses a Dell source, so Dell-only facts have no Check 73 rule. Follow-up: who does
    each upgrade task (Dell's table columns were lost), Dell's current docs, APEX public
    cloud services, `esrs.dell.com` on other Dell pages (check each product's docs), and
    the secure-connect-gateway section (not in this queue; it uses `dsagw` throughout,
    including stop and update).
- [x] storage/products/dell/cloudiq
  - B1 (2026-12-02, ciq1 + ciq4, 29 page edits): checked against Dell white paper "Dell AIOps: A Detailed Review" (H15691, text in .cache/cert-phase-a/ciq). Removed 16 API blocks (unverified endpoints, write calls to a read-only API), invented notification rules / test buttons / capacity thresholds, alert acknowledge in CloudIQ (alerts are acknowledged on the system only), Dismiss / Schedule with Dell buttons, wrong menu paths and roles. OPEN: `scg` commands and Secure Connect Gateway UI paths on deploy (no SCG guide locally); merge into dell-aiops is a structural decision, not done. Verified API base/token URL are on apex-storage-as-a-service cli-reference (AIOps API guide 1.1.0).
- [x] storage/products/dell/cod
- [x] storage/products/dell/data-domain
  - B1 (2026-12-30, dd1, PARTIAL): all 27 pages edited or rewritten from Dell KB 000081247 and 000502480, white paper H15691,
    Veeam 13.2, Commvault 11.44 and NetBackup 11.2/11.3 docs. Removed setup and change commands (pages disagreed on syntax),
    wrong DD Boost ports, invented versions, speeds, ratios, log names and support response times. Kept a few view-only
    commands, marked as not checked. OPEN: check all DD OS commands, ports and UI paths against the DD OS 8.6 Command
    Reference, Administration and Security guides (not on the Mac yet). Nothing run on a real system.
- [x] storage/products/dell/dell-aiops
  - B1 (2026-12-02, ai1 + ai2, all 24 pages rewritten): almost all content was invented (wrong API hosts api.cloudiq.dell.com / cloudiq.apis.dell.com, write calls on a read-only API, made-up settings pages, version table 1.0-2.4, roles, recommendation priorities, confidence scores, model feedback). Rebuilt from Dell white paper H15691, the Dell AIOps Collector Security Configuration Guide, AIOps REST API guide 1.1.0 values and SCG 5.x ports already checked on apex-storage-as-a-service. Nothing run against a live tenant. OPEN: Collector ports to vCenter/switches not in the docs; data retention/location not in the docs.
- [x] storage/products/dell/ecs
  - B1 (2026-12-10, ecs1, PARTIAL): 22 pages rewritten from the ECS 3.8.x Data Access Guide and KB 000296965 only.
    Removed ecscli (87 lines), a 3.9 release, wrong dates and invented REST paths. Admin/install topics need the
    ECS Administration Guide or ObjectScale 4.x guides (not on the Mac yet) - redo those pages when they arrive.
- [x] storage/products/dell/fod
- [x] storage/products/dell/powermax
  - Pass 1 (2026-12-02, pm1): invalid SE commands replaced (checked vs SE 10.5/10.0/10.4 guides), drives -> symdisk, set ttl, versions 10.0-10.5, EOL/9.x removed, Check 73 rules. OPEN: symstat options (46 uses) not in local guides; verify vs SE CLI reference, then tick.
- [x] storage/products/dell/powerpath
  - Done (2026-12-02, pp1, 16 pages). Later: architecture/ports.md PPMA ports 8443/9988 unverified.
  - B1 findings (2026-12-02, from PowerPath 8.x CLI & System Messages Reference, text in .cache/cert-phase-a/pp): `powermt set policy=` takes only ad|co|lb|li|re|rr|so|si (so `policy=CLAROpt` is invalid syntax; display output does show full names like CLAROpt/SymmOpt/ADaptive). co is available only for clariion/unity/vnx; licensed defaults: co = Unity/VNX/CLARiiON, so = Symmetrix (class symm), ad = PowerMax/PowerStore/VPLEX/SC/XtremIO/NetApp/Hitachi/HP. Pages that say 'CLAROpt for ALL Dell arrays' are wrong. class=symmetrix invalid (symm). Not in CLI ref: powermt daemon/fail/unblock/reset/discover/uninstall, check_registration -f (license: emcpreg -install per KB 000021272).
- [x] storage/products/dell/powerscale
- [x] storage/products/dell/powerstore
  - B1 (2026-11-30): read and updated all 27 pages using the Dell PDFs the user
    downloaded: CLI Reference 5.x (Rev. A14) and CLI User Guide 5.x (Rev. A11) (the parts
    used), the PowerStoreOS matrix (KB 000175213, 20 Nov 2026) and the 4.3.0.0 and 4.3.1.x
    release notes (the parts used), plus general safety advice. Dell pages were NOT
    fetched. Shipped in three parts (dbe99e89d9, c7f4f84563 and this commit). Worst
    problems: a dd zero-write "test", "snapshots persist independently of volume
    deletion" (Dell deletes them), X models sent to 3.5/4.x, an invented 4.5, a
    pre-change script that passed with no data (confirmed with a fake array), Metro
    promotes without blocking the other site, a resync action that doesn't exist,
    invented roles, "no native MFA" (CAC/PIV can't be turned off), no keystore warning
    (rotation makes old archives useless), and "PowerMax import not supported".
    The new status check was tested with fake responses only. **Nothing was run on a
    real array.** Follow-up: the full port list and role permissions (needs the Security
    Configuration Guide), REST API content (needs its guide), Gen 3 models, exam pages
    (Phase C: thin clones, quotas, NDMP, vMotion) and the 4.3.0.0 known issues.
- [x] storage/products/dell/recoverpoint
  - Pass 2 (2026-12-02, rp2): procedures, install-upgrade, release-notes (RP4VMs Info Hub), FAQ. DONE for B1. Later: architecture/ports.md port list (7225 not in local guides), mixed "Applies to" labels, REST paths unverified (warning on page).
  - Pass 1 (2026-12-02, rp1): 10 pages, invented CLI -> RP4VMs 6.0.3 CLI commands / Unisphere steps, versions, Check 73 rules. OPEN (rp2): operations/install-upgrade.md, operations/scripts.md, rest of operations/procedures.md (invented 'group ... --gname' dialect, failover/failback via CLI), release-notes table, faq 5.3.x.
- [x] storage/products/dell/srdf-a
  - B1 (2026-11-30): read and replaced all 27 pages using the Solutions Enabler 10.4 SRDF
    Family CLI guide (April 2026, Rev. 01, the user's PDF; the parts used) and general
    safety advice. Dell pages were NOT fetched. Shipped in four parts (c7f4f84563,
    3ba49ec853, 06fd204c86 and this commit). Worst problems: a dd zero-write to R2 after a
    failover; restore then establish with -noprompt in one block; forced actions; four
    scripts that passed with no connection, one of which also passed when every pair was
    Inconsistent; commands not in the guide; Consistent treated as proof; partial
    failover; no R2 protection before a resync; and journal advice. One read-only query
    check was tested with a fake symrdf. **Nothing was run on real arrays.** Follow-up:
    link ports, encryption and role details (need the array and security guides),
    TimeFinder steps (with powermax), verify result rules, and other SRDF setups.
- [x] storage/products/dell/srdf-s
  - B1 (2026-11-30): read (code and diagrams condensed) and replaced all 27 pages using
    the Solutions Enabler 10.4 SRDF Family CLI guide (April 2026, Rev. 01, the user's PDF;
    the parts used) and general safety advice. Dell pages were NOT fetched. Worst
    problems: establish for a Partitioned pair; resume because the link works again;
    failover for R2 Not Ready; async to avoid data loss; R2 as a backup; checks that pass
    when a query fails; Metro bias on SRDF/S. Added autolink recovery (the array can act
    by itself when links return), domino, link limbo and skew, and an autolink warning in
    the shared SRDF safety steps. The query check was tested with a fake symrdf.
    **Nothing was run on real arrays.** Follow-up: link ports and limits, encryption and
    roles (need other Dell guides), TimeFinder steps (with powermax), and Metro.
- [x] storage/products/dell/unity
  - B1 (2026-12-09): replaced 12 pages and fixed lines on 5 more, using Dell's Unity
    Unisphere CLI User Guide 5.5.5 (Rev. A19), the OE matrix (KB 000020641) and release
    notes (the user's PDFs; Dell pages were NOT fetched). Worst problems: invented object
    paths (/stor/config/lun, /prac/alert, /env/health ...), -lunHosts (replaces the whole
    host list; use -addHosts), D@RE described as per-pool SEDs, CHAP called encryption,
    a "Viewer" role, -filter used to pick rows, invented sample output, error codes and
    SLA times. Removed 27 empty or wrong diagrams; added a Check 73 rule.
    **Nothing was run on real arrays.** Follow-up: 371 empty "0 steps" procedure
    diagrams on other products; ports and Unisphere menu paths not checked.
- [x] storage/products/dell/vplex
- [x] storage/products/netapp/insightiq
- [x] storage/products/netapp/keystone
  - B1 (2026-11-29): read all 28 pages and edited them (3 are menu pages: labels, plus
    one diagram and one table replaced), checked against the Keystone STaaS docs on
    docs.netapp.com. Replaced migration steps that could lose newer data, a resync "fix"
    for lag, forced deletion of every snapshot and a volume, invented Collector commands,
    services, sign-in and API addresses, Windows scripts that turned off certificate
    checks before sending a client secret, and unsupported billing, service level,
    availability, access and certification claims. Deleted 17 diagrams. The Collector can
    get ONTAP usage directly OR through Unified Manager (later than 9.10, earlier than
    9.16P2). New read-only scripts: keystone_usage.py and collector_health.sh (82 tests,
    Python 3.9 and 3.14, Bash 3.2) and keystone_read.sh (9 tests), all with test data.
    **Nothing was run on real Keystone or NetApp's API.** Also fixed four ONTAP pages:
    wildcard forced snapshot deletion (2), an unsafe failback in the text and diagram, and
    missing checks before deleting a volume. The NetApp menu no longer promises "SLA
    guarantees". The unsafe quiesce > update > break order spans several lines, so it
    isn't a single-line rule; this section now can't contain snapmirror break or resync
    commands. Follow-up: the port for direct ONTAP collection (not in NetApp's list), the
    direction of port 7777 (its guides differ), how to back up the Collector's settings,
    the burst rate, the usage timestamp format, BlueXP wording in netapp/operations/faq.md,
    and the other snapmirror break steps and SVM DR section in the ONTAP pages.
- [x] storage/products/netapp/snapcenter
  - B1 (2026-11-29): read all 28 pages and edited them (4 are menu pages: labels only,
    plus one card), checked against the SnapCenter 6.2 docs and cmdlet list on
    docs.netapp.com. Replaced a repository backup that stopped a guessed service and
    copied live files, restores with no overwrite warnings, risky LUN, vault and service
    steps, an unsupported upgrade path, invented ONTAP permissions, 16 invented Sm and 7
    invented SC commands, and unsafe sign-in examples. Fixed ports (9090 local; no WinRM
    for plug-in installs; callbacks on 8146), MFA and HA. Removed unverified sizing,
    versions and response times, and 8 diagrams. The new read-only job check passed 24
    tests with fake commands in PowerShell 7.7; 27 examples passed a syntax check with
    placeholders replaced. **Nothing was run on a real server.** Also fixed `event log
    show -time-range` in the ONTAP cheat sheet and the full storage array page. Labels now
    say SnapCenter 6.2. Follow-up: stored password encryption, ZAPI/REST by storage type
    (from the Phase A notes, not rechecked), MFA recovery access, Linux sudo rules for
    each plug-in, the 6.0.1 to 6.2.3 path, Linux server steps, other plug-ins' restores,
    and custom role limits. **Site-wide follow-up:** `curl -sk` (certificate
    checks off) is still on 63 lines in 10 reference/cheat-sheets pages.
- [x] storage/products/netapp/snapmirror
  - B1 (2026-11-29): read all 28 pages and edited 25, checked against docs.netapp.com.
    Replaced a vault restore that used break and reverse resync (now `snapmirror
    restore`), failback that left clients writing, forced breaks, deleting SnapMirror
    snapshots, a "normal update" API call that resyncs a broken relationship, checks that
    used invalid options, an "hourly" schedule that ran daily, and invented encryption
    and token commands. Fixed ports, versions, latency and Mediator steps. Deleted 10
    diagrams (4 wrong or unsupported, 6 with no steps). The old lag script reported
    "healthy" with no rows and with no lag value (reproduced). The new read-only REST
    health check passed 91 checks with test data. **Nothing was run on a real cluster.**
    Also fixed: `-severity critical` isn't a valid event severity (12 lines, 9 of them in
    the ONTAP section, which was already marked done; one script loop tested with fakes).
    **HIGH follow-up:** 4 ONTAP script helpers (`ontap/operations/scripts.md`) hide errors,
    put passwords in commands (sshpass) and turn off SSH host key checks. Other follow-up:
    `-role intercluster` on other NetApp pages (NetApp now shows service policies), the
    SnapMirror Cloud network path, whether changing peer encryption interrupts replication,
    what SVM replication copies, SnapCenter failover claims, ASA r2 steps, and the
    "Applies to" labels.
  - B2 (2026-12-31): added policies and layouts, SVM recovery, active sync, cloud and S3, and
    an exam map (NS0-165, NS0-528). Facts read in NetApp's ONTAP 9 guides, with a source link
    per section. Not run on a real cluster. NetApp's certification pages refuse automated
    requests (403), so the exam topics come from two training partners, who disagree on the
    NCIE exam number (NS0-528 or NS0-527). Not covered: MetroCluster, Kubernetes protection,
    NetApp Backup and Recovery in depth. NetApp's SVM page has an example with
    `snapmirror create -discard-configs true` that doesn't match its own text; left out.
- [x] storage/products/netapp/superna-eyeglass
- [x] storage/products/pure/evergreen
- [x] storage/products/pure/evergreen-one
- [x] storage/products/pure/flasharray
- [x] storage/products/pure/flashblade
- [x] storage/products/pure/pure1
- [x] virtualization/openshift
  - B1 (2026-11-29): read all 27 pages and rewrote or corrected them against Red Hat's
    4.22 guides (66 chapters downloaded; the sections used were read, not every chapter in
    full). 5.0 is mentioned but wasn't checked. Replaced a reversed update check, health
    scripts that missed degraded operators or passed when oc failed, a drain script that
    reported success when oc failed, unchecked bulk CSR approval, a web server that shared
    the admin kubeconfig and kubeadmin password, unsafe etcd restore, member, compaction
    and defrag steps, kubeadmin removal without a tested admin, sign-in examples that could
    remove other providers, NetworkPolicy rules that could block routes, and unsourced
    sizing, support and lifecycle claims. ICSP is deprecated but still supported. Red Hat
    documents approving all pending CSRs after a review, and UPI needs automatic approval
    that verifies each serving CSR. Its reboot steps also use drain --force. Deleted 7
    diagrams. New read-only openshift_health.py: 180 tests with a fake oc (Python 3.9 and
    3.14). **Nothing was run on a real cluster.** Follow-up: which workers can use RHEL in
    4.22 (release notes and the bare-metal guide differ), a tested serving-CSR approver,
    GitOps, ACM and ODF guides (not read), support severity levels, OVN-Kubernetes pod
    names, and checks against 5.0. Unsafe sequences that span lines have no rule.
- [x] virtualization/vmware/products/aria-automation
- [x] virtualization/vmware/products/aria-operations
- [x] virtualization/vmware/products/aria-operations-for-logs
- [x] virtualization/vmware/products/aria-operations-for-networks
- [x] virtualization/vmware/products/aria-suite-lifecycle
- [x] virtualization/vmware/products/horizon
- [x] virtualization/vmware/products/powercli
  - B1 (2026-11-29): read all 26 pages and rewrote or corrected them against Broadcom's
    VCF PowerCLI 9.1 guide (54 pages downloaded; the parts used were read), its install
    guide and the official command help (708 commands, modules 13.5.2). Now VCF.PowerCLI
    and PowerShell 7. Replaced a health check that passed when every read failed, snapshot
    cleanup that could delete newer snapshots, a read-only role that could create VMs,
    Export-Clixml passwords (plain text on macOS and Linux), keys stored with passwords,
    unverified root certificates, saved certificate bypasses, $host variables, invented
    vSAN, NSX, SRM and key commands, broken CSV exports described as backups, a method that
    changes a VM in diagnostics, and unsourced support details. Deleted 13 diagrams. New
    read-only vsphere_health.ps1: 37 tests with fake commands (PowerShell 7.7); all 60
    PowerShell blocks parse. **Nothing was run on a real vCenter.** Also fixed unsafe
    snapshot removal and rollback in vcenter procedures and cli-reference and vsan
    backup-restore. Follow-up: $host in vcenter, esxi and vxrail pages, certificate checks
    turned off elsewhere (5 in vcenter/operations/scripts.md), Get-VsanClusterHealthSummary
    on vxrail pages, VMware.PowerCLI installs elsewhere, SRM commands in
    vsphere-replication, whether Get-ErrorReport runs its script, and checks against the
    9.1.2 release notes.
- [x] virtualization/vmware/products/srm
  - B1 (2026-11-30): read all 27 pages and replaced the unsafe content, using Broadcom's
    Live Site Recovery 9.0 guide (the parts used, release notes to 9.0.2.4) and the
    Protection and Recovery 9.1 pages. Shipped in three parts (f06f54c2b6, 188442561e and
    this commit). Worst problems: commands that could start real recoveries, deleting a
    leftover disk and retrying reprotect, "no separate DB backup procedure" (Broadcom:
    a failed upgrade without one loses all SRM data), vCenter-first upgrades, message
    steps as notifications (they pause the plan), tests described as harmless (custom
    steps can change production, and can be hidden but still run), no warning that a plan
    can show Ready despite reprotect errors, unchecked certificates, Windows content, and
    unsourced ports, roles, NSX claims, support details and SRA versions. Added a tested
    certificate expiry check (real site, bad name; not run on an appliance) and 7 sourced
    release builds. Also fixed 46 "delete the existing account" rows, 13 "repeat what
    failed" lines and 5 unsafe disk rows site-wide. **Nothing was run on real systems.**
    Follow-up: the rest of the srm-replication-lag scenario (curl -k, invented REST), 9.1
    menu names, and a tested read-only status script.
- [x] virtualization/vmware/products/tanzu
- [x] virtualization/vmware/topics
- [x] virtualization/vmware/products/vmware-cloud-foundation
- [x] virtualization/vmware/products/vsphere-replication
  - B1 (2026-11-29): read all 27 pages (the remaining text blocks on replaced pages were
    removed) and replaced them using Broadcom's vSphere Replication 9.0 guide (51 pages
    downloaded; the parts used were read), KB 312798 and 444864, and the Protection and
    Recovery 9.1 guide and release notes. FOUR pages presented a real recovery or
    migration as a test: Recover has two real options and no test in the 9.0 and 9.1
    guides. They now use a recovery plan Test and Cleanup. Also replaced failback that
    didn't unregister the source VM, replica and seed deletion risks, new-OVA upgrades,
    wrong ports (44046), firewall commands that could block replication, CBT resets,
    invented REST, PowerCLI, esxcli and error codes, passwords with curl -k, scripts that
    could say "All 0 VMs are within RPO", and unsourced sizes and support details. Added
    the 9.1 combined appliance, 9.0.4 convergence, Enhanced-only from 9.0.3 and the end of
    MPIT. Rewrote the cheat sheet and fixed the ESXi port rows and
    the vSphere Replication port details on three srm pages. Deleted 29 diagrams. There
    is NO replacement script. **Nothing was run on real systems.** Follow-up: a tested
    read-only status script, the exact port for direct VRMS access to ESXi hosts, fan-out
    limits, the full dr-test-planned-failover scenario, vxrail iptables rules, and the
    srm "Mode: Test" check (in the srm item).
- [x] virtualization/vmware/products/vxrail
