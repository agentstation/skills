"""Local layer around the vendored upstream autoreview helper.

The upstream helper in ``scripts/upstream/autoreview`` stays byte-identical.
This package owns checkpoint gates, layered automation config, the fixed
reviewer host map, and the pre-model secret scan.
"""
