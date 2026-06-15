# Design notes

This document records *why* Fantomas is shaped the way it is. Most of these
decisions were paid for in debugging hours against real FTD boxes.

---

## 1. Why migrate the rule-set, and not the whole config?

Three approaches to box-to-box migration were tried and rejected:

| Approach | Why it failed |
|---|---|
| **Restore a backup** from box A onto box B | FTD backups are locked to model + software version + schema. A `1120 / 6.4.0 / schema 24` backup will not restore onto a `1230 / 7.7.0 / schema 89`. The restore mechanism rejects the mismatch. |
| **Edit the binary backup** and swap the config | The configuration lives inside a Neo4j graph database (binary store files + Lucene indexes), wrapped in an integrity-checked archive. It is not editable text; rewriting it is neither realistic nor safe. |
| **Rebuild the foundations over the API** (interfaces + zones) | The FTD deployment engine validates the *whole* pending state at deploy time. A zone created without a bound interface is an error (`security zones with no interfaces cannot be used`), and interface + zone + rule cannot be created atomically over piecemeal REST calls. Deadlock. |

The conclusion: **the foundations (interfaces, zones, routing, DNS, …) are not
portable and must be built on the target by hand.** What *is* portable, and
what is genuinely painful to recreate by clicking, is the **rule-set** —
objects, access rules, NAT, VPN. That is Fantomas' scope.

## 2. Why the API is the right tool for the rule-set

FTD/Firepower has a hard separation between the **management plane** and the
**data plane**. The FDM REST API runs on the management plane (via the
management interface), which is independent of the data-plane config. This is
why:

- the API keeps answering even while a data-plane deployment is failing;
- objects, rules, NAT and VPN can be pushed reliably over the API;
- the management interface is the box's lifeline and must never be touched by
  the tool.

The API is excellent for bulk rule-set work — exactly the part a human does not
want to click through hundreds of times.

## 3. Why zones are matched by subnet, not by name

A security zone is bound to an interface, and that interface carries an IP
subnet. Between two boxes:

- zone **names** may differ (`web_dmz` vs `DMZ_WEB`);
- physical **ports** may differ (`Ethernet1/3` vs `Ethernet1/5`);
- the **subnet** is the invariant — if both boxes have an interface on
  `192.168.10.0/24`, the zone on that interface is "the same zone."

So the importer resolves zones by subnet. If a source subnet has no match on
the target, Fantomas reports it rather than silently creating an empty zone
(which would fail the deploy anyway).

## 4. Why no secrets, no certificates

Certificates pull in hostname, IP and identity dependencies — they belong to
the box's foundation, not its rule-set. Pre-shared keys are masked in exports
and should never be moved automatically by a tool, particularly in regulated
environments. Where a secret is structurally required (an S2S PSK), the model
leaves a clearly marked placeholder for manual completion.

## 5. What FDM lost from the ASA / Check Point era

Worth noting for anyone expecting rule documentation to survive a migration:
the FDM REST API access rule has **no description / comment / remark field**
and **no rule sections** — the per-rule annotations that ASA (`remark`) and
Check Point (ticket numbers, decommission notes) carried are simply not stored
by FDM. The only context FDM keeps is the rule **name**. Fantomas preserves the
name; richer lifecycle annotation would have to live in the YAML model, outside
the box, and is out of scope for v1.
