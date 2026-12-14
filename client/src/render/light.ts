// Glows that add light and never hide the room (docs/build/03-visual-design.md §6): the colour is added to what is
// behind, scaled by the glow's alpha, and the alpha behind is kept as it was (factors zero and one), so in passthrough
// the camera image shows through. Plain additive blending would add to the alpha too and partly cover it.
import { AddEquation, CustomBlending, OneFactor, SrcAlphaFactor, ZeroFactor, type Material } from 'three';

export function addsLight<M extends Material>(material: M): M {
  material.blending = CustomBlending;
  material.blendEquation = AddEquation;
  material.blendSrc = SrcAlphaFactor;
  material.blendDst = OneFactor;
  material.blendSrcAlpha = ZeroFactor;
  material.blendDstAlpha = OneFactor;
  return material;
}
