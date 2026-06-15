# `ensecnet-policy/v1` — policy model

Fantomas serialises an FTD rule-set into a single, readable, version-controlled
YAML document. The format is deliberately **flat, explicit and vendor-honest**:
it carries everything needed to rebuild the rule-set on another FTD box, and
nothing that ties it to one box's identity (no certificates, no hostnames, no
management IPs).

The document is diff-able and Git-able by design — a policy change shows up as
a clean line diff, which is exactly what an audit wants.

---

## Top-level structure

```yaml
schema: ensecnet-policy/v1

meta:
  source_box:     10.10.5.250
  source_model:   "Cisco Firepower 1120 Threat Defense"
  source_version: "6.4.0.18"
  policy_name:    NGFW-Access-Policy
  exported:       2026-06-15T22:40:00Z
  exported_by:    fantomas/0.1

network_objects:   [ ... ]
network_groups:    [ ... ]
tcp_ports:         [ ... ]
udp_ports:         [ ... ]
port_groups:       [ ... ]
zones:             [ ... ]      # references + subnet hints, NOT definitions
access_rules:      [ ... ]
nat_rules:         [ ... ]
s2s_tunnels:       [ ... ]
ike_policies:      [ ... ]
ipsec_proposals:   [ ... ]
```

---

## Sections

### `network_objects`
```yaml
- name:    INET_147.213.1.197
  subtype: HOST          # HOST | NETWORK | RANGE | FQDN
  value:   147.213.1.197
```

### `network_groups`
Members are **names**, resolved to real target IDs on import.
```yaml
- name:    SAV_NETWORKS
  members: [INET_147.213.1.197, IP_147.213.1.1]
```

### `tcp_ports` / `udp_ports`
```yaml
- name: HTTP-9001
  port: "9001"           # single port or range "8000-8100"
```

### `port_groups`
```yaml
- name:    WEB_PORTS
  members: [HTTP-9001, HTTP-9002]
```

### `zones`  *(references, not definitions)*
The zone is **not created** by Fantomas — it must already exist on the target.
The `match_subnets` hint tells the importer which target zone to bind to:
the one whose interface carries that subnet.
```yaml
- name:          web_dmz
  match_subnets: [192.168.10.0/24]
```

### `access_rules`
The richest section.
```yaml
- name:          WebMail-FROM-outside
  action:        PERMIT          # PERMIT | TRUST | DENY
  log:           LOG_FLOW_START  # LOG_FLOW_START | LOG_FLOW_END | LOG_BOTH | LOG_NONE
  enabled:       true
  position:      12
  source_zones:  [outside_zone]
  dest_zones:    [web_dmz]
  source_networks: []            # object / group names
  dest_networks:   [INET_147.213.1.197]
  source_ports:    []
  dest_ports:      [HTTP-9001]
  # optional advanced bindings (carried if present):
  intrusion_policy: null
  file_policy:      null
```

### `nat_rules`
Both manual and object (auto) NAT.
```yaml
- name:           InsideOutsideNatRule
  kind:           manual          # manual | auto
  nat_type:       DYNAMIC         # DYNAMIC | STATIC
  source_zone:    inside          # mapped via subnet on import
  dest_zone:      outside
  original_source: any-ipv4
  translated_source: __interface__  # "use destination interface address" (PAT)
  enabled:        true
```

### `s2s_tunnels`
Structure is carried; the **pre-shared key is NOT** (it is masked in exports
and should not be moved automatically). A placeholder is left for you to fill
in on the target.
```yaml
- name:        IPSEC_S2S_BA_to_Zilina
  peer:        147.213.242.250
  local_nets:  [192.168.1.0/24]
  remote_nets: [192.168.10.0/24]
  ike_policy:      SHA-AES256-GROUP2
  ipsec_proposal:  AES256-SHA
  psk:         "__SET_ON_TARGET__"   # never exported; fill in manually
```

### `ike_policies`
```yaml
- name:       SHA-AES256-GROUP2
  version:    IKEv1            # IKEv1 | IKEv2
  encryption: AES256
  hash:       SHA
  dh_group:   2
  lifetime:   28800
  priority:   30
```

### `ipsec_proposals`
```yaml
- name:       AES256-SHA
  version:    IKEv1
  encryption: [AES256]
  hash:       [SHA]
```

---

## Design rules

1. **Names, not IDs.** The model never carries source-box object IDs. Every
   reference is by name; the importer resolves names to the target box's real
   IDs (the *resolver*). This is what makes a policy portable between boxes.

2. **Zones by subnet.** Zone definitions belong to the box's foundation, so the
   model only references zones and matches them on the target by subnet.

3. **No secrets.** PSKs, certificates and passwords are never exported. Where a
   secret is structurally required (S2S PSK), a clearly-marked placeholder is
   left for manual completion on the target.

4. **Versioned.** The `schema` field pins the model version so the format can
   evolve without breaking older exports.
