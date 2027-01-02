---
tags:
  - meta
search:
  boost: 2
description: "Recent additions and updates to the knowledge base. Major changes by date — newest first. Auto-updated from commit history."
---
# What's New

*Applies to: All products*

<div class="kb-summary">
Recent additions and updates to the knowledge base. Major changes by date — newest first.

Subscribe via <a href="../feed_rss_updated.xml">RSS</a> to get updates outside the browser.
</div>


## January 2027

### 2027-01-02 — VMware health checks: one page to pick from

- [Virtualization Health Checks](virtualization/vmware/operations/health-checks/index.md): which check fits today, a ten-minute routine, and where to go when something is wrong

### 2027-01-02 — Linked Mode of vCenter is on the way out

- [Linked Mode](virtualization/vmware/products/vcenter/security/authentication.md#vcenter-enhanced-linked-mode-elm) still works in version 9, but it ends later. What comes instead, and what it doesn't copy
- Moving machines between vCenters does **not** need it
- [ESXi passwords](virtualization/vmware/products/esxi/security/authentication.md#passwords): the old rule from this site allowed **7** characters, not 12. Check your hosts

### 2027-01-02 — New: what to do when a root password is lost

- [vCenter and ESXi](virtualization/vmware/topics/scenarios/forgotten-root-password.md): often without a restart. Only an ESXi host outside vCenter needs a new installation
- [Linux](compute/linux/operations/runbooks/forgotten-root-password.md): RHEL and Ubuntu, with the SELinux step that people forget
- Both are also on the [Something is broken](broken.md) page

### 2027-01-02 — The search understands you much better

- **Old names** work: search for *Isilon*, *vROps*, *CloudIQ* or *Azure AD*, and you get the page with the new name
- **Error messages and commands** are found now. Paste one into the search
- Words such as *not* or *my* don't count any more. *Host not responding* used to lead to release notes
- Pages with **all** your words come first

### 2027-01-02 — VxRail, Keystone and Evergreen got shorter menus too

- [VxRail](virtualization/vmware/products/vxrail/index.md) had 19 entries in its menu. Now it has seven. [Keystone](storage/products/netapp/keystone/index.md) and [Evergreen](storage/products/pure/evergreen/index.md) are shorter too
- Eleven pages existed **twice**. Now there is one of each. Old links still work
- VxRail: the calls that **change** the cluster are marked, and the checks before an update are on one page

### 2027-01-02 — Shorter menus for four products

- The menus of [Dell AIOps](storage/products/dell/dell-aiops/index.md), [Pure1](storage/products/pure/pure1/index.md), [InsightIQ](storage/products/netapp/insightiq/index.md) and [Evergreen//One](storage/products/pure/evergreen-one/index.md) have about half as many entries
- Eight pages existed **twice**. Now there is one of each, with everything useful from both. Old links still work
- On a phone, the ☰ menu could open on an **empty** list. Now it always shows the pages around the one you are on

### 2027-01-02 — Wide tables are now easy to read on a phone

- On a phone, each row of a wide table is now a **card**, with the name of each column next to its value. No more sliding left and right
- For example: [Veeam ports](backup/products/veeam/architecture/ports.md) and [vCenter known issues](virtualization/vmware/products/vcenter/troubleshooting/known-issues.md)
- On a computer, nothing changes

### 2027-01-02 — Firewall lists checked again, and Brocade made simple

- [ESXi ports](virtualization/vmware/products/esxi/architecture/ports.md): sorted by purpose. **8182 for HA** was missing, and port 903 is long gone
- [ONTAP ports](storage/products/netapp/ontap/architecture/ports.md): ping between clusters and 464 to Active Directory were missing
- [How Brocade works](san/brocade/fabric-os/architecture/how-it-works.md): from the cable to the disk in six steps, with the right commands

### 2027-01-02 — Runbooks for a bad day, shorter and clearer

- [Renew a certificate](security/operations/runbooks/certificate-renewal/index.md): a checklist that saves the old one **before** you install the new one
- [Disaster recovery](backup/dr-operations/runbooks/dr-runbook/index.md): a template to fill in, readable on a phone
- [Security calendar](security/operations/runbooks/index.md): what to check every day, month, quarter and year
- [Network design](networking/network-design/index.md): jumbo frames are a choice, not a must, and new speeds for cloud lines
- **Remember:** Let's Encrypt certificates last only 64 days from 10 February 2027

### 2027-01-02 — Make a disk bigger, and keep data long enough

- [Make a disk bigger](storage/runbooks/volume-expansion/index.md): four steps for Linux, Windows and VMware
- [Data retention](security/data-protection/data-retention-policy/index.md): a template to fill in, in plain words
- **Corrected:** the old Linux step only looked for new disks. Now every path is read again
- **Check this:** Splunk deletes logs at 500,000 MB per index if you don't set a size, even before the time is over
- [CyberArk connections](security/products/cyberark/architecture/integrations/index.md): which part does what. The old Terraform example didn't work, and is replaced

### 2027-01-02 — Active Directory: simpler standards, safer connections

- [Standards](compute/windows-server/active-directory/architecture/design-standards.md): OUs, names, passwords and the three admin tiers, each in a few lines
- [Integrations](compute/windows-server/active-directory/architecture/integrations.md): three rules for every system, and how to test LDAPS first
- **Corrected:** *Integrated Windows Authentication* doesn't exist any more in vCenter 9.0. Change it before you upgrade
- **Remember:** Entra Connect Sync older than 2.6.84.0 stops on 7 April 2027

### 2027-01-02 — Missing diagrams are back

- New, simple diagrams for [Evergreen](storage/products/pure/evergreen/architecture/index.md), [Evergreen//One](storage/products/pure/evergreen-one/architecture/index.md), [Active Directory](compute/windows-server/active-directory/architecture/index.md), [Unity](storage/products/dell/unity/architecture/design-standards.md) and [ONTAP roles](storage/products/netapp/ontap/security/access-control.md)
- **Corrected:** Evergreen//Flex means that you own the array and pay for the space you use
- **Corrected:** ONTAP has no event level "critical". Did you copy that filter? Use the [new one](storage/products/netapp/ontap/security/hardening.md#logs-to-another-system), or serious events may be missing
- **New for Unity:** what happens when a pool has less than 5 % free space
- **Corrected:** [PowerPath](storage/products/dell/powerpath/security/authentication.md) named a product that doesn't exist. It's the Management Appliance, with five roles

### 2027-01-02 — Old steps that did not work, now fixed

- **Moving VMs from vSAN to NetApp:** the [runbook](storage/runbooks/vmware-vsan-to-ontap-migration.md) missed an access rule, so ESXi couldn't mount the datastore
- **Ceph:** on [Integrations](storage/products/ceph/architecture/integrations/index.md), the NFS command and the Kubernetes storage classes were wrong
- **ESXi:** since 8.0 U2, don't edit the SSH file by hand. [The new way](virtualization/vmware/products/esxi/security/authentication.md#ssh-settings)
- **Windows:** the old command for [installed software](automation/powershell/architecture/integrations/index.md#installed-software) could start repairs on a server
- **NSX:** [Common Issues](virtualization/vmware/products/nsx/troubleshooting/common-issues.md) is now sorted by what you see

### 2027-01-02 — vCenter, vSAN or NSX has a problem

- Shorter, and sorted by what you see: [vCenter](virtualization/vmware/products/vcenter/troubleshooting/common-issues.md), [vSAN](virtualization/vmware/products/vsan/troubleshooting/common-issues.md) and [NSX](virtualization/vmware/products/nsx/troubleshooting/diagnostics.md)
- **New:** what each health word of vSAN means, and what not to do while data is missing
- **Changed:** for expired vCenter certificates, Broadcom now recommends its tool vCert
- **New:** a host that leaves vCenter every 60 seconds? Often a firewall blocks UDP 902

### 2027-01-02 — Ceph: shorter pages, and backups that you can restore

- Shorter and checked again: [procedures](storage/products/ceph/operations/procedures/index.md), [backup](storage/products/ceph/operations/backup-restore/index.md), [commands](storage/products/ceph/operations/cli-reference/index.md), [scripts](storage/products/ceph/operations/scripts/index.md), [ports](storage/products/ceph/architecture/ports.md), [rights](storage/products/ceph/security/access-control/index.md) and [keys](storage/products/ceph/security/authentication/index.md)
- **Corrected, important:** with the old backup steps, the daily changes of a disk image could not be restored. Do your scripts work like that? Test a restore now
- **Corrected:** with cephadm, the S3 gateway uses port 80 or 443, not 7480. Some ports for monitoring were missing
- **New:** replace a key without an outage. The old and the new key work at the same time

### 2027-01-02 — ESXi checks, the size of vSAN, and help for Ceph

- ESXi: [find the problem](virtualization/vmware/products/esxi/troubleshooting/diagnostics.md) in five checks, and [check all hosts](virtualization/vmware/products/esxi/operations/health-checks.md) in a few minutes
- [vSAN rules](virtualization/vmware/products/vsan/architecture/design-standards.md): hosts, policies, free space, and one example to calculate along
- [Help for Ceph](storage/products/ceph/troubleshooting/escalation/index.md): with a contract from Red Hat or IBM, and without one
- **Corrected, important:** the old vSAN example was too small. It recommended less memory than it calculated, and forgot that one host can fail. The table of sizes also forgot the free space
- **Corrected:** restarting the services of an ESXi host isn't always safe. It can stop backups and other tasks

### 2027-01-02 — A script fails, or Windows needs help

- [Active Directory](compute/windows-server/active-directory/troubleshooting/diagnostics.md): five checks that only read, and what the events mean
- [Windows Server support](compute/windows-server/troubleshooting/escalation/index.md): what not to touch, and what Microsoft needs
- PowerShell: [find the error](automation/powershell/troubleshooting/diagnostics/index.md) and [who can help](automation/powershell/troubleshooting/escalation/index.md)
- Python: [find the error](automation/python/troubleshooting/diagnostics/index.md) and [who can help](automation/python/troubleshooting/escalation/index.md)
- **Corrected:** after a blue screen, let the server restart. Windows only makes the dump file during the next start
- **Corrected:** debug logs of web requests can contain keys and passwords. The old Python page switched them on without saying so

### 2027-01-02 — Databases that are slow, stuck or full

- [SQL Server](compute/windows-server/sql-server/troubleshooting/diagnostics.md), [MySQL](compute/linux/mysql/troubleshooting/diagnostics.md) and [PostgreSQL](compute/linux/postgresql/troubleshooting/diagnostics.md): five checks, in the same order on each page
- **Corrected, important:** never back up the SQL Server log to `NUL`. It is thrown away, and you can no longer restore to a point in time. If someone did it, make a full or differential backup now
- **Corrected:** in MySQL, `KILL QUERY` does not free the locks, and skipped replication errors leave two servers that are not the same

### 2027-01-02 — No connection, or a name that is not found

- [Network Connectivity](networking/troubleshooting/network-connectivity/index.md): five steps that show where it stops, for Linux, Windows, Cisco and ESXi
- [DNS Resolution](networking/troubleshooting/dns-resolution/index.md): ask twice, and you know who is wrong
- **Corrected:** the Kerberos error `C_PRINCIPAL_UNKNOWN` means that the user name is not known. It does not come from a missing PTR record

### 2027-01-02 — Capacity, availability and encryption, corrected

- **Corrected, important:** the processor example in [Capacity Planning](reference/capacity-planning/index.md) said 8 hosts for a load that needs more than 50. If you used it, work it out again
- [High Availability Design](virtualization/vmware/reference/high-availability/index.md): what can fail, what takes over, and how long it takes
- [ESXi Encryption](virtualization/vmware/products/esxi/security/encryption.md): the checks for Secure Boot and TPM now read the right values
- [vSAN Encryption](virtualization/vmware/products/vsan/security/encryption.md): what each vSAN version can do, and where the key must not be
- [vSAN Authentication](virtualization/vmware/products/vsan/security/authentication.md): the real defaults for lockout and session time

### 2027-01-02 — Storage and VMware design, in clear choices

- [VMware Platform Design Decisions](virtualization/vmware/reference/design-decisions/index.md): one table with the usual choice, and when to choose something else
- [Storage Design](storage/storage-design/index.md): five questions, with the space worked out
- **Corrected:** SRDF/**S** is the one that loses no data. SRDF/**A** is some seconds behind. The page had them the wrong way round
- **Corrected:** do not set *multibus* for all disks on Linux. It makes many arrays slow. Also fixed on the [Linux page](compute/linux/architecture/integrations/index.md)
- **New in version 9:** use vCenter linking instead of Enhanced Linked Mode, and images instead of baselines

### 2027-01-02 — Safer ESXi, vCenter and vSAN, with the values from Broadcom

- [vCenter — Hardening](virtualization/vmware/products/vcenter/security/hardening.md): each setting with its normal value, the recommended value, and what it can break
- [vSAN — Hardening](virtualization/vmware/products/vsan/security/hardening.md): encryption, file shares, iSCSI and the host settings on half a page length
- [ESXi — Hardening](virtualization/vmware/products/esxi/security/hardening.md): what to change on a new host, and what is already right
- [ESXi Access Control](virtualization/vmware/products/esxi/security/access-control.md): who gets in, the two lockdown lists, and a safe way to change a root password
- **Corrected:** since 8.0 U3 you choose a **TLS profile**. The old TLS tool is gone from the page
- **Corrected:** use four time servers or one, never two. Long passwords are better than changing them every 90 days
- **Removed:** STIG numbers that didn't match their text, and a command that wrote into a system file of vCenter
- **Corrected:** do not switch off every firewall rule you do not know. That stops vMotion, iSCSI and replication. The heartbeat to vCenter uses **UDP 902**

### 2027-01-01 — Find the cause faster in vCenter and NSX

- [vCenter — Diagnostics](virtualization/vmware/products/vcenter/troubleshooting/diagnostics.md): six steps in the right order, with commands that only read
- [NSX — Diagnostics](virtualization/vmware/products/nsx/troubleshooting/diagnostics.md): start with Traceflow. It shows which part to look at
- **Corrected on all vCenter pages:** you renew vCenter certificates in the **vSphere Client**, not on port 5480
- **Corrected:** `/storage/core` holds memory dumps of crashes, not settings. For NSX, Broadcom recommends an MTU of 1700, and 1600 is only the minimum

### 2027-01-01 — vCenter and ESXi problems, and Linux support, easier to use

- [vCenter — Common Issues](virtualization/vmware/products/vcenter/troubleshooting/common-issues.md): starts with a table, so you find your problem at once. New: expired certificates with the tool **vCert**
- **Corrected:** the network warning of HA goes away with a second **network card**, not with a second adapter in the same port group
- [Linux — Escalation](compute/linux/troubleshooting/escalation/index.md): the answer times of Red Hat and Canonical
- [ESXi — Common Issues](virtualization/vmware/products/esxi/troubleshooting/common-issues.md): the same kind of table, with one check and one fix for each problem
- **Corrected for ESXi:** a *CPU ready* value of 1,000 in the real-time chart is 5%, not 10%. After a long storage failure (APD), a host may need a restart
- **Corrected for Ubuntu:** `apport-collect` sends data to a **public** bug tracker. Use `sos report` for a case

### 2027-01-01 — Support pages for databases and Active Directory

- [PostgreSQL](compute/linux/postgresql/troubleshooting/escalation.md): **corrected:** when transaction numbers run out, run a plain `VACUUM`. The old page said `VACUUM FREEZE`, and the PostgreSQL manual says not to
- [MySQL / MariaDB](compute/linux/mysql/troubleshooting/escalation.md): how to save the data when InnoDB does not start. The command that shows who blocks whom is corrected
- [SQL Server](compute/windows-server/sql-server/troubleshooting/escalation.md): what to check before you force a failover
- [Active Directory](compute/windows-server/active-directory/troubleshooting/escalation.md): what to collect with the tool from Microsoft
- Microsoft cases are now opened in **Engage Center**. Invented answer times are gone

### 2027-01-01 — Five more vSphere pages cut to half

- [Cluster Services](virtualization/vmware/internals/cluster-services/index.md): one table shows what HA, DRS and Fault Tolerance do when something fails
- [Resource Management](virtualization/vmware/internals/vsphere-resource-management/index.md): the settings that help, and the ones that do harm. With the common trap of resource pools
- [Security](virtualization/vmware/internals/vsphere-security/index.md): starts with **what can lock you out**
- [Networking](virtualization/vmware/internals/vsphere-networking/index.md): which switch and teaming to take, and how to move a host safely
- [Lifecycle](virtualization/vmware/internals/vsphere-lifecycle/index.md): update a cluster in six steps
- From 1,783 lines to about 860. **Corrected:** the HA restart order also has the level *Lowest*, and version 9.0 has removed Trust Authority

### 2027-01-01 — vSphere monitoring, permissions and storage are easier to read

- [Monitoring](virtualization/vmware/internals/vsphere-monitoring/index.md): one table with all numbers that are bad, and one that tells you which log to open
- [Permissions](virtualization/vmware/internals/vsphere-permissions/index.md): which permission wins, now near the top. Plus a check for every three months
- [Storage](virtualization/vmware/internals/vsphere-storage/index.md): starts with what Broadcom is removing, so that you don't build on it
- **Corrected:** version 9.0 has removed Storage I/O Control (SIOC), and Storage DRS no longer balances by speed
- From 1,306 lines to about 640. Scripts are still there: tap a blue line to open them

### 2027-01-01 — ONTAP security, shorter and safer

- [Hardening](storage/products/netapp/ontap/security/hardening.md), [Encryption](storage/products/netapp/ontap/security/encryption.md) and [Authentication](storage/products/netapp/ontap/security/authentication.md): from 1,350 lines to about 550
- **New:** snapshots that nobody can delete, and two people who must approve dangerous commands. Both help against ransomware
- **New:** send the audit log to another system. The old page only sent warnings
- **Corrected:** to change the web certificate, install the new one **first**. The old page deleted the old one first
- **Corrected:** the certificate for a key server had the wrong type
- **Good to know:** after you turn on SAML, local users can't open System Manager. Test the Service Processor console before

### 2027-01-01 — Getting help from Broadcom, in four short pages

- **Support pages for** [vSAN](virtualization/vmware/products/vsan/troubleshooting/escalation.md), [ESXi](virtualization/vmware/products/esxi/troubleshooting/escalation.md), [vCenter](virtualization/vmware/products/vcenter/troubleshooting/escalation.md) and [NSX](virtualization/vmware/products/nsx/troubleshooting/escalation.md): what not to touch, what to collect, how to open the case. From 1,230 lines to about 510
- **Good to know:** for severity 1, **ask for "continuous efforts"**. Without it, work stops at the end of the business day
- **Corrected:** old phone numbers, answer times, and steps to escalate that had no source. The real way is the button *Raise Concern*
- **Corrected:** after a purple screen, wait for *Disk dump successful*, then restart. The old page said to leave the host alone
- [vSAN diagnostics](virtualization/vmware/products/vsan/troubleshooting/diagnostics.md): five checks in order, each with what a good answer looks like
- [vSphere 8 topics](certifications/vmware/vcp-dcv/index.md): one table per section, and the answers to the questions stay hidden until you tap

### 2027-01-01 — Installing ESXi, vCenter, vSAN and NSX is shorter

- Four install pages went from 1,986 lines to about 620, with a check after each step: [ESXi](virtualization/vmware/products/esxi/deploy/index.md), [vCenter](virtualization/vmware/products/vcenter/deploy/index.md), [vSAN](virtualization/vmware/products/vsan/deploy/index.md) and [NSX](virtualization/vmware/products/nsx/deploy/index.md)
- **Corrected:** NSX Edge nodes need the **same** overlay zone as the hosts. The old page gave them their own, and then machines can't reach them
- **Corrected:** a medium NSX Manager needs 6 vCPU, 24 GB memory and 300 GB disk, not 4, 16 and 200
- **Corrected:** Secure Boot can stay on while you install ESXi, and MTU 9000 is optional for vSAN
- **Corrected:** maintenance mode isn't a failure test for vSAN. The page now has a real one
- **New:** turn HA off before you turn on vSAN, and save the recovery key of the TPM

### 2027-01-01 — NSX commands by place, and links instead of empty boxes

- The [NSX commands](virtualization/vmware/products/nsx/operations/cli-reference.md) are now sorted by where you type them: Manager, edge node or ESXi host. Each part says what a healthy answer looks like. 680 lines became 290
- **On about 115 pages:** about 400 black boxes only said *Output varies*. Now there is one short link to the official help, or nothing if the link is already on the page

### 2027-01-01 — The AWS study plan: one page for each day

- The [Cloud Practitioner plan](certifications/aws/cloud-practitioner/index.md) was one page of 4,173 lines. Now each day has its own page
- **New:** short notes for days 4 to 10, which only had questions
- All 500 questions are still there. Answers with broken drawings are now small tables and lists that fit on a phone
- [The last four days](certifications/aws/cloud-practitioner/final-days.md): practice exams, numbers to know, and services that are easy to mix up

### 2027-01-01 — ESXi and vCenter tasks are now on short pages

- **ESXi:** 867 lines became a page to pick your task, plus [network](virtualization/vmware/products/esxi/operations/network.md), [storage](virtualization/vmware/products/esxi/operations/storage.md) and [host settings](virtualization/vmware/products/esxi/operations/host-settings.md)
- **vCenter:** 682 lines became a page to pick your task, plus [virtual machines](virtualization/vmware/products/vcenter/operations/virtual-machines.md) and [clusters and network](virtualization/vmware/products/vcenter/operations/clusters-and-network.md)
- **Security, corrected:** the group *ESX Admins* is also a risk if it **does not exist**, because an attacker can create it. [What to do](virtualization/vmware/products/esxi/security/authentication.md#esx-admins-group-security-note)
- **Corrected:** how to turn on Quick Boot, when to use iSCSI port binding, the port for SNMP alarms, and where to find *Reconfigure for vSphere HA*
- **Removed:** steps called *Wipe the Host* that did not erase anything
- **New:** the safe order to remove a datastore, and how to move hosts to a distributed switch

### 2027-01-01 — vSAN tasks: one long page became five short ones

- The vSAN procedures page had 1,730 lines. Now you pick your task on a short page, and find it on one of four others: [disks and hosts](virtualization/vmware/products/vsan/operations/disks-and-hosts.md), [storage policies](virtualization/vmware/products/vsan/operations/storage-policies.md), [stretched and two-node](virtualization/vmware/products/vsan/operations/stretched-and-two-node.md), [cluster services](virtualization/vmware/products/vsan/operations/cluster-services.md)
- **New:** safe steps to replace a disk and to remove a host, from the Broadcom manual. Also how to shut down a whole cluster
- **Corrected:** the witness sizes and delays, how to work on a whole site, and that encryption and deduplication **do** work together
- **Corrected:** a broken disk is repaired at once. Only a missing host or disk waits 60 minutes
- **Removed:** the advice to limit resync speed every day. Broadcom recommends no limit

### 2027-01-01 — Old pictures with tiny text replaced

- **About 110 old pictures are gone.** On a phone their text was too small to read. Where one said something useful, there's now a list or a diagram you can read.
- **Links first:** overview pages show the links at the top, and the picture below.
- **[Dell Unity](storage/products/dell/unity/architecture/how-it-works.md):** corrected the drive tiers.

### 2027-01-01 — Diagrams you can read on a phone, and SANnav

- **About 1,000 diagrams** now run from top to bottom. Before, they went sideways, and the text was tiny on a phone. Only the direction changed, not the content.
- **[How SANnav works](san/brocade/sannav/architecture/how-it-works.md)** is new. It explains why alerts can arrive while the charts stay empty: performance data uses its own ports. A list of inner services without a source is gone.

### 2027-01-01 — See when a page was last checked, and what ends soon

- **Last checked:** about 1,400 pages now show the day they were last compared with the vendor's documentation. No date means it hasn't been checked that way yet.
- **[End Dates to Know](reference/coming-dates.md):** products and versions that lose support in 2027, by month. The first ones are in January.

### 2027-01-01 — New start page for when something is broken

- **[Something Is Broken](broken.md):** choose what you see, such as *slow*, *full* or *nobody can sign in*. The second tap opens the right steps. It's in the menu at the top, and on the home page.

### 2027-01-01 — vSAN upgrades and RecoverPoint tasks, rewritten

- **[vSAN upgrade](virtualization/vmware/products/vsan/operations/install-upgrade.md):** **corrected.** A cluster needs three hosts, not four. Don't lower the storage policy for an upgrade, as the old page said. New: the disk format as the last step, which you can't undo.
- **[RecoverPoint tasks](storage/products/dell/recoverpoint/operations/procedures.md):** the same steps were there up to four times. Now each task is there once.
- **[RecoverPoint backup](storage/products/dell/recoverpoint/operations/backup-restore.md):** was almost empty. Now it says how to mark a good moment, and how to get files back.

### 2027-01-01 — Backup and restore for vSAN, vCenter and PowerMax, rewritten

- **[vSAN](virtualization/vmware/products/vsan/operations/backup-restore.md):** **corrected.** Veeam has no direct NFS mode for vSAN. Use a proxy VM with its own disks on vSAN. New: how to restore vCenter without breaking the vSAN cluster.
- **[vCenter](virtualization/vmware/products/vcenter/operations/backup-restore.md):** the page now also says how to set up the backup. And when not to restore: expired certificates come back with it.
- **[PowerMax](storage/products/dell/powermax/operations/backup-restore.md):** the limits were wrong. A volume can have 1,024 snapshots in all, and 256 made by hand. Also new: what secure snapshots do when the array is full.

### 2027-01-01 — NSX tasks, backup and upgrades, rewritten

- **[NSX tasks](virtualization/vmware/products/nsx/operations/procedures.md):** much shorter, and step by step in NSX Manager. **Corrected:** tags set with PowerCLI are vCenter tags. NSX groups don't see them, so a rule could protect nothing. Check your groups if you used that command.
- **[NSX backup and restore](virtualization/vmware/products/nsx/operations/backup-restore.md):** the old backup command had a mistake and couldn't work. Check that your backups run. The page now has the full restore steps.
- **[NSX upgrade](virtualization/vmware/products/nsx/operations/install-upgrade.md):** for NSX 4.2, the managers come **last**, not first.

### 2027-01-01 — How MySQL, PowerShell, Python and Cisco DCNM work, checked again

- **[MySQL and MariaDB](compute/linux/mysql/architecture/how-it-works.md):** semi-synchronous copies go back to not waiting after 10 seconds, and the app doesn't notice. The page now also says where the two products differ.
- **[PowerShell](automation/powershell/architecture/how-it-works/index.md):** many errors don't stop a script. One line at the top changes that.
- **[Python](automation/python/architecture/how-it-works/index.md):** one environment per project, which versions still get fixes, and when doing several things at once helps.
- **[Cisco DCNM](san/cisco/cisco-dcnm/architecture/how-it-works.md):** corrected. The two-server form uses two built-in databases, not a shared external one. The sizes now come from Cisco's guide.

### 2027-01-01 — How Active Directory, Windows and Linux work, checked again

- **[How Active Directory works](compute/windows-server/active-directory/architecture/how-it-works.md)** is new and shorter. A change reaches another site only every **3 hours** by default. So a new user who is missing in a branch isn't always a fault.
- The *infrastructure master* may be on any domain controller when all of them are global catalogs. The old page said it may not.
- **[How Windows Server works](compute/windows-server/architecture/how-it-works/index.md):** what to look at first, and why you can't change from Server Core to the desktop later.
- **[How Linux works](compute/linux/architecture/how-it-works/index.md):** where a start can stop, and what the numbers for memory and load really mean.

### 2027-01-01 — How PowerMax, ONTAP and Ceph work, checked again

- **[How PowerMax works](storage/products/dell/powermax/architecture/how-it-works.md)** now describes the 2500 and 8500. The old page described the parts of much older models.
- **[How ONTAP works](storage/products/netapp/ontap/architecture/how-it-works.md):** a cluster has up to **24 nodes**, not 24 pairs. New: when *Sync* can still lose data, and who starts the change when a whole site is lost.
- **[How Ceph works](storage/products/ceph/architecture/how-it-works/index.md):** if half of the monitors or more are gone, **treat it as a full outage**. The old page made it sound harmless. Its settings for faster repair don't work in new versions, so there's a new way.

### 2027-01-01 — How ESXi and NSX work, checked again

- **[How NSX works](virtualization/vmware/products/nsx/architecture/how-it-works.md)** is new and shorter. The old sizes of the Edge nodes were wrong: a Large one is for **2 to 10 Gbps**, not 100. The DHCP server runs on the Edge nodes, not on the hosts.
- **[NSX ports](virtualization/vmware/products/nsx/architecture/ports.md):** the hosts connect **to** the Managers on 1234 and 1235. The old page had it the other way round, and listed ports that we couldn't confirm. **If you made firewall rules from it, check them.**
- **[How ESXi works](virtualization/vmware/products/esxi/architecture/how-it-works.md)** is new and shorter. It says which start disk to use (at least 32 GB, better 128 GB), and how to go back after a bad update.
- The logs of NSX had wrong paths on four pages.

### 2027-01-01 — vSAN repairs, vCenter sizes and smaller diagrams

- **vSAN repairs:** the old page said that a missing copy first becomes "degraded" and is then repaired. That was wrong. A broken disk is repaired **at once**. Only a missing host gets 60 minutes. [Component States](virtualization/vmware/products/vsan/architecture/component-states.md).
- **[How vSAN works](virtualization/vmware/products/vsan/architecture/how-it-works.md)** is new: RAID-5 needs only 3 hosts with ESA, and vSAN reads from all copies, not first from the host of the machine.
- **vCenter sizes** were those of version 7, and too small. [The sizes for 8 and 9](virtualization/vmware/products/vcenter/architecture/how-it-works.md).
- The diagrams of vSAN, vCenter and [NSX](virtualization/vmware/products/nsx/architecture/how-it-works.md) now fit on a phone.

### 2027-01-01 — CyberArk and Venafi overview pages corrected

- **CyberArk standards:** the old page showed made-up limits as if they were rules. Now you see the vendor's defaults next to a suggestion. [Design Standards](security/products/cyberark/architecture/design-standards/index.md).
- **CyberArk 14.4 and 14.0 are at the end of support.** [Overview](security/products/cyberark/index.md).
- **How the parts connect**, and how many servers to start with. [Architecture](security/products/cyberark/architecture/index.md).
- **Venafi has a new name:** Trust Protection Foundation. [Which name is which](security/products/venafi/index.md).
- Nothing was run on a real system.

### 2027-01-01 — Learning paths and overview pages rewritten

- **13 learning paths** are now short: what to read, what to try on a test system, and how to know that you're ready. Start with [VMware](virtualization/vmware/topics/learning-path/index.md), [Terraform](automation/terraform/learning-path/index.md), [Python](automation/python/learning-path/index.md) or [PowerShell](automation/powershell/learning-path/index.md).
- **35 overview pages** for PowerShell, Terraform, ONTAP, ESXi, vCenter, vSAN and NSX say what each page is really about. New: links to ports and known issues.
- **Old pictures replaced:** 18 pictures showed licence versions that no longer exist, old product names, or nothing useful. Small new diagrams took their place.
- **10 more pages** had diagrams with half-cut names or wrong arrows. All are drawn again.
- **NSX:** the first NSX Manager isn't protected from your own firewall rules by itself. The [NSX security page](virtualization/vmware/products/nsx/security/index.md) says what to do.

## December 2026

### 2026-12-31 — Networking, security and questions pages rewritten

- **[Networking troubleshooting](networking/troubleshooting/index.md)** was a list of commands without explanations. Now it's seven steps, from the cable to the packet size.
- **[Security troubleshooting](security/troubleshooting/index.md):** the file names for Duo were wrong. It now also warns that Duo lets people in with only a password when it can't be reached, unless you change that.
- **[Log retention](security/operations/log-retention/index.md):** how to set it in Splunk, Elasticsearch, Graylog and Linux, and two traps that delete logs too early or never.
- **Ports for [MySQL](compute/linux/mysql/architecture/ports.md) and [PostgreSQL](compute/linux/postgresql/architecture/ports.md):** new MySQL clusters use another port than the old page said.
- **[ONTAP standards](storage/products/netapp/ontap/architecture/design-standards.md)** and the questions pages for Python, Dell Unity, NetApp and VMware are new. A saved Unity configuration can't be restored by you, only by Dell.

### 2026-12-31 — Fourteen more VMware pages rewritten

- **vSAN ports:** the old lists had a port that vSAN doesn't use, and left out the one that keeps the cluster together. If you built firewall rules from them, [compare them now](virtualization/vmware/products/vsan/architecture/ports.md). The ports for Fault Tolerance were wrong too.
- **Certificates in vCenter:** the old page named the wrong menu options. One of them replaces far more than you want. The [new page](virtualization/vmware/products/vcenter/security/encryption.md) explains all eight.
- **Going back after an ESXi update** is possible, although the old page said no. See [the steps](virtualization/vmware/products/esxi/operations/install-upgrade.md#go-back).
- **Known issues** for [ESXi](virtualization/vmware/products/esxi/troubleshooting/known-issues.md) and [vSAN](virtualization/vmware/products/vsan/troubleshooting/known-issues.md) now only list faults that Broadcom has confirmed, each with a link.
- **Backup of ESXi settings:** the old page had no steps. The [new one](virtualization/vmware/products/esxi/operations/backup-restore.md) shows how to save and restore them.

### 2026-12-31 — Standards for servers and scripts rewritten

- **[Linux](compute/linux/architecture/design-standards/index.md):** the old page said both "always ask for a password" and "never ask" for `sudo`. It also called unencrypted log traffic TLS. If you copied that line, your logs aren't encrypted.
- **[Windows Server](compute/windows-server/architecture/design-standards/index.md):** it had two different sizes for the Security log, and told you to fill in `TrustedHosts`. In a domain, leave that empty.
- **[PowerShell](automation/powershell/architecture/design-standards/index.md) and [Python](automation/python/architecture/design-standards/index.md):** the old pages were code without any explanation. The new examples were tested.
- **Terraform:** four pages are new, with [diagnostics](automation/terraform/troubleshooting/diagnostics/index.md) that keep state copies and logs private.

### 2026-12-31 — Cheat sheets rewritten

- **15 [cheat sheets](reference/cheat-sheets/index.md) are new:** vSphere, vSAN, NSX, VCF, Kubernetes, the Aria products, ONTAP and Pure FlashArray. Commands that only read are apart from commands that change something.
- **Pure FlashArray:** six commands on the old sheet aren't in any public guide, for example those for snapshots and performance. They're gone.
- **NSX:** seven commands on the old sheets don't exist. The two NSX sheets now have their own jobs: one for the API, one for the command line.
- **ONTAP:** the sheet now warns that restoring a snapshot removes everything written after it.
- **Two new checks** compare NSX and `govc` commands with the official lists, and stop pages that claim to be for every product.

### 2026-12-31 — Day-one guides and decision pages rewritten

- **Day-one guides** for [NSX](reference/quick-start/nsx-day1.md), [Pure FlashArray](reference/quick-start/pure-flasharray-day1.md) and [Veeam](reference/quick-start/veeam-day1.md): what to look at in the first hour, without changing anything.
- **Important correction:** Pure **ActiveDR** is asynchronous. The page for [choosing a design](reference/decision-trees/index.md#storage-that-loses-nothing) said that it loses no data. That's ActiveCluster.
- **Checked again:** [vSAN policies](reference/decision-trees/vsan-policy.md), [NSX topology](reference/decision-trees/nsx-topology.md), [recovery tools](reference/decision-trees/dr-tool.md), [Aria products](reference/decision-trees/aria-selection.md) with their names in VCF 9, the [maps](reference/interaction-map/index.md), and the [security questions](security/operations/faq.md).

### 2026-12-31 — Emergency playbooks rewritten

- **Five playbooks** for the first minutes: [ransomware](reference/incident-response/ransomware-detection.md), [vCenter down](reference/incident-response/vcenter-unreachable.md), [host disconnected](reference/incident-response/host-disconnected.md), [storage full](reference/incident-response/storage-array-full.md) and [replication behind](reference/incident-response/replication-lag-alert.md). Each says what to do first, and what not to do.
- **Corrected:** a vCenter restore starts from the installer, not from its management page. vSphere HA doesn't wait 5 minutes.
- **Safer:** never start a VM on a second host before you know that the first one is off.

### 2026-12-31 — AWS and Horizon: commands checked

- **Horizon:** the [cheat sheet](reference/cheat-sheets/horizon.md) is new. The old one showed `vdmadmin -S` as a summary, but that option removes a Connection Server.
- **AWS:** more than 400 AWS commands were compared with AWS's own pages. All of them exist. Four pages got a small fix.
- **Amazon EVS:** the command for the [add-on depot](cloud/aws/evs/operations/install-upgrade.md) now needs the environment, and there's a way to replace an address that others have seen.
- **A new check** finds wrong AWS commands from now on.

### 2026-12-31 — PowerShell: Windows and Veeam commands checked

- **Windows:** all PowerShell commands in code blocks were compared with Microsoft's own pages. Only one of them doesn't exist, and it's fixed.
- **Veeam:** eleven commands on two pages don't exist. The [Veeam PowerShell cheat sheet](reference/cheat-sheets/veeam-powershell.md) is new.
- **Veeam with ONTAP SnapVault:** the [runbook](storage/runbooks/veeam-ontap-snapvault-integration.md) is rewritten from Veeam's guide, with the limits that make a job fail and a safe restore test.
- **A new check** finds such commands and options from now on.

### 2026-12-31 — VMware: safer NSX and ESXi scripts

- **NSX:** several health checks read fields that don't exist. They printed nothing, and that looked healthy. The [NSX health checks](virtualization/vmware/products/nsx/operations/health-checks.md) are new, with one tested [read-only script](virtualization/vmware/products/nsx/operations/scripts.md).
- **ESXi:** the old scripts switched off the certificate check or signed in as `root`. One [read-only script](virtualization/vmware/products/esxi/operations/scripts.md) replaces them.
- **NSX certificates:** the steps asked for a private key that you never get, because it stays inside NSX. The [new steps](virtualization/vmware/products/nsx/security/encryption.md) work without it.
- **NSX virtual IP:** the API step used the wrong method. It's [corrected](virtualization/vmware/products/nsx/deploy/index.md).
- **Two new checks** now find wrong NSX API addresses and unsafe code on every page.

### 2026-12-31 — VMware: PowerCLI and esxcli commands checked

- **Every PowerCLI and `esxcli` command in a code block** was compared with Broadcom's own list. `esxcli` was nearly all right. About 30 PowerCLI lines used options or fields that don't exist. They're fixed, and a new check finds such errors from now on.
- **vSAN space:** several commands calculated with fields that don't exist, so the result was empty or wrong. See [vSAN procedures](virtualization/vmware/products/vsan/operations/procedures.md).
- **vSAN encryption and storage policies:** the PowerCLI steps now use the commands that exist. See [vSAN encryption](virtualization/vmware/products/vsan/security/encryption.md).
- **Scripts replaced** for [vSAN](virtualization/vmware/products/vsan/operations/scripts.md) and [vCenter](virtualization/vmware/products/vcenter/operations/scripts.md). The old ones switched off the certificate check, and one could never run.
- **Full vSAN datastore:** the page suggested removing a disk to get space back. That makes it worse, so it's [corrected](reference/incident-response/storage-array-full.md).

### 2026-12-31 — NetApp ONTAP: commands and scripts checked

- **Every ONTAP command on the site** was compared with NetApp's own list. About 30 used options that don't exist. They're fixed, and a new check finds such errors from now on.
- **[Scripts](storage/products/netapp/ontap/operations/scripts.md) replaced.** The old ones could show green when they got no answer. The two new ones say so, and never need the admin password.
- **[Procedures](storage/products/netapp/ontap/operations/procedures.md), [upgrade](storage/products/netapp/ontap/operations/install-upgrade.md) and [backup](storage/products/netapp/ontap/operations/backup-restore.md) rewritten:** shorter, with the check after each task, and which version can go to which.
- **[Day 1 with ONTAP](reference/quick-start/ontap-day1.md):** what to look at in the first hour, without changing anything.
- **Corrected:** ONTAP locks local accounts after 5 wrong passwords. The [hardening page](storage/products/netapp/ontap/security/hardening.md#account-lockout-policy) said it can't.

### 2026-12-31 — Brocade switches: commands that work

- **11 [Fabric OS](san/brocade/fabric-os/index.md) pages rewritten.** Several commands on them didn't exist or did something else, for example `portdisable --range`. All were checked against Broadcom's own list.
- **[Add a zone](san/brocade/fabric-os/operations/procedures.md#add-a-zone)** now shows how to look at your change *before* it's active, and how not to switch off other servers.
- **[Firmware](san/brocade/fabric-os/operations/install-upgrade.md):** the old command upgraded only one half of a director.
- **[First setup](san/brocade/fabric-os/deploy/index.md)** in the right order, **[health checks](san/brocade/fabric-os/operations/health-checks.md)** with the good answer for each command, and a [command list](san/brocade/fabric-os/operations/cli-reference.md) that starts with those that only read.
- **[Scripts](san/brocade/fabric-os/operations/scripts.md):** the old Windows report always showed 0 errors. It's replaced.

### 2026-12-31 — Less filler, real descriptions

- **292 pages cleaned.** The same sentences were on many products. They are gone, or say something useful now: who may do a step, what to check after it, and how to go back.
- **63 pages** have a real summary now, and not only a list of their headings. 173 descriptions no longer stop in the middle of a sentence.
- **Six release-notes pages had version tables that nobody had checked.** [Unity](storage/products/dell/unity/release-notes.md) and [Secure Connect Gateway](storage/products/dell/secure-connect-gateway/release-notes.md) now have Dell's real versions. [NetApp](storage/products/netapp/release-notes.md), [Everpure](storage/products/pure/release-notes.md), [VMware](virtualization/vmware/release-notes.md) and [Security](security/release-notes.md) lead to the right page for each product.

### 2026-12-31 — Upgrades, VxRail nodes, firewall checks and Azure OpenAI

- **[Going back after a VMware upgrade](virtualization/vmware/reference/upgrade-readiness/rollback-planning.md):** what can be undone, and which steps are final. Two commands that don't work are gone. New [checks after the upgrade](virtualization/vmware/reference/upgrade-readiness/post-upgrade-validation.md) compare with before.
- **VxRail:** [take one node out](virtualization/vmware/products/vxrail/operations/node-maintenance.md), [check one node](virtualization/vmware/products/vxrail/operations/node-health-review.md) and [checks before an update](virtualization/vmware/products/vxrail/operations/pre-upgrade-checks.md) now have real steps.
- **[Firewall and VPN checks](networking/security/index.md):** step by step, and not only a list of commands.
- **Azure OpenAI:** [monitoring](cloud/ai/azure-openai/monitoring/index.md) with the right metric names, [security](cloud/ai/azure-openai/security/index.md) and [networking](cloud/ai/azure-openai/networking/index.md) in a safe order.

### 2026-12-31 — VMware topics and Amazon Bedrock: corrected from the makers

- **[VMware gotchas](virtualization/vmware/reference/gotchas/index.md):** short, and each point has a source. A vSAN command that doesn't exist and a wrong VCF upgrade order are gone.
- **Ten [VMware topics](virtualization/vmware/topics/index.md)** in plain words: vMotion, recovery, time and names, packet loss, slow storage, upgrade order, checks, maintenance, slow VMs and snapshots.
- **[Amazon Bedrock](cloud/ai/aws-bedrock/index.md):** models now switch themselves on. **[Agents](cloud/ai/aws-bedrock/agents/index.md) are closed to new customers** since July 30, 2026.

### 2026-12-31 — Pictures that said nothing are gone

- 383 pages showed a picture with the same boxes for every product, only their own headings with arrows, or a box that said "0 steps". They are gone, so you see the useful part sooner.
- 21 pages got a real drawing instead, for example [vMotion](virtualization/vmware/topics/drs-vmotion-behavior/index.md), [what happens after a host fails](virtualization/vmware/topics/recovery-behavior/index.md) and [packet loss](virtualization/vmware/topics/network-packet-loss/index.md).

### 2026-12-31 — VMware licences and end dates: corrected from Broadcom

- **[End dates](virtualization/vmware/reference/lifecycle/index.md):** support for vSphere 8, NSX 4, VCF 5.2 and Aria 8.18 ends on October 11, 2027. **VCF 9.0 ends even earlier**, so go to 9.1.1 or newer.
- **[Licences](virtualization/vmware/reference/licensing/index.md):** vSphere Foundation has all of vSAN. Version 9 needs a report every 180 days. The two old pages contradicted each other.
- **[HA](virtualization/vmware/topics/ha-admission-control/index.md), [host isolation](virtualization/vmware/topics/host-isolation-response/index.md) and [failure domains](virtualization/vmware/topics/cluster-failure-domains/index.md):** new in plain words, without the commands that didn't exist.
- **[Data governance](security/data-protection/data-governance/index.md)** has all its steps again.

### 2026-12-31 — Section overviews: start with what you need

- **18 overview pages are new.** [Security](security/index.md), [Networking](networking/index.md), [Backup](backup/index.md) and [VMware](virtualization/vmware/index.md) now start with the problem, not with a list of products.
- **Small diagrams you can read on a phone,** for example where a [network connection](networking/index.md) stops, or why a [server is slow](compute/index.md).
- **VxRail:** what to check before you [replace a part](virtualization/vmware/products/vxrail/hardware/index.md), and the [update](virtualization/vmware/products/vxrail/lifecycle/index.md) in five steps.

### 2026-12-31 — Storage overviews: find the right page faster

- **12 storage overview pages are new:** [Storage](storage/index.md) now starts with what you need: something is broken, a task, or a plan. [Storage products](storage/products/index.md) has a table by task.
- **Ceph:** what each health warning means and where to go, in [Troubleshooting](storage/products/ceph/troubleshooting/index.md), and what to do before you restart a server, in [Operations](storage/products/ceph/operations/index.md).
- **Repaired diagrams:** [DNS](networking/troubleshooting/dns-resolution/index.md), [network connection](networking/troubleshooting/network-connectivity/index.md) and nine others had lost their arrows or said nothing. A new check finds this in future.

### 2026-12-31 — Azure, VMware and storage exams: what ended and what replaced it

- **Azure AZ-500 has ended.** The security exam is now SC-500, and AZ-400 ends on February 1, 2027. [Azure certifications](certifications/azure/index.md).
- **VMware has five exams for version 9.** The vSphere 8 exam seems to have ended. [VMware exam tracking](certifications/vmware/exam-tracking/index.md).
- **Seven pages that were empty templates now have content,** such as [VMware practice notes](certifications/vmware/practice-notes/index.md) and [storage vendor tracks](certifications/storage/vendor-tracks/index.md).
- **Corrected:** Azure disk speeds, and three of the five [vSphere 8 sample questions](certifications/vmware/vcp-dcv/index.md).

### 2026-12-31 — AWS and AI exams: what ended and what replaced it

- **AWS support plans change on January 1, 2027:** Developer, Business and Enterprise On-Ramp end. The [Cloud Practitioner plan](certifications/aws/cloud-practitioner/index.md) now has the new ones, and about 80 other corrections: free tier, S3, EBS, Aurora, and services that AWS has closed.
- **Azure AI-900 and AI-102 have ended.** Their successors are AI-901 and AI-103. [AI certifications](certifications/ai/index.md).
- **AWS SysOps is now CloudOps Engineer,** and Advanced Networking has its last day on December 31, 2026. [All AWS exams](certifications/aws/exam-tracking/index.md).
- **Corrected:** how AWS decides if a request is allowed. [Weak areas](certifications/aws/weak-areas/index.md).

### 2026-12-31 — Azure Blueprints ends on 31 January 2027

- **Export your blueprints before that day.** What you didn't export is deleted, and the locks from blueprints stop working. [Cloud](cloud/index.md).
- **AWS and Azure side by side,** with the differences that cause mistakes. [Cloud](cloud/index.md#differences-that-cause-mistakes).
- **Corrected:** only *standard* changes are approved in advance. An emergency change still needs approval. [Change Management](itsm/servicenow/change-management/index.md).
- **Which tool for which job:** [Automation](automation/index.md), [Python packages](automation/python/architecture/index.md#which-tool-for-packages), [Cloud AI](cloud/ai/index.md) and [ITSM](itsm/index.md).

### 2026-12-31 — Azure OpenAI: end dates and the v1 API

- **`gpt-4o` version 2024-05-13 ends on Azure on 14 January 2027.** The other `gpt-4o` and `gpt-4.1` versions end on 14 April 2027. [How to change the model](cloud/ai/azure-openai/deployments/index.md#change-the-model).
- **Removed a wrong command:** it was described as a quota request, but it sets up a paid commitment. [Quota](cloud/ai/azure-openai/model-access/index.md#quota).
- **Where is your text processed?** [Global, data zone or region](cloud/ai/azure-openai/deployments/index.md#which-type).
- The examples use the v1 API and Entra ID, without a key. [First request](cloud/ai/azure-openai/index.md#first-request).
- Nothing was run on a real Azure subscription.

### 2026-12-31 — OpenAI pages: gpt-4o stops on 14 January 2027

- **`gpt-4o`, `gpt-4o-mini` and `gpt-4.1` leave the OpenAI API on 14 January 2027.** All examples now use `gpt-6-luna`. [How to move](cloud/ai/openai/index.md#move-away-from-gpt-4o).
- **Corrected:** the page said that API data may be used for training by default. It isn't, unless you agree to it. [Your data](cloud/ai/openai/security-review/index.md#what-happens-to-your-data).
- **Error codes** say whether it helps to try again. [Error codes](cloud/ai/openai/troubleshooting/known-issues.md).
- New limits, prices and tiers. [API notes](cloud/ai/openai/api-notes/index.md).
- The examples were checked against the OpenAI Python package, but not run against the API.

### 2026-12-31 — Labs, thresholds, maps and day 1 guide corrected

- **Monitoring thresholds** now show which numbers come from the **vendor** and which are **our suggestion**. [Thresholds](reference/monitoring-thresholds/index.md).
- **CPU ready** had the wrong unit. [How to turn milliseconds into percent](reference/monitoring-thresholds/index.md#cpu-ready-milliseconds-or-percent).
- **Labs:** VMware Customer Connect is closed, so the download steps were wrong. Lab 4 is for VCF 5 and **not** for VCF 9. [Labs](labs/index.md).
- **What still works when vCenter or NSX Manager is down?** [Management map](reference/interaction-map/management.md#if-this-is-down).
- **First ten minutes of an incident:** [five rules](reference/incident-response/index.md#the-first-ten-minutes).
- **Day 1 with vSphere** now only looks, and changes nothing. [Day 1](reference/quick-start/vsphere-day1.md).
- Nothing was run on a real system.

### 2026-12-31 — SAN pages for Brocade, Cisco and certification corrected

- **Never practise on the production SAN.** Our study plan suggested it. [Safe ways to practise](certifications/san/review-plan/index.md#where-to-practise).
- **Turning zoning off** doesn't always open the SAN. It can also cut off **every** server. [The default zone decides](certifications/san/zoning/index.md#when-no-zone-set-is-active).
- **Cisco's SAN exam 300-625 is retired** since 2023, but our plan still recommended it. [Which exam?](certifications/san/review-plan/index.md#which-exam)
- **Brocade models:** the G730 has up to 128 ports, and fixed switches can also update without stopping traffic. [Models](san/brocade/fabric-os/index.md#models).
- **SANnav is sized by ports,** and not by switches. [Sizes for version 3.0.1](san/brocade/sannav/architecture/index.md#size-of-the-management-portal-version-301).
- **DCNM has no support** since April 2026. The pages now help you to [close it off and move](san/cisco/cisco-dcnm/security/index.md).
- Nothing was run on a real switch.

### 2026-12-31 — Dell storage overview pages and PowerPath security corrected

- **PowerPath appliance (PPMA): our ports were wrong.** It uses 443, 5989 and 9083, and not 8443 and 9988. [The right list](storage/products/dell/powerpath/architecture/ports.md#the-management-appliance-ppma).
- **A sudo rule for monitoring** that can't change anything, and [how to test it](storage/products/dell/powerpath/security/access-control.md#verify).
- **Capacities were too low.** PowerMax 2500 goes up to 8 PBe and the 8500 to 18 PBe. [What PBe means](storage/products/dell/powermax/architecture/index.md#models). The Unity XT 880 goes up to 16 PB raw.
- **Unity XT:** all-flash models are no longer sold, according to resellers. [What to check](storage/products/dell/unity/index.md).
- **PowerScale:** the newer all-flash nodes F210, F710 and F910 are on the list.
- **31 pages** are shorter, with links to known issues, ports and learning paths that were missing.
- Nothing was run on a real system.

### 2026-12-31 — VMware upgrade, inventory and certification pages corrected

- **NSX upgrade order:** our pages disagreed with each other. It depends on the version: NSX 4.2 does the Managers **last**, and VCF 9.1 does them **first**. [The right order](virtualization/vmware/reference/upgrade-readiness/nsx-upgrade.md#the-order-depends-on-the-version).
- **No VM snapshots of NSX Manager or Edge nodes.** The old checklist asked for them, but Broadcom doesn't support them. [Before you start](virtualization/vmware/reference/upgrade-readiness/pre-upgrade-checklist.md#backups).
- **vSphere 7 is out of general support,** and there's no direct way to 9. [Plan](virtualization/vmware/reference/upgrade-readiness/upgrade-planning.md).
- **What you can't undo** in an upgrade. [Three things to do last](virtualization/vmware/reference/upgrade-readiness/vmware-platform-upgrade.md#what-you-cant-undo).
- **Inventory pages** now have scripts that fill in the tables, and one that [finds VMs without a backup](virtualization/vmware/reference/inventory/backup-coverage.md#find-vms-without-a-backup).
- **Certification notes** were empty. Now they're [templates that you can use](virtualization/vmware/reference/certification/index.md).
- Nothing was run on a real system.

### 2026-12-31 — Linux, PostgreSQL and MySQL pages corrected

- **PostgreSQL 14 and MySQL 8.0 are out of support.** [PostgreSQL](compute/linux/postgresql/index.md) and [MySQL](compute/linux/mysql/index.md) now say so, and where to go next.
- **PostgreSQL replication can lose the last commits** unless you set it up as synchronous. The old page said the opposite. [How it works](compute/linux/postgresql/architecture/how-it-works.md#streaming-replication).
- **A forgotten replication slot can fill the disk.** How to see it and limit it. [Slots](compute/linux/postgresql/architecture/how-it-works.md#replication-slots).
- **Don't send every read to a MySQL replica.** The old page advised it, but ProxySQL's own guide warns against it. [The safe way](compute/linux/mysql/architecture/integrations.md#proxysql).
- **MySQL and MariaDB are two products.** Where they differ. [Compare](compute/linux/mysql/index.md#mysql-and-mariadb-are-two-products).
- **Linux error messages:** what each one means and the safe first step. [Look one up](compute/linux/troubleshooting/known-issues.md).
- **SSH keys:** the old page gave the wrong file permissions. [Fix a key that isn't accepted](compute/linux/troubleshooting/known-issues.md#the-key-isnt-accepted).
- The facts come from the vendors' documentation. For MySQL, that was through search results. Nothing was run on a real server.

### 2026-12-31 — Windows Server and SQL Server pages corrected

- **Never put service accounts in Protected Users.** The old learning path said to do it, but their sign-in fails. [New learning path](compute/windows-server/learning-path/index.md).
- **Active Directory ports:** port 9389, which PowerShell needs, was missing. A fixed replication port needs **two** settings, and clients use both ports. [Ports](compute/windows-server/active-directory/architecture/ports.md#fixed-rpc-ports).
- **Windows Server 2025 can block old LDAP apps**, because new domains require signing. [Find them first](compute/windows-server/active-directory/architecture/ports.md#other-apps-and-linux-to-a-dc).
- **SQL Server ports:** there's no fixed port for availability groups. 5022 is only the usual example. [Ports](compute/windows-server/sql-server/architecture/ports.md).
- **New SQL drivers check the certificate.** Why apps fail after a driver update, and the safe fix. [Drivers](compute/windows-server/sql-server/architecture/integrations.md#new-drivers-encrypt-by-default).
- **SQL error numbers:** what each one means and what to check first. [Look one up](compute/windows-server/sql-server/troubleshooting/known-issues.md).
- **Performance limits** now come from Microsoft. The old ones had no source. [Limits](compute/windows-server/troubleshooting/diagnostics/index.md#microsofts-limits).
- **MDT is retired**, and WDS is on its way out. [What to use](compute/windows-server/learning-path/index.md#stage-2-build-one).
- The facts come from Microsoft's documentation. Nothing was run on a real server.

### 2026-12-31 — New SnapMirror pages, and an exam map

- **Storage VM recovery:** all steps with commands, there and back. After a failover, servers with LUNs see nothing until you map the LUNs again. [Read it](storage/products/netapp/snapmirror/operations/svm-dr.md).
- **Active sync:** if the Mediator is down, data is still copied, but no failover is possible. [Read it](storage/products/netapp/snapmirror/operations/active-sync.md).
- **A vault can be healthy and still miss snapshots.** The labels on both sides must be the same. [Labels](storage/products/netapp/snapmirror/architecture/policies-and-topologies.md#labels-why-a-snapshot-isnt-copied).
- **Cloud and S3:** SnapMirror Cloud and SnapMirror S3 are two different features. [Which one do you need?](storage/products/netapp/snapmirror/operations/object-storage.md).
- **Exams:** NS0-165 and NS0-528, with the page to read for each topic. [Map](storage/products/netapp/snapmirror/learning-path/exam-map.md).
- The facts come from NetApp's guides. Nothing was run on a real cluster.

### 2026-12-31 — Phones show design updates right away

- After an update, some phones kept showing the old design. The site now tells them when there's a new one.

### 2026-12-31 — New Commvault pages, and a certification map

- **Check your SQL Server log backups.** An incremental schedule in a plan doesn't back up the logs. [Schedules](backup/products/commvault/operations/plans/index.md#schedules).
- **A green SLA report can hide a gap.** Failed SQL log backups and new servers don't show. [What it leaves out](backup/products/commvault/operations/plans/index.md#does-the-sla-tell-the-truth).
- **Before you upgrade to 11.44:** Threat Scan counts servers for the license in a new way. [Look here first](backup/products/commvault/security/cyber-resilience/index.md#set-it-up).
- **Workloads:** SQL Server, Oracle, Kubernetes, Microsoft 365, Active Directory, Entra ID and Salesforce. What is saved, and what isn't. [Read it](backup/products/commvault/operations/workloads/index.md).
- **Cyber resilience:** find infected backups, and practice a recovery in a cleanroom. [Read it](backup/products/commvault/security/cyber-resilience/index.md).
- **Certifications:** the four levels, and the page to read for each course. Commvault publishes no list of exam topics. [Map](backup/products/commvault/learning-path/exam-map.md).
- The facts come from Commvault's guides. Nothing was run on a real system.

### 2026-12-31 — Diagrams that said nothing are gone

- 73 pages showed the same generic boxes for every product. We removed them.
- Four pages got a real diagram that you can read on a phone: [Dell AIOps](storage/products/dell/dell-aiops/architecture/how-it-works.md), [SnapMirror](storage/products/netapp/snapmirror/architecture/how-it-works.md), [PowerCLI](virtualization/vmware/products/powercli/architecture/how-it-works.md) and [vSphere Replication](virtualization/vmware/products/vsphere-replication/architecture/how-it-works.md).

### 2026-12-30 — The site works better on phones

- **The menu shows where you are.** Before, every submenu was called "Platforms", and the back arrow jumped to the top. Now it goes up one level.
- The icons in the bottom bar are easy to see in light mode, and the gap under page titles is smaller.
- There's one small "back to top" button instead of two.

### 2026-12-30 — Tables now work on phones

- **Wide tables were cut off on phones,** and you couldn't scroll to the missing part. Now you can swipe a wide table sideways, and long text in the first column wraps.
- Very long tables now always appear when you scroll to them.
- A new check in the site audit watches for this.

### 2026-12-30 — CloudIQ is now part of the Dell AIOps section

- **One product, one section.** Dell renamed CloudIQ to Dell AIOps, so the two sets of pages are now [one](storage/products/dell/dell-aiops/index.md). Old links and bookmarks take you to the new page.
- **Dell AIOps can now change your storage.** AI Recommendations can delete unused volumes and install updates after someone confirms. [Decide who may use it](storage/products/dell/dell-aiops/recommendations/index.md#ai-recommendations).
- **How long is data kept?** Up to 2 years, but the 5-minute detail for one volume is gone after 22 days. [Details](storage/products/dell/dell-aiops/architecture/how-it-works.md#how-long-data-is-kept).
- **Turning on monitoring:** the exact setting for each type of system, and the oldest versions that work. [Deploy](storage/products/dell/dell-aiops/deploy/index.md#turn-on-cloud-monitoring).
- **Removed because we couldn't confirm them:** version numbers, a gateway compatibility table, encryption promises and an Aria Operations add-on.
- The facts come from Dell's September 2026 white paper. Nothing was run on a real system.

### 2026-12-30 — Security operations pages corrected

- **Security incidents:** the old page told you to turn off all network cards with PowerShell, and its NSX rule blocked only one direction. [How to isolate a system now](security/incident-handling/operations/procedures/index.md#isolate).
- **Restoring after an attack:** use a backup from before the attacker got in, and change passwords **before** you turn accounts on again. [Restore](security/incident-handling/operations/procedures/index.md#restore).
- **Reporting deadlines:** PCI DSS has no 24-hour rule. The card brands set their own. [Who must be told, and when](security/incident-handling/index.md#who-must-be-told-and-when).
- **ISO 27001 numbers** were from the withdrawn 2013 edition, and the CIS list was version 7. [Current editions](security/compliance-standards/index.md).
- **One table for fixing deadlines** replaces several that disagreed. [How fast to fix](security/vulnerability-management/index.md#how-fast-to-fix).
- **Commands that don't exist** were removed from the update, scan and firewall steps. [Patch procedures](security/patch-compliance/operations/index.md).
- **Coming up:** Microsoft Sentinel leaves the Azure portal after 31 March 2027. [Details](security/security-monitoring/release-notes.md).
- **Six made-up version tables are gone.** You now get real changes with dates.
- The facts come from published documents. Nothing was run on a real production system.

### 2026-12-30 — New NetBackup pages, and an exam map

- **Check what anomaly detection watches.** On a new installation, VMware and database backups may be left out. [Check it](backup/products/netbackup/security/detection-isolation/index.md#check-what-is-watched).
- **Is the second copy really there?** A green backup job tells you only about the first one. [Policies and lifecycle policies](backup/products/netbackup/operations/policies-lifecycles/index.md#is-the-second-copy-really-there).
- **Jobs and backup images:** control jobs. Verify, copy, import and expire backups. [Read it](backup/products/netbackup/operations/jobs-images/index.md).
- **Tuning:** job limits, streams, buffers and faster copies. [Read it](backup/products/netbackup/operations/tuning/index.md).
- **COH-284:** each exam topic, and the page to read for it. [Exam map](backup/products/netbackup/learning-path/exam-map.md).
- There is no page about NetBackup appliances, because we couldn't read those guides.
- The facts come from Cohesity's guides. Nothing was run on a real system.

### 2026-12-30 — New Veeam pages, and an exam map

- **Check your malware settings.** The inline scan is off until you turn it on, and file checks need the index in each job. [Malware detection](backup/products/veeam/security/malware-detection/index.md#turn-it-on).
- **Backup methods and job settings:** which kind of backup to use, and why you see more restore points than you set. [Read it](backup/products/veeam/operations/backup-methods/index.md).
- **NAS, agents and plug-ins:** file shares, physical servers, cloud machines and databases. [Read it](backup/products/veeam/operations/other-workloads/index.md).
- **Veeam ONE:** alarms, automatic fixes, reports and dashboards. [Read it](backup/products/veeam/operations/veeam-one/index.md).
- **Recovery Orchestrator and DataLabs:** plan, test and run disaster recovery. [Read it](backup/products/veeam/operations/recovery-orchestrator/index.md).
- **VMCE+ v13:** each exam objective, and the page to read for it. [Exam map](backup/products/veeam/learning-path/exam-map.md).
- The facts come from Veeam's guides. Nothing was run on a real system.

### 2026-12-30 — Dell Data Domain pages corrected

- **Check your firewall rules.** The old pages listed only TCP 2052 for DD Boost, or 2052 and 2053. Veeam lists TCP 111, 2049 and 2052. [Ports](storage/products/dell/data-domain/architecture/ports.md).
- **Don't turn on a file system that has stopped.** One page said to do it by hand. Contact Dell support instead. [Common issues](storage/products/dell/data-domain/operations/common-issues.md#file-system-isnt-running).
- **Dell recommends DD OS 8.6.1.** The old pages said 7.13. [Versions and dates](storage/products/dell/data-domain/release-notes.md).
- **Commvault doesn't need a DD Boost plug-in.** It's built in. [Integrations](storage/products/dell/data-domain/architecture/integrations.md#commvault).
- **Commands that change settings are gone.** Nobody had checked them, and our pages disagreed with each other. The view-only commands that are left are marked as unchecked. [Commands](storage/products/dell/data-domain/operations/cli-reference.md).
- We don't have Dell's Data Domain guides yet. Nothing was run on a real system.

### 2026-12-30 — Sign-in and access pages corrected

- **vCenter doesn't use SAML or RADIUS for MFA.** It uses OpenID Connect with AD FS, Okta, Microsoft Entra ID or PingFederate. The old steps couldn't work. [MFA for vCenter](security/mfa/operations/index.md#mfa-for-vcenter).
- **LDAP service accounts:** if you followed the old page, take the account out of the **Read-only Domain Controllers** group. That group isn't for service accounts. [New steps](security/ldap-integration/operations/index.md).
- **Replacing a SAML certificate:** add the new one to the application first, then make it active. [Procedure](security/saml-configuration/operations/index.md#replace-the-signing-certificate).
- **Account unlock:** find out what locked the account before you unlock it. [Runbook](security/operations/runbooks/account-unlock/index.md).
- **Kerberos error codes:** two were wrong. [Authentication failures](security/troubleshooting/authentication-failures/index.md).
- **Access reviews** have new steps for Active Directory and Linux. [Procedures](security/access-review/operations/index.md).
- **The made-up version tables are gone.** You now get real changes with dates, for [LDAP](security/ldap-integration/release-notes.md), [MFA](security/mfa/release-notes.md), [SAML](security/saml-configuration/release-notes.md) and [access reviews](security/access-review/release-notes.md).
- The facts come from the vendors' published documents. Nothing was run on a real system.

### 2026-12-30 — Storage runbooks corrected

- **Don't use old copies of the FlashArray with Veeam runbook.** Its snapshot commands didn't exist, and one step changed replication instead. If you followed it, check that your snapshots are there. [New version](storage/runbooks/flasharray-veeam-pure-protection.md).
- **Don't use old copies of the vSAN stretched cluster runbook.** It had a made-up repair command and a failure test that didn't test a site failure. [New version](storage/runbooks/vsan-stretched-cluster-setup.md).
- **DR failover with SRM and SnapMirror** now says who controls the mirror, and what to do before you move back. [Runbook](storage/runbooks/dr-failover-vmware-srm-snapmirror.md).
- **NSX rules with Active Directory:** NSX can't see vCenter tags, so make the tags in NSX. The page also explains how not to lock yourself out. [Runbook](storage/runbooks/nsxt-microsegmentation-ad-integration.md).
- **The general failover recipe is gone,** because the right order depends on the product. [Storage runbooks](storage/runbooks/index.md).
- **Known issues** now covers 25 storage products. [Find yours](storage/troubleshooting/known-issues.md).
- The facts come from the vendors' published documents. Nothing was run on a real system.

### 2026-12-29 — VMware health checks rewritten

- **Don't trust old copies of the vSAN object check.** It printed lines even when everything was healthy. Another command, for capacity, didn't show capacity at all. 13 more VMware pages are corrected. [vSAN health checks](virtualization/vmware/products/vsan/operations/health-checks.md).
- **7 health-check pages rewritten** in plain English for vSphere 8.0. [Daily Health Check](virtualization/vmware/operations/health-checks/daily-health-check.md).
- **vSAN limits now follow Broadcom's rules,** which depend on your cluster, instead of one fixed percentage. [Capacity Review](virtualization/vmware/operations/health-checks/capacity-review.md).
- **Time check corrected:** the old command didn't show how wrong a host's clock is. [Morning Health Check](virtualization/vmware/operations/morning-health-check/index.md).
- The facts come from Broadcom's and Veeam's documents. Nothing was run on a real system.

### 2026-12-29 — Cisco MDS pages rewritten

- **Update MDS switches to NX-OS 9.4(5a).** Cisco published security holes rated up to 9.8 in October 2026, and 9.3 and older get no fix. [What to run](san/cisco/mds/release-notes.md).
- **25 pages rewritten or corrected** in plain English for NX-OS 9.4. The old ones had commands from other Cisco products, which don't work on MDS.
- **Corrected sizes:** the 9706 has up to 192 ports, and the 9710 up to 384. [Models and limits](san/cisco/mds/architecture/design-standards.md).
- **Don't mix up `feature npiv` and `feature npv`.** The second one erases the switch. [Blade switches and virtual machines](san/cisco/mds/architecture/integrations.md#blade-switches-and-virtual-machines).
- **New backup script,** which keeps only complete backups. All scripts passed 32 tests with a stand-in for the switch. [Scripts](san/cisco/mds/operations/scripts.md).
- **Two switches lose support soon:** the 9396S in June 2027 and the 9148S in August 2028.
- The facts come from published excerpts of Cisco's guides. Nothing was run on a real switch.

### 2026-12-29 — Nexus Dashboard pages rewritten

- **Update Nexus Dashboard to 4.3.1.175 or later.** Cisco published critical flaws in September 2026, and 4.2 and older get no fix. [How to upgrade](san/cisco/nexus-dashboard/operations/install-upgrade.md).
- **27 pages rewritten** in plain English for 4.3.1. The old ones described the separate services and menus of 3.x.
- **Corrected ports:** SNMP traps go to 2162, not 162. [Ports](san/cisco/nexus-dashboard/architecture/ports.md).
- **Before you activate a zoneset, read the differences.** If zones disappear, cancel. [How to add a zone](san/cisco/nexus-dashboard/operations/procedures.md#add-a-zone).
- **Wrong passwords don't lock an account by default.** [How to change that](san/cisco/nexus-dashboard/security/hardening.md#lock-accounts-after-wrong-passwords).
- **One script,** tested with a stand-in server: [check your fabrics and open problems](san/cisco/nexus-dashboard/operations/scripts.md).
- The facts come from published excerpts of Cisco's guides. Nothing was run on a real cluster.

### 2026-12-29 — Commvault pages rewritten

- **27 pages rewritten** in plain English for Commvault 11.44 LTS, checked against Commvault's guides, command list and API pages.
- **Before you upgrade to 11.40 or newer:** clients on 11.24 or older lose the connection, and the processor needs AVX. [How to upgrade](backup/products/commvault/operations/install-upgrade/index.md).
- **Never go back to a VM snapshot of the CommServe.** The old page suggested one before an upgrade. [What to do instead](backup/products/commvault/operations/backup-restore/index.md#recover-the-commserve).
- **Two-factor doesn't cover people with single sign-on.** [What to do](backup/products/commvault/security/authentication/index.md#two-factor).
- **New main servers belong on Linux.** Installing them on Windows is deprecated. [Deploy](backup/products/commvault/deploy/index.md).
- **Removed:** menus and errors that don't exist, invented sizes, and empty pages. **Corrected:** the release table, now with 11.45.
- **Three scripts,** tested with a stand-in server: [check everything, find old backups, export jobs](backup/products/commvault/operations/scripts/index.md).
- Nothing was run on a real Commvault system.

### 2026-12-29 — NetBackup pages rewritten

- **27 pages rewritten** in plain English for Cohesity NetBackup 11.3, checked against Cohesity's guides, command list and API files.
- **Before you upgrade to 11.3:** the upgrade fails if the old access control (NBAC) is set up, and the Java console is gone. [How to upgrade](backup/products/netbackup/operations/install-upgrade/index.md).
- **Your encryption keys may be missing from the catalog backup.** That's the default. [How to fix it](backup/products/netbackup/security/encryption/index.md#dont-lose-the-keys).
- **MongoDB Ops Manager:** incremental backups can miss data without any error. [Known issues](backup/products/netbackup/troubleshooting/known-issues.md).
- **Removed:** buttons that don't exist, a list of scripts that never existed, and empty pages.
- **New:** what to do for the most common [status codes](backup/products/netbackup/troubleshooting/common-issues/index.md), and how to [recover the catalog](backup/products/netbackup/operations/backup-restore/index.md#recover-the-catalog).
- **Three scripts,** tested with a stand-in server: [check jobs, find old backups, export jobs](backup/products/netbackup/operations/scripts/index.md).
- Nothing was run on a real NetBackup server.

### 2026-12-29 — Veeam pages rewritten

- **26 pages rewritten** in plain English for Veeam Backup & Replication 13.2 and 12.3.2, checked against Veeam's guides, release notes and API list.
- **Security:** run 13.1.2 or later, or 12.3.2 P5. In older builds, even a read-only user could read saved passwords. One hole stays open in version 12. [Check your version](backup/products/veeam/release-notes.md#security-fixes).
- **Support for version 12 ends in February 2027.** [How to upgrade](backup/products/veeam/operations/install-upgrade/index.md).
- **Dangerous advice removed:** deleting "orphaned" backups to get space, stopping the Veeam service while jobs run, and wrong steps for a planned failover.
- **Roles corrected:** two roles on the old page never existed. [The real ones](backup/products/veeam/security/access-control/index.md).
- **Three scripts,** tested with a stand-in server: [check jobs, find old backups, export runs](backup/products/veeam/operations/scripts/index.md).
- Nothing was run on a real Veeam server.

### 2026-12-29 — Confluence pages rewritten

- **22 pages rewritten** in plain English for Confluence Data Center and Cloud, checked against Atlassian's documentation and API lists.
- **Security:** Confluence needs at least 11.1.0, 10.2.22 or 9.2.31. [Check your version](itsm/confluence/release-notes.md#security-fixes).
- **Data Center ends on March 28, 2029,** and 9.2 already on March 31, 2027. [See all dates](itsm/confluence/release-notes.md#supported-versions).
- **Dangerous steps removed:** a database setting that Atlassian warns about, changes in database tables (one was from Jira), and deleting the search index.
- **Wrong facts corrected:** the [cluster port](itsm/confluence/architecture/ports.md) is 5801, the search index is on each node, and several tools and API addresses never existed.
- **Five scripts,** tested with stand-ins: [checks and old pages](itsm/confluence/operations/scripts/index.md), and [backup and restore](itsm/confluence/operations/backup-restore/index.md).
- Nothing was run on a real Confluence server.

### 2026-12-29 — Jira pages rewritten

- **22 pages rewritten** in plain English for Jira Data Center and Cloud, checked against Atlassian's documentation and API lists.
- **Security:** Jira needs at least 11.3.15 or 10.3.29. The first fix in October brought new holes. [Check your version](itsm/jira/release-notes.md#security-fixes).
- **Data Center ends on March 28, 2029.** The old pages had wrong end dates. [See all dates](itsm/jira/release-notes.md#supported-versions).
- **Dangerous steps removed:** ending all database sessions, deleting the search index, and opening Java remote control without a password.
- **Wrong facts corrected:** Jira doesn't use Hazelcast, but two other [ports](itsm/jira/architecture/ports.md) that must stay closed. Some settings and API addresses never existed.
- **Five scripts,** tested with stand-ins: [checks and bulk changes](itsm/jira/operations/scripts/index.md), and [backup and restore](itsm/jira/operations/backup-restore/index.md).
- Nothing was run on a real Jira server.

### 2026-12-29 — Git pages rewritten

- **22 pages rewritten** in plain English for Git, GitLab and GitHub, checked against their documentation.
- **Security:** Git had a serious problem until October 2026. [Check your version](itsm/git/release-notes.md#git).
- **Tested with Git 2.50.1.** Some results are surprising:
    - `git bundle verify` says *okay* for a [damaged backup](itsm/git/operations/backup-restore/index.md)
    - `--force-with-lease` can [still delete a colleague's work](itsm/git/operations/procedures/index.md#force-push-safely)
    - After you revert a merge, [merging again brings nothing back](itsm/git/operations/procedures/index.md#undo)
- **Wrong steps removed:** the old pages upgraded the GitHub Enterprise Server replica first. [The primary goes first](itsm/git/operations/install-upgrade/index.md#with-a-replica). They also turned off certificate checks.
- **Three new scripts** replace the old ones. If you used the old ones, read [the note](itsm/git/operations/scripts/index.md).
- Nothing was run on a real GitLab or GitHub server.

### 2026-12-29 — Ansible pages rewritten

- **21 pages rewritten** in plain English for Ansible and Ansible Automation Platform, checked against the Ansible and Red Hat documentation.
- **Tested with real Ansible** (ansible-core 2.22.1) and made-up servers. The tests found problems that the old pages didn't mention:
    - Ansible ends with code 0 [when no server matched](automation/ansible/architecture/how-it-works/index.md#exit-codes)
    - A rolling update [goes on when a server becomes unreachable](automation/ansible/operations/scripts/index.md#rolling-update)
    - A change of the vault password [can stop halfway](automation/ansible/security/encryption/index.md#change-the-vault-password)
- **Old scripts removed.** Two could give a false OK, and one could put back an old database password. If you used them, read [the note](automation/ansible/operations/scripts/index.md).
- **Security fixes:** the old pages turned off host key checks and put passwords in commands.
- **New:** [the way to platform 2.7](automation/ansible/operations/install-upgrade/index.md#upgrade-the-platform-to-27), which has no RPM installer.
- Nothing was run on real servers, on Windows, or on the platform.

### 2026-12-29 — GitHub Actions pages rewritten

- **21 pages rewritten** in plain English for GitHub Actions and your own runners, and checked against GitHub's documentation.
- **Security fixes:** the old pages printed all variables in logs, put secrets in commands, and stored a Vault token as a secret. See [Hardening](automation/github-actions/security/hardening/index.md) and [Authentication](automation/github-actions/security/authentication/index.md).
- **A script was removed** that wrote a Vault token to `/tmp`. If you used it, read [the note](automation/github-actions/operations/scripts/index.md).
- **New:** [how long a runner version works](automation/github-actions/release-notes.md#how-long-does-a-runner-version-work), the longer [OIDC names](automation/github-actions/security/authentication/index.md#sign-in-to-a-cloud-without-a-key) since July 2026, and [error messages](automation/github-actions/troubleshooting/known-issues.md).
- **Four small scripts** that only read. They were tested, but the runner check only with made-up runners.
- The commands for your own runners were **not** run on a real runner.

### 2026-12-29 — Certificate pages rewritten

- **22 pages rewritten** for certificates and your own certificate authority (AD CS), and the backup page was corrected.
- **A dangerous mistake is fixed:** the old page used the wrong number to revoke a stolen key. The right one is **1**. See [Revoke a certificate](security/certificates/operations/procedures/index.md#revoke-a-certificate).
- **New:** [how to find unsafe templates](security/certificates/security/hardening/index.md#check-the-templates), [error codes](security/certificates/troubleshooting/known-issues.md), and a tested [script to check a CRL](security/certificates/operations/scripts/index.md#check-a-crl).
- **Shorter lifetimes:** see [all dates](security/certificates/release-notes.md) for public certificates.
- **Removed:** five scripts that never existed, passwords in commands, and advice to copy files into the wrong folder.
- The `openssl` commands were tested. The Windows commands were **not** run on a real CA.

### 2026-12-29 — Venafi pages rewritten

- **19 pages rewritten** for Venafi, which is now called *Trust Protection Foundation*, from Palo Alto Networks.
- **Upgrade to 26.2:** see [which way you can go, and what can break](security/products/venafi/operations/install-upgrade/index.md). Logs can stop, and old Windows servers can't read new PKCS#12 files.
- **Old versions:** 24.3 and older get no more fixes.
- **Support has moved.** Cases go only through the [new portal](security/products/venafi/troubleshooting/escalation/index.md).
- **Certificate checks:** by default, Venafi doesn't check the certificate of other servers. See [how to turn it on](security/products/venafi/security/encryption/index.md#check-other-servers).
- **Removed:** servers, roles, scripts and log files that never existed.
- Nothing was run on a real Venafi server.

### 2026-12-29 — CyberArk pages rewritten

- **16 pages rewritten** for CyberArk PAM Self-Hosted, which is now called *Idira*: setup, daily work, security and fixes.
- **Keys:** the old page said that the master key is split between several people. That's another product. See [how the keys really work](security/products/cyberark/security/encryption/index.md#the-keys).
- **DR Vault:** new steps to [switch over](security/products/cyberark/operations/backup-restore/index.md#switch-to-the-dr-vault) **and back**.
- **Upgrades:** the old order was wrong and could stop password changes. See [the right order and the end of support](security/products/cyberark/operations/install-upgrade/index.md).
- **Recording:** it's on by default, but only works if sessions [must go through the PSM](security/products/cyberark/security/access-control/index.md#the-master-policy).
- **Error codes:** some were invented. The [new list](security/products/cyberark/troubleshooting/known-issues.md) is from the vendor.
- Nothing was run on a real Vault.

### 2026-12-29 — Terraform pages rewritten

- **13 pages rewritten** for Terraform: setup, daily work, security and fixes.
- **Drift check:** the old check for GitHub could never tell you that something changed. See [a check that turns red](automation/terraform/operations/health-checks/index.md#check-for-drift-in-github).
- **GitHub:** the old workflow changed production with a plan that nobody had seen. The new one applies [exactly the plan you approved](automation/terraform/deploy/index.md#use-github), without fixed keys.
- **Passwords:** `sensitive` only hides them on the screen. See [how to keep them out of the state](automation/terraform/security/encryption/index.md#keep-passwords-out-of-the-state).
- **Damaged state?** There are now [tested steps to go back](automation/terraform/operations/backup-restore/index.md#go-back-to-an-older-state).
- **Two scripts:** one [stops when too much would be deleted](automation/terraform/operations/scripts/index.md#change-one-project-safely), the other checks many projects.
- Nothing was run on a production server.

### 2026-12-29 — PowerShell pages rewritten

- **13 pages rewritten** for PowerShell: setup, daily work, security and fixes.
- **Test mode:** an old check script could really run your script while it said "test". See [when `-WhatIf` protects you](automation/powershell/operations/scripts/index.md#script-template).
- **Remoting:** the old pages told you to use `TrustedHosts` and CredSSP. Both are risky. See [safer ways](automation/powershell/security/authentication/index.md#the-second-hop).
- **Schedules:** tasks now run with a [managed account](automation/powershell/operations/procedures/index.md#run-a-script-on-a-schedule), so nobody has to know a password.
- **Helpdesk:** a full example gives people [only a few commands](automation/powershell/security/access-control/index.md#give-only-a-few-commands).
- **Fails only as a task?** See [what to compare](automation/powershell/troubleshooting/common-issues/index.md#a-task-fails-but-the-script-works-by-hand).
- Nothing was run on a production server.

### 2026-12-29 — Python pages rewritten

- **13 pages rewritten** for Python: setup, daily work, security and fixes.
- **Scripts:** the page was nearly empty. It now has a [job template](automation/python/operations/scripts/index.md#job-template), a certificate check and a web check, all tested.
- **Certificates:** the old page said that `requests` uses the system's list. It has its own. See [how to add your company's CA](automation/python/security/encryption/index.md#check-certificates).
- **Schedules:** a new [systemd example](automation/python/operations/procedures/index.md#run-it-on-a-schedule) never starts a job twice at once, and limits what it can do.
- **Secret files:** the old example left a secret readable for a moment. The [new one](automation/python/security/hardening/index.md#write-files-safely) is private from the start.
- **Fails only on a schedule?** See [what to compare](automation/python/troubleshooting/common-issues/index.md#it-works-by-hand-but-not-on-a-schedule).
- Nothing was run on a production server.

### 2026-12-29 — Local AI pages rewritten

- **15 pages rewritten** for Ollama and NVIDIA GPUs: setup, models, sizing, drivers, monitoring, speed and fixes.
- **Ollama settings:** the old pages named settings that don't exist. The [real ones](compute/local-ai/ollama/install-notes/index.md#change-the-settings) are now in one table.
- **Sharing Ollama:** it has no login. See how to [let others use it](compute/local-ai/ollama/install-notes/index.md#let-others-use-it) safely.
- **GPU drivers:** a new table shows [which driver branches still get fixes](compute/local-ai/gpu/drivers/index.md#choose-a-driver).
- **GPU memory:** the sizing page now counts the [context](compute/local-ai/gpu/sizing/index.md#step-2-the-context), which can need more memory than the model.
- **GPU alerts:** the old memory alert came on when a card was only half full. The [new alerts](compute/local-ai/gpu/monitoring/index.md#alerts) fix that.
- **Slow cards:** the old table had the wrong codes. See [what each value means](compute/local-ai/gpu/troubleshooting/index.md#the-gpu-is-slow).
- Nothing was run on a production server.

### 2026-12-29 — Linux pages rewritten

- **20 pages rewritten** for RHEL, Rocky and Ubuntu: operations, runbooks, security, deployment and troubleshooting.
- **Encryption policy:** the old page said that `FUTURE` allows only TLS 1.3. It doesn't. See [what each policy does](compute/linux/security/encryption/index.md#set-the-rules-for-the-whole-server).
- **SELinux:** new steps to [fix a denial](compute/linux/security/access-control/index.md#fix-an-selinux-denial) without turning SELinux off.
- **Network changes:** the old command could cut your own SSH session. See [the safer way](compute/linux/operations/procedures/index.md#set-a-fixed-ip-address).
- **File system repair:** XFS and ext4 need different tools, and neither works on a file system in use. See [read-only file systems](compute/linux/troubleshooting/common-issues/index.md#a-file-system-became-read-only).
- **Scripts:** three small [read-only scripts](compute/linux/operations/scripts/index.md) replace the old ones.
- **Less clutter:** other pages lost a filler box that showed no real output.
- Nothing was run on a production server.

### 2026-12-29 — Windows Server pages rewritten

- **14 pages rewritten** for Windows Server 2019, 2022 and 2025: operations, security, deployment and common issues.
- **Secure Boot:** the 2011 certificates expired this year. See [how to check your servers](compute/windows-server/operations/common-issues/index.md#secure-boot-certificates-have-expired).
- **Waiting restarts:** the old check could never see one kind of waiting restart. The [new steps](compute/windows-server/operations/procedures/index.md#see-if-a-restart-is-waiting) can.
- **Shared folders:** the old example blocked everyone, including the people it was for. See [Share a folder](compute/windows-server/operations/procedures/index.md#share-a-folder).
- **SMBv1:** the old firewall rule stopped all file sharing. Now you [remove only SMBv1](compute/windows-server/security/hardening/index.md#remove-smbv1).
- **Upgrades:** a new [table](compute/windows-server/operations/install-upgrade/index.md#which-upgrades-are-supported) shows which versions you can upgrade from.
- Nothing was run on a production server.

### 2026-12-29 — Active Directory pages rewritten

- **13 pages rewritten** for Windows Server 2019, 2022 and 2025: operations, security, deployment and common issues.
- **RC4 is off:** since the July 2026 updates, old apps that need RC4 can fail. See [how to find and fix them](compute/windows-server/active-directory/security/encryption.md#kerberos-and-rc4).
- **Security baseline:** the old deployment page linked it to an OU without any domain controllers, so it did nothing. It now goes to the [right place](compute/windows-server/active-directory/security/hardening.md#use-microsofts-security-baseline).
- **Functional levels:** you [can lower them again](compute/windows-server/active-directory/operations/install-upgrade.md#raise-the-functional-level) in some cases.
- **Windows Server 2016** support ends on 12 January 2027. See [how to replace those domain controllers](compute/windows-server/active-directory/operations/install-upgrade.md#replace-the-dcs).
- **Restores:** the [authoritative restore](compute/windows-server/active-directory/operations/backup-restore.md#restore-deleted-objects-without-the-recycle-bin) steps were incomplete, and now follow Microsoft's order.
- Nothing was run on a production domain.

### 2026-12-29 — SQL Server pages rewritten

- **13 pages rewritten** for SQL Server 2019, 2022 and 2025: operations, security, deployment and common issues.
- **Other databases removed:** four pages had PostgreSQL and MySQL commands mixed in. They now cover only SQL Server.
- **Upgrades:** the old page listed the wrong versions. You can go [straight to 2025](compute/windows-server/sql-server/operations/install-upgrade.md#which-versions-you-can-upgrade) from 2014 SP3 and later.
- **Damaged data:** [restore first](compute/windows-server/sql-server/troubleshooting/common-issues.md#damaged-data). The repair option deletes data.
- **Indexes:** no more fixed 5% and 30% rules. [Update statistics first](compute/windows-server/sql-server/operations/procedures.md#look-after-indexes-and-statistics).
- **Guest access:** the old command could not work. The [new one](compute/windows-server/sql-server/security/hardening.md#block-guest-access) does this in each database.
- **Backup script:** it now [checks each backup](compute/windows-server/sql-server/operations/scripts.md#nightly-full-backup) before it deletes an old one.
- Nothing was run on a production server.

### 2026-12-29 — MySQL pages rewritten

- **13 pages rewritten** for MySQL 8.4 and 9.7: operations, security, deployment and common issues.
- **Other databases removed:** four pages had SQL Server and PostgreSQL commands mixed in. They now cover only MySQL.
- **Old version advice fixed:** the FAQ recommended 8.0, which is out of support. Use [8.4 or 9.7](compute/linux/mysql/operations/faq.md#general).
- **Upgrades:** you [can't go from 8.0 straight to 9.7](compute/linux/mysql/operations/install-upgrade.md#which-versions-you-can-move-between). Go to 8.4 first.
- **Safer recovery:** the old page sent old changes straight into the live server. [Do it on a new server](compute/linux/mysql/operations/backup-restore.md#go-back-to-a-point-in-time) instead.
- **Passwords:** examples no longer put them in commands.
- **Backup script:** it now [checks each dump](compute/linux/mysql/operations/scripts.md#nightly-dump) before it deletes an old one.
- Nothing was run on a production server.

### 2026-12-29 — PostgreSQL pages rewritten

- **13 pages rewritten** from the PostgreSQL 19 documentation: operations, security, deployment and common issues.
- **Other databases removed:** four pages had SQL Server and MySQL commands mixed in. They now cover only PostgreSQL.
- **Lockout risk fixed:** the old [hardening page](compute/linux/postgresql/security/hardening.md) put a rule that rejects everyone above the rule for the app. **Don't use saved copies.**
- **Safer test restores:** a [test copy](compute/linux/postgresql/operations/backup-restore.md#test-a-restore) no longer writes to production's archive.
- **Upgrades:** you [can skip major versions](compute/linux/postgresql/operations/install-upgrade.md#which-versions-you-can-move-between). The old page said you couldn't.
- **Backup script:** it now [checks each backup](compute/linux/postgresql/operations/scripts.md#nightly-base-backup) before it deletes an old one.
- The SQL was checked with a PostgreSQL 18 parser. Nothing was run on a production server.

### 2026-12-29 — SANnav pages rewritten from the 3.0.1 guides

- **14 pages rewritten:** operations, security, deployment, ports and integrations for Brocade SANnav.
- **Check your firewall:** the old [port list](san/brocade/sannav/architecture/ports.md) left out the ports for performance data, file transfers and secure syslog.
- **Server size was far too small:** SANnav needs at least [16 CPUs and 48 GB of memory](san/brocade/sannav/deploy/index.md#check-the-size).
- **Upgrades:** the [upgrade page](san/brocade/sannav/operations/install-upgrade.md#check-the-upgrade-path) now shows which versions can go to 3.0.1x, and the right order.
- **Roles:** the old role names were wrong. You [can create your own](san/brocade/sannav/security/access-control.md#create-a-read-only-role), and limit people to certain fabrics.
- **Commands and folders removed:** they weren't in Broadcom's guides. **Don't use saved copies.** Use the [`sannavcc` menu](san/brocade/sannav/operations/cli-reference.md#open-the-sannav-menu).
- Nothing was run on a real SANnav server.

### 2026-12-28 — Cisco DCNM pages rewritten for a product without support

- **12 pages rewritten:** operations, security and deployment. Cisco support [ended on April 30, 2026](san/cisco/cisco-dcnm/operations/install-upgrade.md), so they now cover running it safely until you move.
- **Commands removed:** scripts such as `dcnm-server`, and several folders, that we couldn't find in Cisco's guides. **Don't use saved copies.**
- **Don't use yum on the appliance:** the old [hardening page](san/cisco/cisco-dcnm/security/hardening.md) told you to. Cisco used its own update files instead.
- **Restarting two servers:** the [order matters](san/cisco/cisco-dcnm/operations/cli-reference.md#restart-dcnm), and the page now shows it.
- **LAN steps removed:** VXLAN and "Save & Deploy" don't belong to DCNM's SAN mode.
- Nothing was run on a real DCNM server.

### 2026-12-28 — Cisco SAN troubleshooting pages rewritten

- **DCNM help has ended:** the old pages told you to open a Cisco case for DCNM, but [support ended on April 30, 2026](san/cisco/cisco-dcnm/troubleshooting/escalation.md). The new page says who can still help, and how to keep working without DCNM.
- **Commands removed:** the old DCNM pages used scripts, log folders and database queries that we couldn't find in Cisco's guides. **Don't use saved copies.**
- **MDS switches:** the [new pages](san/cisco/mds/troubleshooting/common-issues.md) explain why a port is down or a link is isolated, and warn about zoning steps that can cut off storage.
- **Nexus Dashboard:** the [new pages](san/cisco/nexus-dashboard/troubleshooting/common-issues.md) cover a failed node, and what never to reset.
- **New diagrams:** each of the 12 pages has its own.
- Nothing was run on real Cisco equipment.

### 2026-12-28 — Brocade security pages rewritten

- **Commands that don't exist removed:** the old pages used `httpcfg` commands to turn off HTTP. In Fabric OS 9.2, the [IP filter](san/brocade/fabric-os/security/access-control.md#ip-filter) blocks HTTP and Telnet. **If you followed the old steps, check that both are really blocked.**
- **Lockout warnings added:** the [login](san/brocade/fabric-os/security/authentication.md) and IP filter steps now say how to keep a way back in.
- **SNMP advice updated:** Broadcom has marked MD5 and SHA as outdated. Use SHA512. See [SNMPv3](san/brocade/fabric-os/security/encryption.md#snmpv3).
- **Two mistakes fixed:** WWN zoning **is** checked in hardware, and the Operator role **isn't** read-only.
- Nothing was run on a real switch.

### 2026-12-28 — Brocade troubleshooting pages rewritten

- **Wrong command names fixed:** about 15 Fabric OS commands on these pages aren't in Broadcom's 9.2 list. For example, use `mapsdb --show` for switch health, not `switchstatusshow`. See the [CLI reference](san/brocade/fabric-os/operations/cli-reference.md).
- **Safer advice for a split fabric:** [the new steps](san/brocade/fabric-os/troubleshooting/common-issues.md#the-fabric-has-split) explain each reason, and warn against clearing zoning.
- **SANnav:** [the new pages](san/brocade/sannav/troubleshooting/common-issues.md) use its own test menu, and list the ports that alerts and charts need.
- **New diagrams:** each of the eight pages has its own. They replace the generic ones and the "Flowchart removed" warnings.
- Nothing was run on a real switch or SANnav server.

### 2026-12-28 — Storage latency and replication failure pages rewritten

- **[Replication Failures](storage/troubleshooting/replication-failures/index.md)** now starts with protecting both copies, and has no commands that change replication. The old page still needed a safety review.
- **[Storage Latency](storage/troubleshooting/storage-latency/index.md)** has a complete diagram again, and Broadcom's figures in place of limits we couldn't confirm. Steps that changed queue settings during a fault were removed.

### 2026-12-28 — Dell gateway, CloudIQ, Unity and PowerMax pages corrected

- **Unconfirmed gateway commands removed:** we couldn't find the old Secure Connect Gateway commands, scripts or API addresses in Dell's guides. The new pages use the gateway's web page, which is on **port 5700**. See [Gateway operations](storage/products/dell/secure-connect-gateway/operations/index.md).
- **Firewall rules to check:** the gateway needs ports 443 **and 8443** out to Dell, and 9443 in from your systems. See [Dell AIOps ports](storage/products/dell/dell-aiops/architecture/ports.md).
- **Unity replication ports added:** the old page left out 5085, and 5086, which is needed from OE 5.5.0. See [Unity ports](storage/products/dell/unity/architecture/ports.md#replication).
- **Unity first setup corrected:** a new system has no fixed address to browse to. See [Unity deployment](storage/products/dell/unity/deploy/index.md).
- **Lost VMware storage:** the old advice to remove and re-add the storage adapter was wrong. See [Storage troubleshooting](storage/troubleshooting/index.md).
- **New tested script:** it checks when the [gateway's certificate](storage/products/dell/secure-connect-gateway/scripts/index.md) ends.
- The facts were checked against copies and excerpts of Dell's guides. Nothing was run on a real Dell system.

### 2026-12-28 — RecoverPoint: twenty pages rewritten or corrected

- **Wrong firewall ports removed:** three pages had different port lists, and none matched the vendor's guides. If you built firewall rules from them, check those rules against the new [Ports page](storage/products/dell/recoverpoint/architecture/ports.md).
- **Encryption corrected:** the old page said RecoverPoint encrypts traffic between sites. The 4.1 security guide says it doesn't, and suggests a VPN. See [Encryption](storage/products/dell/recoverpoint/security/encryption.md).
- **A full journal is normal:** it removes the oldest moment, and doesn't stop replication. See [Common Issues](storage/products/dell/recoverpoint/troubleshooting/common-issues.md) and the [worked journal example](storage/products/dell/recoverpoint/architecture/design-standards.md).
- **Empty pages filled in:** [Access Control](storage/products/dell/recoverpoint/security/access-control.md), [Authentication](storage/products/dell/recoverpoint/security/authentication.md) and [Standards](storage/products/dell/recoverpoint/architecture/design-standards.md).
- **API examples and appliance file edits that we couldn't confirm were removed.**
- The facts were checked against copies of the vendor's guides, some of them old. Nothing was run on a real system.

### 2026-12-28 — PowerPath: fifteen pages rewritten or corrected

- **Unsafe advice removed:** many pages said to run `powermt restore` to bring back saved settings, or after every change. It tests paths, and **can mark working ones dead**. `powermt load` brings back settings. See [Backup and restore](storage/products/dell/powerpath/operations/backup-restore.md).
- **Commands that don't exist removed:** the [command reference](storage/products/dell/powerpath/operations/cli-reference.md) now shows which commands only read and which can stop paths.
- **New [first response page](storage/products/dell/powerpath/operations/common-issues.md)** for a server that has lost its disks.
- **Simpler [common issues](storage/products/dell/powerpath/troubleshooting/common-issues.md) and [diagnostics](storage/products/dell/powerpath/troubleshooting/diagnostics.md):** find out whether the problem is in the server, the switch or the array.
- The commands were checked against copies of Dell's guides, some of them old. They weren't run on a real system.

### 2026-12-28 — Dell storage: real diagrams on 38 pages

- **SRDF:** sixteen pages all had the same drawing. Each page now has its own, such as [what happens when a link fails](storage/products/dell/srdf-s/architecture/design-standards.md) and [what "Consistent" can hide](storage/products/dell/srdf-a/troubleshooting/known-issues.md). The text and its safety steps are the same.
- **Learning paths rewritten** in plain English, with a question to check each step: [CloudIQ](storage/products/dell/dell-aiops/learning-path/index.md), [PowerMax](storage/products/dell/powermax/learning-path/index.md), [PowerPath](storage/products/dell/powerpath/learning-path/index.md), [RecoverPoint](storage/products/dell/recoverpoint/learning-path/index.md) and [Unity XT](storage/products/dell/unity/learning-path/index.md).
- **Dell AIOps:** ten pages now show how data, alerts and roles fit together. Start with [alerts](storage/products/dell/dell-aiops/alerts/index.md).
- **Corrected drawings:** [PowerPath](storage/products/dell/powerpath/architecture/how-it-works.md) and [Unity XT](storage/products/dell/unity/architecture/how-it-works.md) showed separate paths as one long chain.
- The commands and settings on these pages weren't tested on real systems.

### 2026-12-28 — NetApp: thirteen pages rewritten

- **Danger removed:** an old page told you to delete the oldest snapshot when a SnapMirror update fails, and another forced a node to give back storage. Both can lose data. Don't use saved copies.
- **Real known issues:** the [known issues](storage/products/netapp/ontap/troubleshooting/known-issues.md) page now lists bugs that NetApp published, such as two that can stop both nodes or hang NFS on 9.18.1.
- Rewritten in plain English, with real diagrams: [getting started](storage/products/netapp/deploy/index.md), [deploy](storage/products/netapp/ontap/deploy/index.md), [integrations](storage/products/netapp/ontap/architecture/integrations.md), [common issues](storage/products/netapp/ontap/troubleshooting/common-issues.md), [diagnostics](storage/products/netapp/ontap/troubleshooting/diagnostics.md), [escalation](storage/products/netapp/ontap/troubleshooting/escalation.md), [alerts](storage/products/netapp/operations/alerts/index.md), [health checks](storage/products/netapp/operations/health-checks/index.md), [support cases](storage/products/netapp/operations/support-cases/index.md), and the learning paths for [ONTAP](storage/products/netapp/ontap/learning-path/index.md), [SnapCenter](storage/products/netapp/snapcenter/learning-path/index.md) and [SnapMirror](storage/products/netapp/snapmirror/learning-path/index.md).
- **Corrected on other pages:** wrong field names, options that are out of date, and Linux commands that ONTAP doesn't have. Two [scripts](storage/products/netapp/ontap/operations/scripts.md) could say "OK" without reading any data. Now they report an error.
- Checked against NetApp's own guides. The commands weren't run on a real cluster.

### 2026-12-28 — Ceph: ten pages rewritten, and security updates

- **Squid has ended.** Ceph released its last version, 19.2.9, on 28 December. It fixes a bug that could **damage data in erasure-coded pools**. Update, then plan the move to a newer release. The [upgrade page](storage/products/ceph/operations/install-upgrade/index.md) has the new versions and the security holes that they fix.
- **Check your disks:** the [encryption](storage/products/ceph/security/encryption/index.md) page used options that don't exist. If you followed it, check whether your disks are really encrypted.
- Rewritten in plain English, with real diagrams: [design](storage/products/ceph/architecture/design-standards/index.md), [deploy](storage/products/ceph/deploy/index.md), [learning path](storage/products/ceph/learning-path/index.md), [health checks](storage/products/ceph/operations/health-checks/index.md), [upgrades](storage/products/ceph/operations/install-upgrade/index.md), [encryption](storage/products/ceph/security/encryption/index.md), [hardening](storage/products/ceph/security/hardening/index.md), [common issues](storage/products/ceph/troubleshooting/common-issues/index.md), [diagnostics](storage/products/ceph/troubleshooting/diagnostics/index.md) and [known issues](storage/products/ceph/troubleshooting/known-issues.md).
- **Corrected:** the command to read logs didn't exist, the dashboard example put a password in the command, and the settings for "almost full" did nothing on an existing cluster.
- Checked against Ceph's own guides, release notes and source code. The commands weren't run on a real cluster.

### 2026-12-28 — Security, networking, Linux, automation and backup: the last placeholder pages

- Eleven pages had an empty "Component A, B, C" diagram and loose commands without explanation. They are rewritten in plain English, each with a real diagram: [data encryption](security/data-protection/data-encryption/index.md), [key management](security/data-protection/key-management/index.md), [data classification](security/data-protection/data-classification/index.md), [switching and routing](networking/switching-routing/index.md), [Linux directory integration](compute/linux/directory-integration/index.md), and the integration pages for [Venafi](security/products/venafi/architecture/integrations/index.md), [Terraform](automation/terraform/architecture/integrations/index.md), [Ansible](automation/ansible/architecture/integrations/index.md), [GitHub Actions](automation/github-actions/architecture/integrations/index.md), [Commvault](backup/products/commvault/architecture/integrations/index.md) and [Veeam](backup/products/veeam/architecture/integrations/index.md).
- **Check your setup:** the Google Cloud example for GitHub on the [Terraform](automation/terraform/architecture/integrations/index.md) page didn't limit access to your own organization. If you used it, add the condition now.
- **Corrected:** the vSphere provider for Terraform has moved to `vmware/vsphere`. The page now shows how to move an existing setup.
- **Corrected:** the Terraform examples let a failed plan go on, and left out two lock settings for GitLab.
- **Corrected:** an [Ansible](automation/ansible/architecture/integrations/index.md) example turned off the SSH host check.
- **Corrected:** the [Linux](compute/linux/directory-integration/index.md) page used an option of `sssctl` that doesn't exist, and left out a required line for Samba.
- **Corrected:** Veeam signs in to Google Cloud Storage with an HMAC key, not with a service account key file.
- Checked against the vendors' guides. The steps and scripts weren't run on real systems.

### 2026-12-28 — vCenter: safer advice for full log disks

- **Corrected:** two [vCenter troubleshooting](virtualization/vmware/products/vcenter/troubleshooting/common-issues.md) pages deleted old logs with one command and no warning. They now show what is large first, and say what to do before you delete anything.
- **Corrected:** the [morning health check](virtualization/vmware/operations/morning-health-check/index.md) searched a log for a backup message that we couldn't confirm. It now uses the list of backups on port 5480.

### 2026-12-28 — VMware quick reference and standards

- The [quick reference](virtualization/vmware/reference/quick-reference/index.md) and [standards](virtualization/vmware/reference/standards/index.md) pages are rewritten in plain English. The standards are now clearly marked as **examples to adapt**.
- **Replace your copy:** the datastore script in the [Daily Check](virtualization/vmware/reference/quick-reference/daily-workflow.md) had a mistake, so it could miss datastores that were nearly full.
- **Corrected:** the [Datastore Standard](virtualization/vmware/reference/standards/datastore-standard.md) said that VMFS 5 can be upgraded. It can't. You create a new datastore and move the VMs.
- **Corrected:** the [Cluster Standard](virtualization/vmware/reference/standards/cluster-standard.md) kept too little room free for a cluster with three hosts: 25% instead of 33%.
- **Corrected:** the [host down](virtualization/vmware/reference/quick-reference/decision-tree-host-down.md) page and the [ESXi troubleshooting](virtualization/vmware/products/esxi/troubleshooting/common-issues.md) page told you to restart all services on a host. Broadcom warns against that on hosts with vSAN, NSX, LACP or shared graphics.
- **Corrected:** the [Access Standard](virtualization/vmware/reference/standards/access-standard.md) missed a step for emergency access. With lockdown mode on, turning on SSH isn't enough.
- **Corrected:** jumbo frames (MTU 9000) are a choice for vSAN and vMotion, not a must.
- Checked against the Broadcom guides. The steps and scripts weren't run on real systems.

### 2026-12-28 — VMware scenarios: VxRail, VCF and daily work

- The last eight [VMware scenarios](virtualization/vmware/topics/scenarios/index.md) are rewritten in plain English, each with a diagram. **All the scenarios are now done.**
- **Corrected:** [Provision a New Workload](virtualization/vmware/topics/scenarios/provision-new-workload.md) said that the default vSAN policy gives no protection, and that vCenter tags add a VM to NSX groups. Both were wrong.
- **Corrected:** [Capacity Planning](virtualization/vmware/topics/scenarios/capacity-planning.md) and the [capacity reference](reference/capacity-planning/index.md) gave wrong points at which vSAN stops writes. The new page also explains why HA admission control doesn't show whether your VMs fit after a failure.
- **Corrected:** [Aria Operations Alert Storm](virtualization/vmware/topics/scenarios/aria-ops-alert-storm.md) said that cancelled alerts don't come back. Most do, if the problem is still there.
- **Corrected:** [Add an ESXi Host](virtualization/vmware/topics/scenarios/add-esxi-host-to-cluster.md) now joins the host in maintenance mode first, so no VM starts on a host with an unfinished network.
- **Removed:** commands, log names and error names in the [VCF](virtualization/vmware/topics/scenarios/vcf-sddc-manager-upgrade-stalled.md) and [VxRail](virtualization/vmware/topics/scenarios/vxrail-lcm-upgrade-failure.md) upgrade pages that we couldn't confirm.
- Checked against the Broadcom and Dell guides. The steps weren't run on real systems.

### 2026-12-28 — VMware scenarios: NSX and disaster recovery

- Seven more [VMware scenarios](virtualization/vmware/topics/scenarios/index.md) are rewritten in plain English, each with a diagram: five for NSX, one for late replication, and one for disaster recovery tests and planned moves.
- **Corrected:** [NSX groups](virtualization/vmware/topics/scenarios/nsx-microsegmentation-rollout.md) use NSX tags only. Two pages said that they also read vCenter tags, so a VM tagged only in vCenter could be left out of its firewall groups.
- **Corrected:** the check of the default firewall rule in [NSX Hardening](virtualization/vmware/products/nsx/security/hardening.md) looked for a rule that doesn't exist, so it never showed a result.
- **Corrected:** tunnel tests on several NSX pages used the wrong network stack, and some used packets too small to test the MTU.
- **Corrected:** [Host preparation failed](virtualization/vmware/topics/scenarios/nsx-transport-node-prep-failed.md) told you to remove NSX packages by hand, which can break the host's network. It also left out port 1234.
- **Corrected:** [Edge failure and BGP down](virtualization/vmware/topics/scenarios/nsx-edge-failure-bgp-down.md) now shows when an edge fails over, and when it doesn't.
- **Removed:** [Replication lag](virtualization/vmware/topics/scenarios/srm-replication-lag-rpo-violation.md) had commands and a limit for each VM that we couldn't confirm.
- Checked against Broadcom's guides and support articles. The steps weren't run on a real NSX or recovery system.

### 2026-12-28 — VMware scenarios: vSAN and performance

- Nine more [VMware scenarios](virtualization/vmware/topics/scenarios/index.md) are rewritten in plain English, each with a diagram: five for vSAN, and four for slow VMs, vMotion and Storage vMotion.
- **Corrected:** [Stretched cluster](virtualization/vmware/topics/scenarios/vsan-stretched-cluster-split-brain.md) had a "last resort" command that doesn't exist. The page now explains what vSAN does by itself, and why you must not force a site to run.
- **Corrected:** in [vSAN disk failure](virtualization/vmware/topics/scenarios/vsan-disk-component-failure.md), a new table shows when you must remove the whole disk group.
- **Corrected:** [vSAN encryption](virtualization/vmware/topics/scenarios/enable-vsan-encryption.md) used a wrong command for the check, and didn't say that early ESA versions can't switch encryption on later.
- **Corrected:** [Storage vMotion](virtualization/vmware/topics/scenarios/storage-vmotion-datastore-migration.md) said that thin disks grow to full size when they move. They don't have to. It also had a script that removed the old datastore. The page now uses unmount and detach.
- **Corrected:** [CPU and memory contention](virtualization/vmware/topics/scenarios/vm-cpu-memory-contention.md) had an option that doesn't exist for reserving memory, and wrong column names for swapping. Two other pages had similar mistakes.
- Checked against the vSphere 8.0 and vSAN 8.0 manuals and Broadcom support articles. The steps weren't run on a real vSphere system.

### 2026-12-28 — VMware troubleshooting pages

- The eight [VMware troubleshooting pages](virtualization/vmware/operations/troubleshooting/index.md) are rewritten in plain English. Each starts with a diagram that helps you find the cause.
- **Corrected:** [Known Issues](virtualization/vmware/operations/troubleshooting/known-issues.md) gave a database reset (`pg_resetwal`) as a normal fix. It can lose data, so the page now warns about it. It also said that changing RAID-5/6 to RAID-1 saves space. It needs **more** space.
- **Corrected:** [Login and Access](virtualization/vmware/operations/troubleshooting/login-access-issue.md) had a check that hid stopped services, and *Known Issues* had an unlock command that doesn't unlock. The new steps follow Broadcom's article.
- **Corrected:** after a [certificate renewal](virtualization/vmware/operations/troubleshooting/certificate-issue.md), you don't have to delete vCenter from NSX. Edit and save it.
- **Corrected:** before you make a [VM disk](virtualization/vmware/operations/troubleshooting/vm-performance-issue.md) bigger, remove its snapshots.
- Restart commands and service checks for vCenter are corrected on five other pages.
- Checked against the vSphere 8.0 manual and Broadcom support articles. The steps weren't run on a real vSphere system.

### 2026-12-27 — VMware incident pages

- 13 [VMware scenarios](virtualization/vmware/topics/scenarios/index.md) are rewritten in plain English, with diagrams that help you decide what to do. They cover vCenter, ESXi hosts, storage, snapshots, vSphere HA, certificates and time.
- **Corrected:** to go back after a [failed vCenter upgrade](virtualization/vmware/topics/scenarios/vcenter-upgrade-failure.md), switch the new appliance off and the old one on. The installer doesn't do this with a snapshot.
- **Corrected:** switching off [HA admission control](virtualization/vmware/topics/scenarios/ha-admission-control-breach.md) doesn't help HA restart VMs. It only lets you start them by hand.
- **Corrected:** [host patching](virtualization/vmware/topics/scenarios/host-maintenance-patching.md) uses `esxcli software profile update`. The old command fails from ESXi 8.0 Update 2. The host also has to be in maintenance mode **before** the patch.
- **Removed:** a risky way to repair [snapshot files](virtualization/vmware/topics/scenarios/vm-snapshot-consolidation-required.md) by hand, and commands that we couldn't find in any manual.
- Time checks on vCenter now use `ntpq`, not `chronyc`, also on four other pages.
- Checked against the vSphere 8.0 manual and Broadcom support articles. The steps weren't run on a real vSphere system.

### 2026-12-27 — VMware runbooks

- All 17 [VMware runbooks](virtualization/vmware/operations/runbooks/index.md) are rewritten, with real steps and diagrams. Many had only placeholders.
- **New:** [ESXi Host Failure](virtualization/vmware/operations/runbooks/host-failure.md) and [vSAN Degraded Objects](virtualization/vmware/operations/runbooks/vsan-degraded-objects.md). Their text was hidden on the *Host Evacuation* and *Snapshot Cleanup* pages, which now cover their own topic.
- **Corrected:** a new VMCA root is `certificate-manager` [option 4](virtualization/vmware/operations/runbooks/certificate-rotation.md#command-line), not option 8. Option 8 also overwrites certificates from your own CA.
- **Corrected:** the vSAN pages used commands that don't exist, and a service check that could never find a problem.
- [Management tools](virtualization/vmware/reference/inventory/management-tools.md), [version inventory](virtualization/vmware/reference/inventory/version-inventory.md) and the [escalation checklist](virtualization/vmware/reference/quick-reference/escalation-checklist.md) are now usable tables and templates.
- Checked against the vSphere 8.0 and vSAN 8.0 manuals and Broadcom support articles. The steps weren't run on a real vSphere system.

### 2026-12-27 — Summary boxes display correctly

- The summary box at the top of each page now shows formatting properly. Before, about 2,300 pages showed raw asterisks around the product version, and some links, tables and diagrams in these boxes didn't work.
- Eight runbooks and reference pages had a squashed, cut-off table in that box. They now have a short summary, and the full table is still on the page.
- The cards on [Capacity Planning](reference/capacity-planning/index.md) display correctly.

### 2026-12-27 — ServiceNow operations and troubleshooting

- The last 13 ServiceNow pages are rewritten: [operations](itsm/servicenow/operations/index.md) and [troubleshooting](itsm/servicenow/troubleshooting/index.md).
- **Corrected:** the [change states](itsm/servicenow/operations/procedures/index.md#change-states) had wrong numbers. `-1` means *Implement*, not *Authorize*. Check scripts that were built from the old page.
- **Corrected:** a single deleted record [can be restored](itsm/servicenow/operations/backup-restore/index.md#restore-a-deleted-record), for seven days.
- Removed: backup and response times without a source, and the advice to set failed queue entries to *processed*.
- The four [scripts](itsm/servicenow/operations/scripts/index.md) now stop when something is unclear. They were tested against a simulated ServiceNow, not a real one.

### 2026-12-27 — ServiceNow architecture, security and setup

- 13 ServiceNow pages are rewritten: [architecture](itsm/servicenow/architecture/index.md), [security](itsm/servicenow/security/index.md), [setup](itsm/servicenow/deploy/index.md) and the [learning path](itsm/servicenow/learning-path/index.md).
- Corrected: [hardening](itsm/servicenow/security/hardening/index.md) named security settings that ServiceNow doesn't document. It now has the real ones, with a check script that only reads.

### 2026-12-25 — ServiceNow inventory and system lifecycle

- 16 ServiceNow pages are rewritten: the rest of the [inventory](itsm/servicenow/asset-inventory/index.md) and the [system lifecycle](itsm/servicenow/lifecycle/index.md).
- New: [compare lists](itsm/servicenow/asset-inventory/system-inventory/index.md) to find servers that nobody watches or backs up, and [which way back loses the least data](itsm/servicenow/lifecycle/rollback-procedure/index.md).

### 2026-12-25 — ServiceNow incidents and maintenance windows

- 12 ServiceNow pages are rewritten: [incidents](itsm/servicenow/incident-management/index.md) and [maintenance windows](itsm/servicenow/maintenance-windows/index.md).
- Corrected: an incident with a workaround **is** resolved; the open cause belongs in a problem. The priority table is now the one from ServiceNow.

### 2026-12-22 — ServiceNow change management and assets

- 22 ServiceNow pages are rewritten from ServiceNow's own documentation: [change management](itsm/servicenow/change-management/index.md), [templates](itsm/servicenow/templates/index.md) and part of the [inventory](itsm/servicenow/asset-inventory/index.md). Eleven of them only had a diagram with "Component A".
- New: [texts to copy](itsm/servicenow/templates/change-templates/index.md) for six frequent changes, a filled-in [change plan](itsm/servicenow/templates/change-plan-template/index.md), and a filled-in [root cause analysis](itsm/servicenow/templates/rca-template/index.md).
- [Azure release notes](cloud/azure/release-notes.md): more VM sizes with an end date, and a warning that new VMs of old sizes can already fail.

### 2026-12-22 — Azure architecture, operations and troubleshooting

- The last 22 Azure pages are rewritten from Microsoft's documentation. All of [Azure](cloud/azure/index.md) is now done.
- **What ends soon, with dates:** [Release Notes](cloud/azure/release-notes.md). The nearest one: Entra Connect Sync older than 2.6.84.0 stops on April 7, 2027.
- New: five read-only [scripts](cloud/azure/operations/scripts/index.md), a table of [error codes](cloud/azure/troubleshooting/known-issues.md), and [Azure from scratch](cloud/azure/deploy/index.md) in nine steps.

### 2026-12-22 — Azure governance and cost pages

- 18 Azure pages are rewritten from Microsoft's documentation: [governance](cloud/azure/governance/index.md) and [cost](cloud/azure/cost/index.md).
- **Reservations change on February 1, 2027:** most new ones for computing can no longer be exchanged. See [Reservations](cloud/azure/cost/reservations/index.md).
- New: searches for resources that cost money and [aren't used](cloud/azure/cost/cost-management/index.md), and how to [introduce a policy](cloud/azure/governance/azure-policy/index.md) without stopping other teams.

### 2026-12-22 — Azure security pages

- 13 [Azure security](cloud/azure/security/index.md) pages are rewritten from Microsoft's documentation, with the ten most important steps in order.
- New: searches that find [open doors](cloud/azure/security/hardening/index.md) in all subscriptions, how to change a [password without an outage](cloud/azure/security/secrets/index.md), and what to do about the end of Azure Disk Encryption in 2028.

### 2026-12-22 — Diagrams that are easier to read

- Tap a diagram on a phone to open it large, then scroll around it. Tap again to close it. Before, it opened no bigger than on the page.
- The [SAN overview](san/index.md) diagram is redrawn with larger text, and its key terms are now a table on the page.
- Text no longer overlaps in the Windows Server, SnapMirror, Data Domain and Venafi diagrams.

### 2026-12-22 — Azure backup, recovery and monitoring pages

- 20 Azure pages are rewritten from Microsoft's documentation: [backup and recovery](cloud/azure/backup-dr/index.md) and [monitoring](cloud/azure/monitoring/index.md).
- The recovery pages now follow the order of a real event: decide, test, [fail over](cloud/azure/backup-dr/failover/index.md), check, [go back](cloud/azure/backup-dr/failback/index.md).
- New: how to protect the [backup vault](cloud/azure/backup-dr/recovery-services-vault/index.md) from attackers, and [what to turn on first](cloud/azure/monitoring/index.md) in monitoring.

### 2026-12-22 — Checklists you can tick

- Checklists on almost 200 pages showed plain `[ ]` text. They're now real boxes that you can tick. Nothing is saved: after reloading the page, they're empty again.

### 2026-12-22 — Azure compute and networking pages

- 22 Azure pages are rewritten from Microsoft's documentation: [compute](cloud/azure/compute/index.md) and [networking](cloud/azure/networking/index.md).
- The [networking overview](cloud/azure/networking/index.md) lists what Microsoft has retired, with commands to find it: Basic load balancers and addresses, Application Gateway v1, and VPN gateways without zones.
- Wrong advice is gone: installing the retired diagnostics extension, and turning off network policies before creating a private endpoint.

### 2026-12-22 — Azure commands, identity and storage pages

- 30 Azure pages are rewritten from Microsoft's documentation: [commands](cloud/azure/cli-reference/index.md), [identity](cloud/azure/identity/index.md) and [storage](cloud/azure/storage/index.md).
- Dangerous examples are gone: account keys in mount commands, links with all rights, passwords on the command line, and a Conditional Access rule for everybody without an emergency account.
- New dates to know: [Entra Connect Sync](cloud/azure/identity/entra-id/index.md) needs version 2.6.84.0 by April 7, 2027. [System disks on Standard HDD](cloud/azure/storage/managed-disks/index.md) end on September 8, 2028, and [Azure Disk Encryption](cloud/azure/storage/encryption/index.md) on September 15, 2028.

### 2026-12-22 — Amazon EVS pages rewritten

- All 27 pages about [Amazon EVS](cloud/aws/evs/index.md), VMware Cloud Foundation on AWS, are rewritten: [how it works](cloud/aws/evs/architecture/how-it-works.md), [deploy](cloud/aws/evs/deploy/index.md), [replace a host](cloud/aws/evs/operations/procedures.md), [upgrades](cloud/aws/evs/operations/install-upgrade.md) and [common issues](cloud/aws/evs/troubleshooting/common-issues.md).
- Mistakes are corrected. The vSAN table showed values for an older vSAN type, some commands didn't exist, and the pages mixed up three and four hosts.
- New: the i7ie.metal-24xl servers from December 2026, and a [script](cloud/aws/evs/operations/scripts.md) that finds networks your data center can't reach.

### 2026-12-22 — AWS operations and troubleshooting pages

- 29 more [AWS](cloud/aws/index.md) pages are rewritten: [set up a new organization](cloud/aws/deploy/index.md), architecture, security, [operations](cloud/aws/operations/index.md), [troubleshooting](cloud/aws/troubleshooting/index.md), and the commands for RDS, EKS, Systems Manager and Lambda.
- Serious mistakes are corrected. For example, a command for key rotation used the first key it found, and a script asked for access keys as parameters.
- The support plans Developer, Business and Enterprise On-Ramp end on January 1, 2027. The [support page](cloud/aws/troubleshooting/escalation/index.md) shows the new ones.

### 2026-12-22 — AWS section rewritten

- 80 [AWS](cloud/aws/index.md) pages are new. 60 of them were empty templates without any real content. They now explain each service in plain words, with a diagram, commands and help for typical problems.
- Good places to start: [a connection fails](cloud/aws/networking/index.md#a-connection-fails), [Access Denied](cloud/aws/identity/iam-policies/index.md#access-denied), [a key was published](cloud/aws/identity/access-keys/index.md#a-key-was-published), and [why did the bill go up?](cloud/aws/cost/cost-explorer/index.md#why-did-it-go-up)
- Changes in 2026 are included: Audit Manager and CloudTrail Lake are closed to new customers, and certificates from Certificate Manager are now valid for 198 days.
- An empty template page can't be published any more. The site check stops it.

### 2026-12-22 — Protocols section rewritten

- All 73 [protocol](networking/protocols/index.md) pages are new: DNS, DHCP, NTP, TLS, LDAP, SMB, NFS, iSCSI, Fibre Channel, SNMP, syslog, email and APIs. Each has a diagram, working commands and links to its sources.
- Some old tips were wrong or unsafe, such as turning off SMB signing for speed, creating SPNs with `setspn -A`, or a Prometheus check that never saw the certificate. If you used one, compare it with the new page.
- Current changes are included: [shorter certificate lifetimes](networking/protocols/tls/expiration/index.md) and the [end of passwords for sending mail](networking/protocols/email-relay/index.md) in Microsoft 365.

### 2026-12-22 — Disaster recovery section rewritten

- All 27 [DR operations](backup/dr-operations/index.md) pages are new: [recovery design](backup/dr-operations/dr-design/index.md), [runbooks](backup/dr-operations/runbooks/index.md), [recovery tests](backup/dr-operations/recovery-testing/index.md), and the [isolated recovery environment](backup/dr-operations/ire/index.md) for an attack.
- The old pages had backup commands that don't exist, and one tip that could damage a file system during a recovery: remounting it as writable. If you printed a page, replace it.

### 2026-12-22 — Nutanix section rewritten

- All 27 [Nutanix](virtualization/nutanix/index.md) pages are new, written from Nutanix's own guides and support articles for AOS 7.x. The old pages had wrong ports, Controller VM sizes, redundancy rules and many commands that don't exist.
- Every `ncli` and `acli` command is now checked against the official AOS 7.3 command reference each time the site changes.
- New: a list of [common alerts with their Nutanix articles](virtualization/nutanix/troubleshooting/known-issues.md), and a full [cluster shutdown and start procedure](virtualization/nutanix/operations/procedures.md#shut-down-the-whole-cluster).

### 2026-12-22 — Invented sample output removed

- About 3,700 "Expected output" blocks and 9,400 "Common errors" entries are gone. They were written by an AI model in June without running the commands, so they could have misled you. If you saved or printed any of them, don't rely on them.
- Sample output now stays only if it's a neutral note, comes from a vendor's documentation or is clearly marked as an example.

---

## November 2026

### 2026-11-21 — Site fixes

- Search works again for common terms like "VMware", "vSAN" and "storage". A duplicate page was breaking it.
- The full [VxRail — How It Works](virtualization/vmware/products/vxrail/architecture/how-it-works.md) page is visible again. The shorter overview moved to [Cluster Software Stack](virtualization/vmware/products/vxrail/architecture/cluster-software-stack.md).
- FAQ pages: fixed the "Operations" link and removed a repeated diagram.
- Search downloads less data, so it starts faster on phones.
- Shared links now show a preview image.

---

## July 2026

### 2026-07-10 — Sections reorganized by product

Backup, storage, security and VMware are now organized as `products/` plus shared cross-product pages. Certification material moved to [Certifications](certifications/index.md).

---

### 2026-07-12 — Easier to find and share

- Meta descriptions added to about 2,500 pages.
- [RSS feed](../feed_rss_updated.xml) for this page.
- Structured data on every page for search engines.
- Accessibility fixes from a Lighthouse pass: color contrast and the search dialog label.

---

### 2026-07-03 — Diagram cleanup

- 137 Mermaid subgraph diagrams replaced with cleaner layered SVGs.
- Fixed clipped or overflowing text in SVG diagrams across the site.
- Diagram readability pass: clearer colors and glossary coverage for FlashArray and NetApp ONTAP terms.

---

### 2026-07-01 — Hover definitions and new diagram types

- Hover over abbreviations anywhere on the site to see what they mean.
- Mermaid, D2, PlantUML and Vega-Lite diagrams rendered via Kroki.
- Video links on related pages, and tabbed content (UI / CLI).

---

## June 2026

### 2026-06-29 — Example command output

Commands across storage, SAN, cloud, compute, VMware, ITSM and security pages got example output (1,373 pages). **This output was invented and was removed on 2026-12-22.**

---

### 2026-06-28 — Link and diagram fixes

- Fixed about 2,400 broken "See also" links.
- Diagrams no longer clip on narrow screens.
- Narrow top-down Mermaid diagrams (610) redrawn to read better.
- Vega-Lite threshold charts on 23 health-check pages.

---

### 2026-06-27 — Sequence diagrams

Product-specific PlantUML sequence diagrams added to architecture pages, showing how components talk to each other step by step.

---

### 2026-06-26 — More visuals

- 272 ASCII diagrams converted to SVG.
- Step-flow diagrams on 62 deploy pages.
- FAQ answers turned into comparison tables where it helps.

---

### 2026-06-25 — FAQ pages

FAQ pages added under each product's Operations section.

---

### 2026-06-21 — Full SVG coverage: every page now has a diagram

All 2,639 pages now have at least one SVG diagram. New scripts generate section-overview diagrams for every landing page, subsection card-nav page, and content page across all products and page types.

**New scripts:** `generate_svgs_remaining.py`, `generate_svgs_content.py`, `generate_svgs_learning.py`
**Total SVGs:** 3,385

---

### 2026-06-21 — Architecture page SVG coverage

Added SVGs to all `how-it-works.md`, `design-standards.md`, and `integrations.md` pages across all 54 products (161 SVGs).

---

### 2026-06-21 — Content coverage expansion

- **ONTAP Deploy guide** — full 7-phase deployment from physical racking to validated cluster
- **6 product procedure fills** — SnapMirror, SnapCenter, FlashBlade, PowerScale, Fabric-OS, PowerStore

---

### 2026-06-21 — SVG expansion project complete

1,385 SVGs added across procedures, health-checks, security, and troubleshooting pages for all products. Site audit: 37/37 checks clean.

---

### 2026-06-18 — KB Spectacular project complete

All 7 tracks shipped:

| Track | What |
|---|---|
| Tags | Every page tagged; tag cloud on index |
| Cheat sheets | 15 VMware CLI quick-reference pages |
| Interaction map | VMware product relationship map |
| Decision trees | 4 Mermaid troubleshooting flowcharts |
| Glossary | 155+ term full-stack glossary |
| Version matrix | 65+ feature/version compatibility table |
| Lab guides | 4 nested VMware lab walkthroughs |

---

### 2026-06-17 — Site audit expanded to 37 checks

Added Checks 29–37 covering heading hierarchy, broken links, anchor fragments, "See Also" validity, "Verify" sections on procedures pages, and health-check "Run This Routine" blocks.

Fixed 453 broken See Also links, 63 heading hierarchy violations, and 22 untagged pages.

---

### 2026-06-17 — Procedure depth: VMware products

Added missing procedures across vCenter, ESXi, NSX, VxRail, SRM, Aria stack, Horizon, Tanzu, VCF, and PowerCLI. Coverage target: every common admin task documented.

---

### 2026-06-16 — Known issues audit complete

Replaced all 71 placeholder diagrams with real product-specific known-issues diagrams across 91 pages.

---

### 2026-06-16 — Orphaned section merge

142 pages merged into correct product sections. Check 22 (orphan detection) verified clean.

---

### 2026-06-16 — New platform sections

OpenShift, EVS, and Ceph sections built (25 files each, full template structure).

---

### 2026-06-15 — Cross-references added

"## See also" added to 83 non-card-nav content pages across security, storage, networking, compute, backup, cloud, and certifications sections.

---

### 2026-06-13 — KB Usability project complete

All 8 tracks done: copy buttons, version labels, prerequisites, success criteria, diagnostic flowcharts, cross-references, morning health-check runbook, risk warnings.

---

## See also

- [Site Quality](site-quality.md)
- [Glossary](reference/glossary/index.md)
- [Version Matrix](reference/versions/index.md)
