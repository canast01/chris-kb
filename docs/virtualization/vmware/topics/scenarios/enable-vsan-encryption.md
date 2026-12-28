---
tags:
  - scenarios
  - vmware
  - vsan
description: "Switch on vSAN data-at-rest encryption on a running cluster: key provider, backup of the key, checks and verification."
---
# Enable vSAN Encryption

<div class="kb-summary">
Encrypt a running vSAN cluster. Back up the key first. Without the key, the data is lost.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

The VMs keep running. vSAN reformats the disks **one after the other**, and moves the data around. That takes hours or days, and makes storage slower.

```d2
direction: down

a: "Set up a\nkey provider"
b: "Back up the key.\nStore it outside vSAN"
c: "Cluster healthy,\nenough free space?" {shape: diamond}
d: "Fix that first"
e: "Switch on\nencryption"
f: "Wait for the\nrolling reformat"
g: "Verify"

a -> b -> c
c -> d: no
d -> c
c -> e: yes
e -> f -> g
```

## Is it the right encryption?

| You want to protect | Use |
|---|---|
| Disks that leave the data centre | **Data-at-rest** encryption, this page |
| Traffic between the vSAN hosts | **Data-in-transit** encryption. A separate switch, and it needs no key provider |
| One VM, wherever it's stored | VM encryption |

## Step 1: Choose the key provider

| | Native Key Provider | Standard key provider |
|---|---|---|
| What it is | Built into vCenter | Your own key server (KMS), with KMIP 1.1 |
| Good for | Most sites | Rules that demand a separate key server |
| Watch out | You must back it up | The key server must be up when a host starts |

**Never run the key server on the vSAN datastore that it encrypts.** After a power failure, nothing would start.

If only some hosts have a TPM chip, clear the option *Use key provider only with TPM protected ESXi hosts*. Otherwise, encryption can fail with *Key provider is not available on host* ([KB 420417](https://knowledge.broadcom.com/external/article/420417)).

Set it up in **vCenter → Configure → Key Providers**.

## Step 2: Back up the key

1. Select the Native Key Provider, then **Back Up**. Set a password.
2. Store the file and the password in **two separate**, safe places. Not on vCenter, and not on this vSAN.
3. Check that somebody else can find them.

vSAN refuses the change if the Native Key Provider has no backup. For your own key server, ask its team for **their** backup and restore test.

!!! danger "No key means no data"
    If the key is lost, the data on the disks can't be read again. Treat the backup of the key like the backup of the data.

## Step 3: Check the cluster

```bash
esxcli vsan debug object health summary get
esxcli vsan debug resync summary get
```

- [ ] All objects are healthy, and nothing is resyncing
- [ ] All hosts are connected. None is in maintenance mode
- [ ] Skyline Health has no red results
- [ ] There is enough free space: [Capacity Review](../../operations/runbooks/vsan-capacity-check.md)
- [ ] The processors have AES-NI, and it's switched on in the BIOS
- [ ] A good backup of the VMs exists
- [ ] The change is approved, for a quiet time

**With ESA, check your version first.** Before 8.0 Update 2, you can choose encryption only when you create the cluster. With Update 2 you can switch it on later, but **not off again**. From Update 3, you can do both.

## Step 4: Switch it on

1. **Cluster → Configure → vSAN → Services → Data Services → Edit**
2. Switch on **Data-At-Rest Encryption**, and select the key provider.
3. Leave these off, unless you know that you need them:
    - *Wipe residual data*: much slower. Only for disks that held sensitive data before
    - *Allow reduced redundancy*: **fewer copies during the change.** A disk failure can then lose data. Small clusters may not work without it, so ask support first
4. **Apply**

## Step 5: Wait

Watch **Recent Tasks** and **Monitor → vSAN → Resyncing Objects**. Until it has finished: no maintenance mode, no disk changes, no updates.

How long it takes depends on the amount of data and on the disks. Watch the progress for an hour, then calculate.

## Verify

```bash
esxcli vsan encryption info get
```

- [ ] Encryption is on, on **every** host
- [ ] The task is finished, and nothing is resyncing
- [ ] Skyline Health has no red results, also for encryption
- [ ] **Restart test:** put one host into maintenance mode and restart it. Its disks must come back. This can take some minutes, because the host waits for the key

## Later

- **New keys:** *Generate new encryption keys* changes only the outer key, and is quick. With *re-encrypt all data*, it's another full reformat
- **New Native Key Provider:** back it up again
- **Support bundles:** core dumps are encrypted. Set a password when you create the bundle

Source: "Using Encryption in a vSAN Cluster" in the [vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf).

## See also

- [vSAN encryption](../../products/vsan/security/encryption.md)
- [vSAN Capacity Review](../../operations/runbooks/vsan-capacity-check.md)
- [Maintenance Window](../../operations/runbooks/maintenance-window.md)
- [Scenarios](index.md)
