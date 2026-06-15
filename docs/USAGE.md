# Usage

Fantomas runs on-prem and serves a dark, single-page UI on the loopback
(`http://localhost:7777`). Nothing is exposed to the network.

## Workflow

```
  ┌────────────┐   ┌──────────────┐   ┌───────────────┐   ┌──────────┐
  │ 1. EXPORT  │ → │ 2. MODEL     │ → │ 3. RESOLVE    │ → │ 4. IMPORT│
  │ from src   │   │ ensecnet-    │   │ zones by      │   │ to target│
  │ (FDM API)  │   │ policy/v1    │   │ subnet        │   │ (FDM API)│
  └────────────┘   └──────────────┘   └───────────────┘   └──────────┘
```

### 0. Prerequisites (do this by hand first)

On the **target** box:
- configure interfaces with IP addressing on the subnets your rule-set uses;
- create security zones and bind them to those interfaces.

Take a **full backup of the target from FDM** before importing.

### 1. Export the rule-set from the source

Enter the source box address and credentials. Fantomas reads the policy over
the FDM REST API and produces an `ensecnet-policy/v1` YAML document. You can
download it, keep it in Git, diff it, review it.

> If the source box is not reachable from the host running Fantomas (a common
> split where the workstation can reach the target but not the source), export
> the YAML from wherever the source *is* reachable and upload the file here.

### 2. Review the model

The YAML is human-readable. Check the objects, rules, NAT and S2S tunnels are
what you expect. This is your reviewable, version-controlled artifact.

### 3. Resolve zones against the target

Fantomas inspects the target (interfaces → subnet → zone) and matches each
source zone to the target zone carrying the same subnet. You can review and
correct the mapping; subnets with no match are reported, not guessed.

### 4. Import to the target

Fantomas pushes objects, groups, ports, rules, NAT and VPN onto the target
over the API, referencing the zones that already exist there. Because the
zones are real (not empty), the deployment validates and completes.

> The S2S pre-shared key is left as a placeholder — set it on the target by
> hand after import.

## Notes

- The **management interface is never touched** — it is the box's lifeline.
- Run against a backed-up target until you trust a given migration.
- Foundations (interfaces, zones, routing, DNS, NTP, certificates) are **not**
  migrated — see [DESIGN.md](DESIGN.md).
