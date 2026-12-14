"""Curved arrows and the bonds that time them (pipeline stage 10, ADR-04).

Each bond of a step has a role, from its Lewis orders at the two ends and its
Wiberg orders along the way. An arrow grows with the progress of one bond that
changes, its anchor. The definitions write their arrows by hand; `derive` works
them out from the two intermediates' bond-electron bookkeeping, so the compiler
can check the hand-written set against what the structures imply (FR-P08).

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


Site = tuple  # ("lp", atom) or ("bond", a, b) with a < b, by map number
Move = tuple[Site, Site]  # one electron pair, from a source to a sink


def _bond_site(a: int, b: int) -> Site:
    return ("bond", min(a, b), max(a, b))


def _atoms(site: Site) -> set[int]:
    return {site[1]} if site[0] == "lp" else {site[1], site[2]}


def derive(orders: Bonds, pairs: dict[int, int], after: Bonds, after_pairs: dict[int, int],
           limit: int = 64) -> list[frozenset]:
    """Every set of arrows that turns one Lewis structure into the next (bond orders and lone pairs by map
    number), each arrow moving one electron pair from a lone pair or a bond to a bond or a lone pair it
    touches: a lone pair into a bond of its atom, a bond into a bond that shares an atom with it, or a bond
    into a lone pair on one of its own atoms. The pairs that leave (bonds that lose order, lone pairs that
    are used) must match the pairs that arrive one to one. Each set is a frozenset of (source, sink, count)
    moves; there are several when the bookkeeping allows more than one way, as for a cyclic step, which can
    run either way round. Empty when none exists (an odd number of electrons moves, or a pair would have to
    jump between atoms that share no bond)."""
    sources, sinks = [], []
    for bond in sorted(orders.keys() | after.keys(), key=sorted):
        change = after.get(bond, 0) - orders.get(bond, 0)
        (sources if change < 0 else sinks).extend([_bond_site(*bond)] * abs(change))
    for atom in sorted(pairs.keys() | after_pairs.keys()):
        change = after_pairs.get(atom, 0) - pairs.get(atom, 0)
        (sources if change < 0 else sinks).extend([("lp", atom)] * abs(change))
    if len(sources) != len(sinks):
        return []

    def fits(source: Site, sink: Site) -> bool:
        if source[0] == "lp":
            return sink[0] == "bond" and source[1] in _atoms(sink)
        if sink[0] == "lp":
            return sink[1] in _atoms(source)
        return sink != source and bool(_atoms(source) & _atoms(sink))

    found: set[frozenset] = set()
    used = [False] * len(sinks)
    chosen: list[Move] = []

    def search(k: int) -> None:
        if len(found) >= limit:
            return
        if k == len(sources):
            counts: dict[Move, int] = {}
            for move in chosen:
                counts[move] = counts.get(move, 0) + 1
            found.add(frozenset((source, sink, n) for (source, sink), n in counts.items()))
            return
        tried = set()
        for j, sink in enumerate(sinks):
            if not used[j] and sink not in tried and fits(sources[k], sink):
                tried.add(sink)
                used[j] = True
                chosen.append((sources[k], sink))
                search(k + 1)
                chosen.pop()
                used[j] = False

    search(0)
    return sorted(found, key=lambda moves: sorted(moves))


def moves_of(arrows, orders: Bonds, after: Bonds) -> frozenset:
    """Hand-written arrows (sites as map numbers) as the moves `derive` gives: an arrow into an atom is a
    lone pair on it when it leaves a bond of that atom, else the bond that forms between the atom and the
    arrow's source. A pair that a drawing passes through an atom's lone pair (a bond into the lone pair,
    then the lone pair into another bond: the relay of a proton transfer drawn in two arrows) counts as one
    move, since the lone pairs end as they began."""
    moves: list[list[Site]] = []
    for arrow in arrows:
        source_raw, sink_raw = arrow["from"], arrow["to"]
        source = ("lp", source_raw["lone_pair"]) if "lone_pair" in source_raw else _bond_site(*source_raw["bond"])
        ends = _atoms(source)
        if "bond" in sink_raw:
            sink = _bond_site(*sink_raw["bond"])
        else:
            atom = sink_raw.get("atom", sink_raw.get("lone_pair"))
            if atom in ends and len(ends) == 2:
                sink = ("lp", atom)
            else:
                partners = [end for end in sorted(ends) if end != atom
                            and after.get(frozenset((end, atom)), 0) > orders.get(frozenset((end, atom)), 0)]
                sink = _bond_site(partners[0], atom) if len(partners) == 1 else ("?", atom)
        moves.append([source, sink])
    relayed = True
    while relayed:
        relayed = False
        for into in moves:
            out = next((other for other in moves if other is not into and into[1][0] == "lp" and other[0] == into[1]), None)
            if out is not None:
                into[1] = out[1]
                moves.remove(out)
                relayed = True
                break
    counts: dict[Move, int] = {}
    for source, sink in moves:
        counts[(source, sink)] = counts.get((source, sink), 0) + 1
    return frozenset((source, sink, n) for (source, sink), n in counts.items())


def as_arrows(moves: frozenset, orders: Bonds) -> list[dict]:
    """A set of moves in the definitions' notation, lone pairs first, then along the flow of electrons:
    each arrow after the first starting, where it can, at a bond the arrow before it reaches."""
    flat = [(source, sink) for source, sink, n in sorted(moves) for _ in range(n)]
    ordered = [move for move in flat if move[0][0] == "lp"]
    rest = [move for move in flat if move[0][0] != "lp"]
    while rest:
        reached = _atoms(ordered[-1][1]) if ordered else set()
        follow = next((move for move in rest if _atoms(move[0]) & reached), rest[0])
        rest.remove(follow)
        ordered.append(follow)
    written = []
    for source, sink in ordered:
        start = {"lone_pair": source[1]} if source[0] == "lp" else {"bond": [source[1], source[2]]}
        if sink[0] == "lp":
            end = {"atom": sink[1]}
        elif source[0] == "lp" or orders.get(frozenset(sink[1:]), 0) == 0:
            other = [atom for atom in _atoms(sink) if atom not in _atoms(source)]
            end = {"atom": other[0]} if len(other) == 1 else {"bond": [sink[1], sink[2]]}
        else:
            end = {"bond": [sink[1], sink[2]]}
        written.append({"from": start, "to": end})
    return written
