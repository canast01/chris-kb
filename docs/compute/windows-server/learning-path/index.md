---
tags:
  - learning-path
  - windows
description: "Learn Windows Server in five stages: how it works, build one, run it, secure it and fix it."
---
# Windows Server — Learning Path

<div class="kb-summary">
The order to read the Windows Server pages in, and what you should be able to do after each stage.

*Applies to: Windows Server 2019 / 2022 / 2025*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "1. How it works"
b: "2. Build one"
c: "3. Run it"
d: "4. Secure it"
e: "5. Fix it"
a -> b -> c -> d -> e
```

**Use a test server.** An evaluation copy of Windows Server in a virtual machine is enough. Don't practice on a production server.

## Stage 1: how it works

**Read:** [How It Works](../architecture/how-it-works/index.md), [Design Standards](../architecture/design-standards/index.md), [Integrations](../architecture/integrations/index.md), [Ports](../architecture/ports.md)

**Remember:**

- You choose Server Core or Desktop Experience **at installation**. You can't switch later.
- Services can depend on other services. If one doesn't start, the services that need it don't start either.
- Group Policy applies in this order: **local, site, domain, OU**. The last one wins, unless a policy is enforced.
- PowerShell remoting is **on by default** on Windows Server. The firewall limits who can reach it.

**You're ready when** you can explain which edition and installation type you would choose for a file server, and why.

## Stage 2: build one

**Read:** [Deploy](../deploy/index.md), [Install and Upgrade](../operations/install-upgrade/index.md)

**Remember:**

- Set the **name** before you join the domain.
- Run Sysprep before you copy an installed server as an image.
- **Microsoft Deployment Toolkit (MDT) is retired.** Windows Deployment Services (WDS) can't install Windows Server 2025 with the `boot.wim` from the installation media, and is deprecated after Windows Server 2025. For new work, use Configuration Manager, virtual machine templates or your automation tool.
- You can upgrade directly to Windows Server 2025 from **2012 R2 and later**, if the server isn't in a cluster. **For a domain controller, build a new server instead.**

**You're ready when** you have installed a server, updated it and joined it to a test domain.

## Stage 3: run it

**Read:** [Health Checks](../operations/health-checks/index.md), [Procedures](../operations/procedures/index.md), [CLI Reference](../operations/cli-reference/index.md), [Backup and Restore](../operations/backup-restore/index.md), [Scripts](../operations/scripts/index.md)

**Remember:**

- Some automatic services stop when they have nothing to do. A stopped service isn't always a fault.
- A backup is only proven by a **restore**.
- WSUS still works and is supported, but Microsoft doesn't add new features to it.

**You're ready when** you have run the health check, and restored a file and a whole test server.

## Stage 4: secure it

**Read:** [Access Control](../security/access-control/index.md), [Authentication](../security/authentication/index.md), [Encryption](../security/encryption/index.md), [Hardening](../security/hardening/index.md)

**Remember:**

- Use **Windows LAPS**, which is built in. The older, separate Microsoft LAPS is deprecated.
- **Never put service or computer accounts in Protected Users.** Their sign-in fails. For admins, test with one account first.
- Credential Guard is on by default on Windows Server 2025 servers in a domain that meet the requirements. **Don't turn it on on domain controllers.**
- Test a security baseline on a few servers before you use it everywhere.

**You're ready when** you can show who is an administrator on a server, and why each one needs it.

## Stage 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues/index.md), [Diagnostics](../troubleshooting/diagnostics/index.md), [Known Issues](../troubleshooting/known-issues.md), [Escalation](../troubleshooting/escalation/index.md)

**Remember:**

- Save the logs **before** you restart.
- Change one thing at a time, and write it down.
- **Don't make a memory dump of `lsass.exe` as a routine step.** It contains sign-in secrets. Do it only if Microsoft support asks, and protect the file.

**You're ready when** you can find the reason for a restart in the event log, and prepare a support case.

## Next

- [Active Directory — Learning Path](../active-directory/learning-path/index.md)
- [SQL Server — Learning Path](../sql-server/learning-path/index.md)

Sources: [installation options](https://learn.microsoft.com/en-us/windows-server/get-started/install-options-server-core-desktop-experience),
[Group Policy order](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing),
[PowerShell remoting](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/enable-psremoting),
[MDT is retired](https://learn.microsoft.com/en-us/troubleshoot/mem/configmgr/mdt/mdt-retirement),
[WDS](https://learn.microsoft.com/en-us/windows/deployment/wds-boot-support),
[upgrades](https://learn.microsoft.com/en-us/windows-server/get-started/upgrade-overview),
[Windows LAPS](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview),
[Protected Users](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group),
[Credential Guard](https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/)
