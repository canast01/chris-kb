---
tags:
  - servicenow
  - security
description: "ServiceNow hardening: Security Center, recommended properties with values, a read-only check script, MID Server security, logs, and secure scripts."
---
# ServiceNow Hardening

<div class="kb-summary">
ServiceNow delivers a list of recommended security settings and compares your instance with it. This page shows the most important ones and how to work through them safely.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

s: "Security Center:\nresult"
r: "Sort by risk"
t: "Try on\ntest"
c: "Change in\nproduction"
m: "Look again\nmonthly"

s -> r -> t -> c -> m -> s
```

## Before you begin

- Role `admin`, for some settings elevated to `security_admin`.
- **One setting at a time**, first on the test instance. Some of them stop old integrations.
- Write down the old value.

## Security Center

It compares your instance with the recommendations, shows a result and explains each deviation. Start with *Critical* and *High*. For settings that you can't change, record the reason and who accepted it.

Also turn on notifications for security events, such as new administrators or a high number of failed sign-ins.

## The most important settings

All values as recommended by ServiceNow:

| Property | Value | Why |
|---|---|---|
| `glide.sm.default_mode` | `deny` | Without a rule, no access |
| `glide.ui.session_timeout` | `30` or less | Minutes until automatic sign-out |
| `glide.cookies.http_only` | `true` | Scripts can't read the session |
| `glide.security.use_csrf_token` | `true` | Against requests from other pages |
| `glide.security.strict.updates` | `true` | Check rights again when saving |
| `glide.security.strict.actions` | `true` | Check buttons on the server too |
| `glide.script.use.sandbox` | `true` | Limits scripts that come from the browser |
| `glide.script.allow.ajaxevaluate` | `false` | No free scripts from the browser |
| `glide.script.secure.ajaxgliderecord` | `true` | ACLs also for queries from the browser |
| `glide.ui.escape_text` | `true` | Against inserted code |
| `glide.html.sanitize_all_fields` | `true` | Cleans formatted text |
| `glide.basicauth.required.csv`, `.wsdl`, `.jsonv2`, `.api` | `true` | **Requires** a sign-in for these exports. `false` makes them open |

Settings for sign-in are on the page [Authentication](../authentication/index.md), for certificates on the page [Encryption](../encryption/index.md).

## Check with a script

It only reads. Run it in **System Definition** → **Scripts - Background** on the test instance first:

```javascript
var want = {
  'glide.sm.default_mode': 'deny',
  'glide.cookies.http_only': 'true',
  'glide.security.use_csrf_token': 'true',
  'glide.security.strict.updates': 'true',
  'glide.security.strict.actions': 'true',
  'glide.script.use.sandbox': 'true',
  'glide.script.allow.ajaxevaluate': 'false',
  'glide.script.secure.ajaxgliderecord': 'true',
  'glide.ui.escape_text': 'true',
  'com.glide.communications.trustmanager_trust_all': 'false'
};
for (var name in want) {
  var is = gs.getProperty(name);
  var text = !is ? 'NOT SET, look up the default' : (is === want[name] ? 'ok' : 'DIFFERENT: ' + is);
  gs.info(name + ' | ' + text);
}
```

*Not set* isn't an error: then the default applies. It's explained in the documentation of the setting.

## MID Server

It has accounts for many of your systems. Whoever controls it controls them.

- [ ] Its own server, updates like for other important servers
- [ ] Runs as a normal user, not as `root` or domain administrator. For WMI, the account needs local administrator rights **on the targets**
- [ ] Each MID Server has its own ServiceNow account with the role `mid_server`, nothing more
- [ ] Limited to its networks and applications in the list *IP Ranges* and *Supported Applications*
- [ ] Only necessary connections in the **network** firewall: [Ports](../../architecture/ports.md). Don't add a "drop everything" rule on the server itself: it can cut off SSH, DNS and Discovery
- [ ] SMB signing required on Windows
- [ ] Suspected attack: **invalidate** the MID Server in ServiceNow. Then it gets no more credentials. Replace all accounts it knew

## Logs

- Changes to records: `sys_audit`. Deleted ones: `sys_audit_delete`.
- Sign-ins and other events: `sysevent`, transactions: **System Logs** → **Transactions**.
- ServiceNow deletes log tables after a while. For investigations, send them to your SIEM, for example with the *Log Export Service* or the vendor's connection.

Report in the SIEM: new administrators, changed ACLs and security properties, impersonation, unusually large exports, use of the emergency accounts.

## Secure scripts

```javascript
// Wrong: text from outside becomes part of the query
gr.addEncodedQuery('active=true^name=' + input);

// Right: as a value, and with a check of access rights
var gr = new GlideRecordSecure('incident');
gr.addQuery('number', input);
gr.query();
```

- `GlideRecord` ignores ACLs. In everything that users or programs can call, use **`GlideRecordSecure`**.
- A script include with *Client callable* and each scripted REST API need an ACL. Otherwise everybody who's signed in can use them.
- No passwords in scripts.

## Verify

- [ ] Sign-in, portal, forms and exports work
- [ ] Integrations run without new errors
- [ ] Result in Security Center has improved
- [ ] Old value and reason are in the change

## Sources

- [Hardening settings](https://www.servicenow.com/docs/r/platform-security/instance-security-hardening-settings/sc-session-activity-timeout.html)
- [Default deny](https://www.servicenow.com/docs/r/platform-security/instance-security-hardening-settings/sc-security-manager-default-deny.html)
- [Validate a MID Server](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/t_ValidateAMIDServer.html)
- [MID Server user](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/t_SetupMIDServerRole.html)

## See also

- [ServiceNow Access Control](../access-control/index.md)
- [ServiceNow Encryption](../encryption/index.md)
