---
tags:
  - operations
  - security
description: "vcert commands for Venafi: sign in with a token, request, pick up, renew and revoke a certificate, plus the API check and server tools."
---
# Venafi CLI Reference

<div class="kb-summary">
The commands for Venafi: vcert for certificates, and the tools on the server.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
l: "Get a token"
e: "Request"
p: "Pick up"
r: "Renew"
x: "End the token"
l -> e -> p -> r -> x
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- **Access:** a user or service account with rights on **one folder**: *View*, *Read*, *Write*, *Create*, and if needed *Revoke* and *Private Key Read*
- **Changes:** `enroll`, `renew` and `revoke` change real certificates. Test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## Prepare vcert

`vcert` is the vendor's free tool for Windows, Linux and macOS. Get it from [GitHub](https://github.com/Venafi/vcert/releases).

An administrator must first allow the application `vcert-cli` for you. See [Authentication](../../security/authentication/index.md#allow-a-program).

```bash
export VCERT_URL='https://<venafi_server>'
export VCERT_ZONE='<folder>\<subfolder>'
export VCERT_TRUST_BUNDLE='<path_to_your_ca.pem>'
```

- The zone starts **below** the `Policy` folder. Don't write `\VED\Policy\` in front
- Use **single quotes**. Otherwise a Linux shell removes the backslashes

## Get a Token

```bash
# Asks for the password, so it isn't saved in your history
vcert getcred -u "$VCERT_URL" --username '<user>'

# Paste the access token here. It isn't shown
read -rs VCERT_TOKEN && export VCERT_TOKEN
```

**Don't put a token or password in the command itself.** Other users of the computer can see it there. For scripts, read it from a password vault.

```bash
# Is the token still good?
vcert checkcred -u "$VCERT_URL"

# End it when you're done
vcert voidcred -u "$VCERT_URL"
```

## Request a Certificate

```bash
umask 077
vcert enroll --cn '<name>' --san-dns '<name>' --san-dns '<other_name>' \
  --key-type rsa --key-size 3072 \
  --cert-file server.crt --chain-file chain.crt --key-file server.key \
  --pickup-id-file pickup.txt
```

It asks for a password for the private key. With `--no-prompt`, the key is saved **without** a password, so only do that if the service needs it.

| Option | What it does |
|---|---|
| `--csr local` | Makes the key on your computer (default). Venafi doesn't get it |
| `--csr service` | Venafi makes the key and keeps it |
| `--csr file:<path>` | Uses a CSR that you already have |
| `--key-type ecdsa --key-curve p256` | Makes an ECDSA key |
| `--format pkcs12 --file server.p12` | One file for Windows or Java |
| `--timeout 300` | Waits longer. The default is 120 seconds |
| `--no-pickup` | Doesn't wait. Good if someone must approve it |

## Pick It Up Later

```bash
vcert pickup --pickup-id-file pickup.txt --cert-file server.crt --chain-file chain.crt
```

## Renew

```bash
vcert renew --id file:pickup.txt \
  --cert-file new.crt --chain-file new-chain.crt --key-file new.key
```

Use new file names. Then you can go back if the new certificate doesn't work.

## Revoke

!!! danger "You can't undo this"
    First install the new certificate everywhere. See [the steps](../procedures/index.md#revoke-a-certificate).

```bash
vcert revoke --id file:pickup.txt --reason superseded --no-retire
```

With `--no-retire` you can use the same entry for a new certificate. Without it, the entry is turned off.

## Check the Servers with the API

This only reads. The token needs a user with *View* and *Read* on the Platforms tree.

```bash
curl -sS --fail --cacert "$VCERT_TRUST_BUNDLE" \
  -H @<(printf 'Authorization: Bearer %s' "$VCERT_TOKEN") \
  "$VCERT_URL/vedsdk/SystemStatus/" | python3 -m json.tool
```

The last `/` is needed. Without it, the answer is HTTP 307.

| Answer | What it means |
|---|---|
| 401 | The token has ended, was turned off, or is wrong |
| 403 | The token doesn't have the right scope |
| 307 | The `/` at the end is missing |

## Tools on the Server

Run these on the Venafi server, in a command prompt **as administrator**, in `C:\Program Files\Venafi\Platform`.

| Command | What it does |
|---|---|
| `TppConfiguration.exe -keyexport:<file>` | Saves the software key. **Keep this file safe** |
| `TppConfiguration.exe -keyimport:<file>` | Loads the key on another server |
| `TppConfiguration.exe -hsmpin -username:<admin>` | Saves a new HSM PIN. Read [the steps](../../security/encryption/index.md#change-the-hsm-pin) first |

## See also

- [Scripts](../scripts/index.md)
- [Procedures](../procedures/index.md)
- [Vendor: vcert commands](https://github.com/Venafi/vcert/blob/master/README-CLI-PLATFORM.md)
- [Vendor: SystemStatus](https://docs.venafi.com/Docs/current/TopNav/Content/SDK/WebSDK/r-SDK-GET-SystemStatus.php)
- [Vendor: command line switches](https://docs.venafi.com/Docs/current/TopNav/Content/Install/r-command-line-switches.php)
