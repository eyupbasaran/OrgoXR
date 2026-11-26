"""Reaction paths with GFN2-xTB: complexes, transition states and IRCs (pipeline stages 3-5)."""

import os

# Sella computes internal coordinates with JAX. Keep JAX on the CPU: the arrays are tiny,
# and on the GPU JAX would reserve most of its memory the first time it runs.
os.environ.setdefault("JAX_PLATFORMS", "cpu")
