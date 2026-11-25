"""Curved arrows and the bonds that time them (pipeline stage 10, ADR-04).

Each bond of a step has a role, from its Lewis orders at the two ends and its
Wiberg orders along the way. An arrow grows with the progress of one bond that
changes, its anchor. The arrows are hand-written in the definitions for now;
deriving them from bond-electron matrices follows (spike S04).

`push` is the electron bookkeeping of correctness gate 5: each arrow moves one
electron pair, and the whole set, applied to a step's first intermediate, must
give its second. A cyclic set (Diels–Alder) passes in either direction.

`role` and `anchor` address atoms by row index, with a bond a sorted pair of rows;
`push` works on map numbers, as the definitions do.
"""

from __future__ import annotations

import numpy as np

CHANGING = 0.3  # a Wiberg change below this leaves a bond drawn unchanged (04-animation §4, ADR-04)

Bonds = dict[frozenset[int], int]  # bond -> Lewis order


class ArrowError(ValueError):
    """No single changing bond can time the arrow."""


def push(orders: Bonds, pairs: dict[int, int], arrows, after: Bonds) -> tuple[Bonds, dict[int, int], list[str]]:
    """Apply `arrows` (sites as map numbers) to a Lewis structure: bond `orders` and lone `pairs` per atom.

    Each arrow takes one electron pair from its source, a lone pair or a bond, and puts it into its sink:
    a bond that forms or gains order, or a lone pair on one end of the bond it leaves. An arrow from a
    bond to an atom outside it forms the bond between that atom and the source's atom that `after`, the
    next intermediate's bonds, has it bonded to. Returns the orders and lone pairs that result, and the
    arrows that cannot move a pair as written."""
    orders, pairs, problems = dict(orders), dict(pairs), []
    for number, arrow in enumerate(arrows, 1):
        source, sink = arrow["from"], arrow["to"]
        if "lone_pair" in source:
            atom = source["lone_pair"]
            if pairs.get(atom, 0) < 1:
                problems.append(f"arrow {number} starts at atom {atom}, which has no lone pair")
                continue
            pairs[atom] -= 1
            ends = {atom}
        elif "bond" in source:
            bond = frozenset(source["bond"])
            if orders.get(bond, 0) < 1:
                problems.append(f"arrow {number} starts at bond {sorted(bond)}, which is not there")
                continue
            orders[bond] -= 1
            ends = set(bond)
        else:
            problems.append(f"arrow {number} starts at an atom, not at a lone pair or a bond")
            continue
        if "bond" in sink:
            target = frozenset(sink["bond"])
            if not target & ends:
                problems.append(f"arrow {number} ends at bond {sorted(target)}, which does not touch its source")
                continue
            orders[target] = orders.get(target, 0) + 1
            continue
        atom = sink.get("atom", sink.get("lone_pair"))
        if atom in ends and len(ends) == 2:  # a bond breaking towards one of its own atoms
            pairs[atom] = pairs.get(atom, 0) + 1
            continue
        partners = [end for end in sorted(ends) if end != atom and after.get(frozenset((end, atom)), 0) > orders.get(frozenset((end, atom)), 0)]
        if len(partners) != 1:
            problems.append(f"arrow {number} ends at atom {atom}, but no single bond to it forms from its source")
            continue
        bond = frozenset((partners[0], atom))
        orders[bond] = orders.get(bond, 0) + 1
    return {bond: order for bond, order in orders.items() if order}, pairs, problems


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
