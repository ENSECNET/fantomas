"""
ensecnet-policy/v1 — the portable FTD rule-set model.

This module defines the intermediate format Fantomas uses to carry a rule-set
between two FTD boxes. It is deliberately flat and explicit: names instead of
box-specific IDs, zones as subnet-matched references rather than definitions,
and no secrets.

See docs/MODEL.md for the full field reference.

NOTE: skeleton — field set is stable, (de)serialisation helpers to be wired in.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional

SCHEMA = "ensecnet-policy/v1"


@dataclass
class NetworkObject:
    name: str
    subtype: str            # HOST | NETWORK | RANGE | FQDN
    value: str


@dataclass
class NetworkGroup:
    name: str
    members: list[str] = field(default_factory=list)   # object names


@dataclass
class PortObject:
    name: str
    port: str               # "443" or range "8000-8100"
    protocol: str           # TCP | UDP


@dataclass
class PortGroup:
    name: str
    members: list[str] = field(default_factory=list)


@dataclass
class ZoneRef:
    """A zone is NOT defined here — it must exist on the target. The subnet
    hint is how the importer finds the matching target zone."""
    name: str
    match_subnets: list[str] = field(default_factory=list)


@dataclass
class AccessRule:
    name: str
    action: str = "PERMIT"             # PERMIT | TRUST | DENY
    log: str = "LOG_NONE"              # LOG_FLOW_START|END|BOTH|NONE
    enabled: bool = True
    position: Optional[int] = None
    source_zones: list[str] = field(default_factory=list)
    dest_zones: list[str] = field(default_factory=list)
    source_networks: list[str] = field(default_factory=list)
    dest_networks: list[str] = field(default_factory=list)
    source_ports: list[str] = field(default_factory=list)
    dest_ports: list[str] = field(default_factory=list)
    intrusion_policy: Optional[str] = None
    file_policy: Optional[str] = None


@dataclass
class NatRule:
    name: str
    kind: str = "manual"               # manual | auto
    nat_type: str = "DYNAMIC"          # DYNAMIC | STATIC
    source_zone: Optional[str] = None
    dest_zone: Optional[str] = None
    original_source: Optional[str] = None
    translated_source: Optional[str] = None
    enabled: bool = True


@dataclass
class S2STunnel:
    name: str
    peer: str
    local_nets: list[str] = field(default_factory=list)
    remote_nets: list[str] = field(default_factory=list)
    ike_policy: Optional[str] = None
    ipsec_proposal: Optional[str] = None
    psk: str = "__SET_ON_TARGET__"     # never exported


@dataclass
class IkePolicy:
    name: str
    version: str = "IKEv2"
    encryption: Optional[str] = None
    hash: Optional[str] = None
    dh_group: Optional[int] = None
    lifetime: Optional[int] = None
    priority: Optional[int] = None


@dataclass
class IpsecProposal:
    name: str
    version: str = "IKEv2"
    encryption: list[str] = field(default_factory=list)
    hash: list[str] = field(default_factory=list)


@dataclass
class Policy:
    """The whole portable document."""
    schema: str = SCHEMA
    meta: dict = field(default_factory=dict)
    network_objects: list[NetworkObject] = field(default_factory=list)
    network_groups: list[NetworkGroup] = field(default_factory=list)
    tcp_ports: list[PortObject] = field(default_factory=list)
    udp_ports: list[PortObject] = field(default_factory=list)
    port_groups: list[PortGroup] = field(default_factory=list)
    zones: list[ZoneRef] = field(default_factory=list)
    access_rules: list[AccessRule] = field(default_factory=list)
    nat_rules: list[NatRule] = field(default_factory=list)
    s2s_tunnels: list[S2STunnel] = field(default_factory=list)
    ike_policies: list[IkePolicy] = field(default_factory=list)
    ipsec_proposals: list[IpsecProposal] = field(default_factory=list)
