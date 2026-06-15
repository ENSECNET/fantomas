# Fantomas

**A rule-set migration tool for the Cisco Secure Firewall (FTD / Firepower Threat Defense) platform.**

> *The man of a thousand faces — and nobody ever actually saw him.*
> Fantomas runs on-prem, on your loopback, behind your walls. It lifts a
> policy off one box and slips it onto another, and the firewall never
> notices the difference.

---

## What it does

Migrating firewall **rules** between two FTD boxes is painful. Cisco's own
mechanisms don't make it easy: backups are model- and version-locked
(a `1120 / 6.4` backup will not restore onto a `1230 / 7.7`), and the
config-export format is tied to box-specific object IDs and schema versions.
There is no clean *"take the rule-set from box A and put it on box B."*

Fantomas fills exactly that gap. It:

1. **Reads** the full rule-set from a source FTD over the FDM REST API —
   network objects, groups, port objects, access rules, NAT, and
   site-to-site VPN.
2. **Models** it in a clean, readable, version-controllable intermediate
   format (`ensecnet-policy/v1`, YAML) that is independent of any single box.
3. **Re-resolves** the security zones on the *target* box by **subnet**, not
   by name — so a zone called `web_dmz` on the source maps to whatever zone
   carries the same subnet on the target, regardless of what it is named or
   which physical port it lives on.
4. **Pushes** the rebuilt rule-set onto the target over the API, referencing
   the zones that already exist there.

## What it deliberately does NOT do

Fantomas migrates the **rule-set that sits on top of a zoned firewall**. It
does **not** build the box's foundations. The following are *prerequisites* —
you set them up by hand (or by your own provisioning), the same way you build
the walls of a house before you hang anything on them:

- physical interfaces, IP addressing, `nameif`
- security zones (their *definitions* and interface bindings)
- routing, DNS, NTP, syslog, hostname
- management access, certificates

This split is intentional and hard-won (see [docs/DESIGN.md](docs/DESIGN.md)):
those foundation items are tied to the box's hardware, cabling and identity,
they cannot be blindly copied between boxes, and — critically — the FTD
deployment engine refuses to deploy them piecemeal over the API. So Fantomas
leaves the walls to you and migrates the wallpaper.

---

## The migration model

```
  SOURCE FTD                  ensecnet-policy/v1               TARGET FTD
 ┌───────────┐   export    ┌──────────────────────┐  import  ┌───────────┐
 │ objects   │ ──────────► │ objects / groups     │ ───────► │ objects   │
 │ rules     │   (API)     │ ports / port-groups  │   (API)  │ rules     │
 │ NAT       │             │ zones (subnet match) │          │ NAT       │
 │ S2S VPN   │             │ access_rules         │          │ S2S VPN   │
 │ zones ────┼──┐          │ nat_rules            │       ┌──┼─ zones    │
 └───────────┘  │          │ s2s_tunnels          │       │  └───────────┘
                │          │ ike / ipsec          │       │
                │          └──────────────────────┘       │
                │                                          │
                └──── matched by SUBNET, not by name ──────┘
```

Zones are carried in the model only as **references with a subnet hint**.
On import, Fantomas inspects the target box (interfaces → IP/subnet → zone)
and maps each source zone to the target zone that owns the same subnet. The
foundations differ between boxes; the subnets are the invariant.

---

## Prerequisites on the target box ("the walls")

Before running an import, the target FTD must already have:

- interfaces configured with IP addressing matching the **subnets** used by
  the source rule-set (the IPs may even be identical — it is a replacement);
- security zones created and **bound** to those interfaces (any names you like).

Once the walls are up, Fantomas hangs the rule-set on them.

---

## Quick start

```bash
# 1. install
pip install -r requirements.txt

# 2. run (on-prem, loopback only)
python run.py
#    -> open http://localhost:7777

# or build a single Windows executable
python build/build_exe.py        # produces dist/fantomas.exe
```

See [docs/USAGE.md](docs/USAGE.md) for the full workflow.

---

## Status

> ⚠️ **Work in progress.** The policy model, the API client and the
> subnet-based zone resolver are the core of the tool. Treat any single run
> as something to verify against your own backups first. **Always take a full
> backup of the target box from FDM before importing.**

---

## Why "Fantomas"?

Because the tool runs quietly on-prem, touches nothing it shouldn't, and the
target firewall accepts the migrated policy as if it had always been there.
The master of disguise — that nobody ever saw.

---

## License

[Apache License 2.0](LICENSE) · © ensecnet
