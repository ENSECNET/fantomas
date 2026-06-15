"""
Import an ensecnet-policy/v1 document onto a target FTD.

Resolves names to the target's real object IDs, matches source zones to target
zones BY SUBNET, and pushes objects, rules, NAT and VPN over the API in
dependency order. References zones that already exist on the target (never
creates empty zones). Management interface is never touched.

NOTE: skeleton.
"""
