"""
Export an FTD rule-set into an ensecnet-policy/v1 document.

Reads objects, groups, ports, zones (with subnet hints), access rules, NAT and
S2S/IKE/IPSec over the FDM API and emits the portable model. Strips box-specific
IDs, versions and system-defined entries. Carries no secrets.

NOTE: skeleton.
"""
