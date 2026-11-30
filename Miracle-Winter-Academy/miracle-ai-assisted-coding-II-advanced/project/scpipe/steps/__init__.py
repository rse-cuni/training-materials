"""Pipeline steps. Importing this package registers every step (see scpipe.registry).

Imported in the usual pipeline order, which is also the order of ``list-steps``.
"""

from scpipe.steps import qc, filter, normalize, hvg, reduce, cluster, markers  # noqa: F401, I001
