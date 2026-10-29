"""Curved arrows and the bonds that time them (pipeline stage 10, ADR-04).

Each bond of a step has a role, from its Lewis orders at the two ends and its
Wiberg orders along the way. An arrow grows with the progress of one bond that
changes, its anchor. The arrows are hand-written in the definitions for now;
deriving them from bond-electron matrices follows (spike S04).

Atoms are addressed by row index; a bond is a sorted pair of rows.
"""

from __future__ import annotations

import numpy as np

CHANGING = 0.3  # a Wiberg change below this leaves a bond drawn unchanged (04-animation §4, ADR-04)


class ArrowError(ValueError):
    """No single changing bond can time the arrow."""


def role(order_start: int, order_end: int, wiberg) -> str:
    """forming, breaking, changing or spectator. The Lewis orders at the two ends of the step
    decide, except that a bond whose Wiberg order moves by CHANGING or more is changing too."""
    if order_start == 0:
        return "forming"
    if order_end == 0:
        return "breaking"
    if order_start != order_end or np.ptp(wiberg) >= CHANGING:
        return "changing"
    return "spectator"


def anchor(arrow: dict, bonds: list[tuple[int, int]], roles: list[str]) -> int:
    """Index of the bond whose progress times `arrow`, whose sites are rows:

    - an arrow into a bond is timed by that bond;
    - a lone pair into an atom, by the bond the two atoms form;
    - a bond into one of its own atoms, by that bond, which breaks;
    - a bond into another atom, by the bond that atom forms with the source bond.
    """
    source, sink = arrow["from"], arrow["to"]
    if "bond" in sink:
        candidates = [tuple(sorted(sink["bond"]))]
    else:
        target = sink.get("atom", sink.get("lone_pair"))
        if "lone_pair" in source:
            candidates = [tuple(sorted((source["lone_pair"], target)))]
        elif target in source["bond"]:
            candidates = [tuple(sorted(source["bond"]))]
        else:
            candidates = [tuple(sorted((atom, target))) for atom in source["bond"]]
    found = [k for k, pair in enumerate(bonds) if pair in candidates and roles[k] != "spectator"]
    if len(found) != 1:
        raise ArrowError(f"no single changing bond times the arrow {arrow}")
    return found[0]
