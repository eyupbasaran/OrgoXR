// Colours and sizes from docs/build/03-visual-design.md: Jmol hues adjusted for passthrough.
export const ELEMENT_COLOURS: Record<string, string> = {
  C: '#4A4F57', // charcoal: Jmol's grey blends into real-world greys
  H: '#F2F2F2',
  O: '#E8303A',
  N: '#3A62F0',
  B: '#FFB5B5',
  Cl: '#2FC84A',
  Br: '#A62929',
  S: '#F2D23A',
};

export const VAN_DER_WAALS: Record<string, number> = { H: 1.2, C: 1.7, N: 1.55, O: 1.52, B: 1.92, Cl: 1.75, Br: 1.85, S: 1.8 }; // Å

export const BALL = 0.3; // ball-and-stick atoms: 0.3 × the van der Waals radius
export const BOND_RADIUS = 0.17; // Å
export const ARROW = '#E69F00'; // Okabe–Ito orange, used by no element
export const OUTLINE = '#1A1D22';
export const INK = '#F0EFEC'; // light text and marks, readable over passthrough and the dark desktop

export const atomRadius = (element: string): number => BALL * (VAN_DER_WAALS[element] ?? 1.7);
