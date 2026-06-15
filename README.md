<div align="center">

# Fantomas

**Rule-set migration tool for the Cisco Secure Firewall (FTD / Firepower Threat Defense) platform**

Lift a policy off one box, slip it onto another — objects, access rules, NAT and
site-to-site VPN — re-resolving security zones on the target by subnet.

[![Docs](https://img.shields.io/badge/📖_Documentation-View_full_docs-0bb3a0?style=for-the-badge)](https://ensecnet.github.io/fantomas/)
[![License](https://img.shields.io/badge/License-Apache_2.0-131c2b?style=for-the-badge)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Cisco_FTD_·_FDM_REST_API-131c2b?style=for-the-badge)](https://www.cisco.com/)

</div>

---

> ### 📖 [**Read the full documentation →**](https://ensecnet.github.io/fantomas/)
>
> The complete guide — the migration model, the `ensecnet-policy/v1` format,
> subnet-based zone resolution, the workflow and the design rationale — is
> published as a documentation site with sidebar navigation. This README is the
> quick start.

---

## What it does

Migrating firewall **rules** between two FTD boxes is painful. Cisco's own
mechanisms don't make it easy: backups are model- and version-locked
(a `1120 / 6.4` backup will not restore onto a `1230 / 7.7`), and the
config-export format is tied to box-specific object IDs and schema versions.
There is no clean *"take the rule-set from box A and put it on box B."*

Fantomas fills exactly that gap:

1. **Reads** the full rule-set from a source FTD over the FDM REST API —
   network objects, groups, port objects, access rules, NAT and S2S VPN.
2. **Models** it in a clean, readable, version-controlled format
   (`ensecnet-policy/v1`, YAML) that is independent of any single box.
3. **Re-resolves** security zones on the *target* by **subnet**, not by name —
   so a zone maps to whatever zone carries the same subnet on the target,
   regardless of name or physical port.
4. **Pushes** the rebuilt rule-set onto the target over the API.

## What it deliberately does NOT do

Fantomas migrates the **rule-set that sits on top of a zoned firewall**. It does
**not** build the box's foundations — interfaces, IP addressing, zone
definitions, routing, DNS, NTP, management access, certificates. Those are tied
to the box's hardware and identity, cannot be blindly copied, and the FTD
deployment engine refuses to deploy them piecemeal over the API. You build the
walls by hand; Fantomas hangs the wallpaper. See the
[design notes](https://ensecnet.github.io/fantomas/design).

## Quick start

```bash
pip install -r requirements.txt
python run.py            # on-prem, loopback only -> http://localhost:7777
# or:
python build/build_exe.py   # single Windows executable -> dist/fantomas.exe
```

## Status

> ⚠️ **Work in progress.** Always take a full backup of the target box from FDM
> before importing. Verify any single run against your own backups first.

## Relationship to the rest of the portfolio

Fantomas is a focused, standalone tool in the ensecnet portfolio — the rule-set
migration layer for Cisco FTD, complementing the NetBox source-of-truth and NAC
work in the other repositories.

## License

[Apache License 2.0](LICENSE) · © ensecnet
