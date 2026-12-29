---
tags:
  - deployment
  - san
search:
  boost: 1.5
description: "Install Brocade SANnav Management Portal 3.0.1x as an OVA appliance or on Red Hat: size, checks, installation, first login and first fabric."
---
# SANnav — Initial Deployment

<div class="kb-summary">
Install SANnav 3.0.1x as an appliance or on your own Red Hat server, then add the first fabric.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: down
q: "Do you want an appliance?" {shape: diamond}
o: "Deploy the OVA in vCenter"
h: "Prepare a Red Hat server"
r: "Install the prerequisites as root"
s: "Install SANnav as sannavmgr"
l: "Log in and change the password"
f: "Add the first fabric"
q -> o: "Yes"
q -> h: "No"
h -> r
r -> s
o -> s
s -> l
l -> f
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** vCenter for the appliance, or root on your own server
- **Storage traffic:** SANnav manages the switches. If it's down, storage traffic normally keeps going
- **Changes:** this doesn't touch storage traffic, but adding a fabric changes SNMP and syslog settings on the switches

!!! warning "Old commands and menus were removed"
    Older versions of this page had folders, commands and menu names that we couldn't find in Broadcom's guides. **Don't use saved copies.**

To upgrade instead, see [Install and Upgrade](../operations/install-upgrade.md).

## Check the Size

| | Up to 3,000 ports | Up to 15,000 ports |
|---|---|---|
| License | Base (600 ports) or Enterprise | Enterprise |
| CPUs | 16 | 24 |
| CPU sockets and speed | 2, at 2 GHz or faster | The same |
| Memory | 48 GB | 96 GB |
| Disk, your own server | 600 GB | 1.2 TB |
| Disk, appliance | 680 GB | 1,160 GB |

With a Base license, SANnav **can't manage directors**. A bigger appliance than you need isn't faster.

| Version | Appliance runs on | Your own server needs |
|---|---|---|
| 3.0.1 | Rocky Linux 9.7 | Red Hat 9.7 |
| 3.0.1a | Rocky Linux 9.8 | Red Hat 9.8 |
| 3.0.1b | Rocky Linux 9.9 | Red Hat 9.9 |

Check [Broadcom's requirements](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-installation-and-migration/3-0-1x/smp-vm-baremetal-deployment/pre-installation-checks/v26510370.html) for the supported VMware and Hyper-V versions, because they change with each release.

## Prepare

- **Use a server only for SANnav.** Don't put it on storage from the SAN that it manages
- Give it a **fixed address** and a full name in DNS. **Changing the address later means installing again**
- Set the time zone, and use the same time servers as the switches
- Open the [ports](../architecture/ports.md). The delay to every switch must be **100 ms or less**
- In VMware, turn on **Reserve all guest memory**
- If Linux uses a web proxy, add SANnav's own address to `no_proxy`. Otherwise, SANnav may not start

On your own Red Hat server, also:

- Use an x86 server with the language set to US English
- Install **Podman 5.4.0** or later, and remove Docker
- Leave at least **5 GB** free in `/var/tmp`, and don't use NFS
- Install and start `rngd`

```bash
timedatectl
hostname -i
nslookup <sannav-full-name>
podman -v
df -h /var/tmp
systemctl status rngd
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`hostname -i` must show **one** address.

## Get the Files

Download SANnav from Broadcom or the vendor you bought it from. Download the verification tool too, and check the file before you use it:

```bash
./sannav-verify-image -t <mp-or-ova> -v <version> <path-to-the-file>
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Use `mp` for your own server, or `ova` for the appliance. It must say **Signature verified**. If it doesn't, **don't install the file**.

## Install the Appliance

1. In vCenter, choose **Deploy OVF Template**, and upload the file. A web address doesn't work here
2. Pick **Small** (48 GB) or **Large** (96 GB)
3. Enter the fixed address, DNS and time servers. **DHCP isn't supported**
4. Check that the internal **application services subnet** doesn't clash with your network
5. Turn on the VM, and log in on the console. **Change the default passwords** for `root` and `sannavmgr`
6. As `sannavmgr`, go to `/sannav-home/sannavmgr/Portal_<version>_bld<number>/bin`
7. Run `./sannavcc`, choose **1**, and answer each question

## Install on Red Hat

**First, as root:**

1. Create a folder with no spaces in its name, and unpack the file there:

```bash
tar -xvzf Portal_<version>_installer-distribution.tar.gz
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

2. Go to the `bin` folder inside the new `rootuser` folder, and run `./sannavcc`
3. Choose **1** to check the server. Fix anything that fails
4. Choose **2** to install the prerequisites. This also creates the `sannavmgr` account

**Then, as `sannavmgr`:**

1. Open a **new** session and log in directly. `su` doesn't work
2. Go to `Portal_<version>_bld<number>/bin` in the home folder, and run `./sannavcc`
3. Choose **1**, and answer each question. **Some answers can't be changed later**, such as the SNMP trap port
4. Wait. It can take 15 minutes to start

Don't rename the installation folder or change its permissions afterwards.

## First Login

1. Open `https://<sannav-full-name>`
2. Log in as `Administrator` with the default password from Broadcom's guide. **SANnav makes you change it**
3. Add the license
4. Set the [password rules](../security/authentication.md#set-the-password-rules), then add [roles and users](../security/access-control.md)
5. [Replace the certificate](../security/encryption.md)
6. Set up [email alerts](../operations/procedures.md#set-up-email-alerts)
7. Schedule a [weekly backup](../operations/backup-restore.md#schedule-the-backups) to another server

## Add the First Fabric

Follow [Add a Fabric](../operations/procedures.md#add-a-fabric). Start with **one** fabric, and check it before you add the next.

To test alerts, use `snmptraps --send` on a switch. **Never turn off a port to test them.** See [Alerts Don't Arrive](../troubleshooting/common-issues.md#alerts-dont-arrive).

## Change the Address Later

This **stops SANnav and removes it**, so plan it like a new installation:

1. Back up SANnav, and copy the file to another server
2. On an appliance, release the license and save the **re-host key**. Write down the VM's MAC address
3. Uninstall SANnav. On an appliance, delete the VM only when you've checked the backup
4. Change the address, or deploy a new appliance with it. Use the same MAC address if you can
5. Install the **same version**, then restore the backup

Read Broadcom's steps for an [appliance](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-installation-and-migration/3-0-1x/changing-the-sannav-server-ip-address-if-deployed-as-ova.html) or [your own server](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-installation-and-migration/3-0-1x/changing-sannav-server-ip-address.html) first.

## Verify

- Every service is running
- Every switch in the fabric is reachable
- Charts have new data
- A test email arrives
- The first backup worked, and a copy is on another server

## See also

- [Brocade SANnav — Procedures](../operations/procedures.md)
- [Brocade SANnav — Common Issues](../troubleshooting/common-issues.md)
- [Brocade SANnav — How It Works](../architecture/how-it-works.md)
