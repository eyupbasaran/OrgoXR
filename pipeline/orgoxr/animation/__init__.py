"""From a computed path to animation frames (docs/build/04-animation.md, §2).

Frames are arrays of shape (frames, atoms, 3) in Å, with atoms in map-number order.
The geometry stays the computed one: these steps only relabel identical atoms,
remove rigid-body motion and choose where along the path the frames sit.
"""
