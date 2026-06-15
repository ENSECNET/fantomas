"""
FDM REST API client (management plane).

Thin wrapper over the FDM REST API used for both export (reading the source
rule-set) and import (pushing onto the target). Handles token auth, paging,
and the create-or-skip / resolver logic that maps names to target object IDs.

NOTE: skeleton — to be wired from the working prototype.
"""
