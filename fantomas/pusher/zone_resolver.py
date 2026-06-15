"""
Subnet-based zone resolver.

Given the target box's interfaces (interface -> IP/subnet -> zone), map each
source ZoneRef to the target zone that owns the same subnet. Names and physical
ports may differ between boxes; the subnet is the invariant. Subnets with no
match are reported, not guessed.

NOTE: skeleton — core of the tool.
"""
