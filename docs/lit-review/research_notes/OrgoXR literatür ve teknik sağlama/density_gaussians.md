# OrgoXR electron-density layer: Gaussian splats for quantum-chemical densities along an IRC (correctness, fitting, signed fields, metrics, Quest 3 rendering)

Research notes, 25 Oct 2026. Atomic units throughout (bohr, e·bohr⁻³ = "a.u.") unless stated. "Splat" = one anisotropic 3D Gaussian. Notation: a normalized splat is
G_j(r) = w_j (2π)^(-3/2) |Σ_j|^(-1/2) exp(-½ (r-μ_j)ᵀ Σ_j⁻¹ (r-μ_j)), so ∫G_j d³r = w_j (the splat's electron count) and a mixture ρ̂ = Σ_j G_j holds N̂ = Σ_j w_j electrons in closed form.

Own computations referred to below (clearly labelled as such, not literature):
(a) basis-product term counts for C6H10 (Diels–Alder TS) and [Cl–CH3–Cl]⁻ (identity SN2 TS) in def2-SVP, computed from the Basis Set Exchange shell structures;
(b) a PyTorch toy experiment (CPU, float64) fitting non-negative anisotropic Gaussian mixtures (softplus weights, Cholesky precisions, Adam, 1,500 iterations — 2,000 per frame and 500 for warm starts in the frame-difference test — relative-L2 loss on a uniform 32³–36³ grid, initial centres sampled from the target density) to analytic toy densities: T1 = one doubly occupied 2p-type Gaussian orbital density (∝ x² e^(-r²)); T2 = an ethylene-like π-bond density (two p_x Gaussians 2.53 bohr apart; nodal plane); T3 = an H2-like σ-bond density built from Slater 1s functions (ζ = 1.24, R = 1.40 bohr; nuclear cusps); plus a frame-difference test (T3 at R = 1.40 → 1.42 bohr). Script: `C:\Users\eyupa\AppData\Local\Temp\claude\C--Users-eyupa-OrgoXR\e89a88d6-ef99-490a-8b13-676103d959de\scratchpad\gmm_toy.py` (session scratchpad; results in `gmm_toy_results.json` next to it; ~21 min on CPU). Toy numbers are indicative only (coarse grids, single random restarts, no densification).

---

## Q1. Prior work: who represents densities as Gaussian mixtures, and how are the mixtures fitted (EM, NNLS/least squares, KL, gradient descent)?

### Takeaway
Gaussian-mixture density models are mature in four separate communities — molecular shape (Grant & Pickup: fixed isotropic atomic Gaussians, no fitting), cryo-EM (Kawabata's gmfit/gmconvert: EM on density-weighted voxels), quantum chemistry (RI/density fitting with signed atom-centred auxiliary Gaussians in the Coulomb metric; ISA-family/GISA/LISA and BFit with non-negative Gaussians by Kullback–Leibler minimisation) and 2023–2026 3DGS-derived scientific work (VEG, iVR-GS, R²-Gaussian, CryoSplat, volumetric primitives: gradient descent + adaptive density control). I found no work that represents molecular electron densities or orbitals as anisotropic 3DGS-style splats for real-time/XR display, so OrgoXR is novel in combination, while each ingredient has precedent.

### Cited Findings
**Molecular shape (chemistry, 1995–)**
- Grant & Pickup, "A Gaussian Description of Molecular Shape", J. Phys. Chem. 99(11), 3503–3510 (1995), DOI 10.1021/j100011a016 (Crossref-verified) — [Crossref](https://api.crossref.org/works/10.1021/j100011a016).
- In this description each atom is a Gaussian p·e^(−w·r²); p is fixed at 2.7 and the width w is chosen per atom so that the Gaussian's volume integral equals the hard-sphere volume 4πr³/3; overlaps stay Gaussian (Gaussian product theorem) and are summed by inclusion–exclusion (OpenEye evaluates intersections up to 6th order); the Gaussian volume reproduces the hard-sphere volume to "typically ~0.1%" — [OpenEye Shape TK theory](https://docs.eyesopen.com/toolkits/cpp/shapetk/shape_theory.html). Annotation: this is a parametric shape surrogate, not a fit to a QM density, and uses isotropic, positive, atom-centred Gaussians only.
- Follow-up: Grant, Gallardo & Pickup, "A fast method of molecular shape comparison: a simple application of a Gaussian description of molecular shape", J. Comput. Chem. 17, 1653–1666 (1996) (the basis of ROCS) — [bibliographic index](https://ftp.math.utah.edu/pub/tex/bib/idx/jcomputchem1990/17/14/1653_1666.html) (DOI not verified here).

**Cryo-EM density maps → GMM (structural biology)**
- Kawabata, "Multiple Subunit Fitting into a Low-Resolution Density Map of a Macromolecular Complex Using a Gaussian Mixture Model", Biophys. J. 95(10), 4643–4658 (2008), DOI 10.1529/biophysj.108.137125: the map is converted to a GMM with a modified EM in which each grid point is weighted by its density (number of observations ∝ density); initial parameters from K-means; the number of Gaussians N is user-set (larger N = more detail); covariances are general (anisotropic) matrices; the overlap of two GMMs is a closed-form sum of pairwise Gaussian overlap integrals, used as a fitness with analytic forces/torques — [PMC2576401](https://pmc.ncbi.nlm.nih.gov/articles/PMC2576401).
- Kawabata, "Gaussian-input Gaussian mixture model for representing density maps and atomic models", J. Struct. Biol. 203(1), 1–16 (2018), DOI 10.1016/j.jsb.2018.03.002 — [Crossref query](https://api.crossref.org/works?query.bibliographic=Kawabata+Gaussian-input+Gaussian+mixture+model+representing+density+maps+atomic+models&rows=3). The gmconvert source is open (LGPLv3, announced May 2018) and uses the "GMM-input EM algorithm" by default; it converts atomic models and 3D density maps into GMMs — [PDBj gmfit page](https://pdbj.org/gmfit).
- CryoSplat (Chen & Ling, ICLR 2026, arXiv 2508.04929): GMMs as "a continuous, compact, and physically interpretable representation of molecular density"; off-the-shelf Gaussian splatting is incompatible with cryo-EM because of "mismatches in the image formation physics", so they introduce orthogonal-projection-aware splatting with a view-dependent normalisation term; random initialisation, reconstruction directly from particle images — [arXiv](https://arxiv.org/abs/2508.04929).

**Quantum-chemical density fitting (signed, atom-centred, linear)**
- Density fitting / RI expands ρ in an auxiliary Gaussian basis; Dunlap, Connolly & Sabin, J. Chem. Phys. 71(8), 3396–3402 (1979), DOI 10.1063/1.438728, and Whitten, J. Chem. Phys. 58(10), 4496–4501 (1973), DOI 10.1063/1.1679012, are the standard citations — [reference list in arXiv 2405.08161](https://arxiv.org/pdf/2405.08161); [Crossref (Dunlap)](https://api.crossref.org/works?query.bibliographic=Dunlap+Connolly+Sabin+On+some+approximations+in+applications+of+X+alpha+theory+1979&rows=2); [Crossref (Whitten)](https://api.crossref.org/works?query.bibliographic=Whitten+Coulombic+potential+energy+integrals+and+approximations+1973&rows=2). A review credits Dunlap et al. with variational Coulomb ("robust") fitting, Whitten having proposed the idea earlier — [Theor. Chem. Acc. review (UF)](https://ofdft.phys.ufl.edu/research/TheoretChemAccounts140.37.pdf). Robust fits correct the target to first order in the fitting error — [Dunlap, PCCP 2000](https://pubs.rsc.org/en/content/articlelanding/2000/cp/b000027m). Robust fitting with local domains or non-Coulomb metrics is not manifestly positive semidefinite — [Merlot et al., J. Comput. Chem. 2013](https://cris.unibo.it/handle/11585/399559). Annotation: RI coefficients are signed and the auxiliary functions carry angular momentum, so an RI expansion is not a non-negative splat set.
- PySCF writes densities to cube files with `cubegen.density(mol, outfile, dm, nx=80, ny=80, nz=80, resolution=None, margin=3.0)`; it evaluates AOs blockwise (`mol.eval_gto('GTOval', …)`, blocks of 8,000 points) and contracts them with `numint.eval_rho(mol, ao, dm)`; coordinates in bohr, density in e/bohr³ — [PySCF source, tools/cubegen.py](https://github.com/pyscf/pyscf/blob/master/pyscf/tools/cubegen.py).

**Non-negative Gaussian density models in chemistry (positive, mostly spherical, KL objective)**
- The Iterative Stockholder (ISA) family uses the Kullback–Leibler entropy as objective, with the promolecule a sum of spherical, non-negative pro-atom densities; Benda, Cancès, Ehrlacher & Stamm give a unified treatment, introduce L-ISA, and show ISA algorithms are alternating-minimisation schemes with new convergence results (J. Chem. Phys. 156, 164107, 2022) — [HAL](https://hal.archives-ouvertes.fr/hal-03338862); [arXiv 2405.08455](https://arxiv.org/abs/2405.08455v2).
- A 2024 numerical study on 48 molecules finds LISA-family methods more efficient and accurate than GISA (Gaussian-ISA) and MBIS, without MBIS's anomalous anion charges; LISA can show elevated entropy without diffuse functions — [arXiv 2405.08455](https://arxiv.org/abs/2405.08455v2).
- BFit (Python, GPLv3): fits "a convex sum of Gaussian functions to any probability distribution", e.g. the electron density; objectives: least squares, KL divergence, Tsallis divergence; s- and p-type Gaussians; citation Tehrani et al., J. Comput. Chem. 44(25), 1998–2015 (2023), DOI 10.1002/jcc.27170 — [PyPI qc-BFit](https://pypi.org/project/qc-BFit/).
- Atomic Shell Approximation (ASA) fitted densities for quantum similarity: Amat & Carbó-Dorca, "Quantum similarity measures under atomic shell approximation: First order density fitting using elementary Jacobi rotations", J. Comput. Chem. 18, 2023–2039 (1997) — [bibliographic index](https://ftp.math.utah.edu/pub/tex/bib/idx/jcomputchem1990/18/16/2023_2039.html) (whether coefficients are constrained positive was not verified).

**3DGS-style scientific / volume representations (2023–2026; gradient descent)**
- 3DGS itself: Adam-type optimisation of positions, covariances (Σ = R S Sᵀ Rᵀ, quaternion + exponentiated scales), opacities and SH colours with adaptive density control; loss (1−λ)L1 + λ·D-SSIM, λ = 0.2; scenes use 1–5 million Gaussians — [Kerbl et al., ar5iv](https://ar5iv.labs.arxiv.org/html/2308.04079).
- VEG (Dyken, Sewell, Usher et al., arXiv 2504.13339; listed as accepted to IEEE TVCG/PacificVis 2026): Gaussians store scalar values instead of colour/opacity so the transfer function can be changed without retraining; directly initialised from the volume (no SfM/COLMAP); opacity-guided training across multiple transfer functions; claims up to 3600× compression and >500 fps unstructured volume rendering — [arXiv](https://arxiv.org/abs/2504.13339v2); [EVL record](https://www.evl.uic.edu/pubs/2998).
- iVR-GS (Tang, Yao & Wang, IEEE TVCG 31(6), 2025; arXiv 2504.17954): inverse volume rendering from images rendered with several basic transfer functions, each covering a disjoint part of the volume, as composable editable 3D Gaussians; better than Plenoxels, CCNeRF and base 3DGS on their datasets — [arXiv](https://arxiv.org/abs/2504.17954); [NSF PAR](https://par.nsf.gov/biblio/10601065).
- R²-Gaussian (Zha et al., NeurIPS 2024): 3DGS for sparse-view CT; identifies an "integration bias" in standard 3DGS when Gaussians are meant to represent a density whose line integrals form X-ray projections, and rectifies the 3D→2D projection — [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/hash/4f550cb7b30b59553e50cd08a9dbf068-Abstract.html).
- Volumetrically consistent 3D Gaussian rasterization (Talegaonkar, Belhe, Ramamoorthi & Antipa, CVPR 2025, pp. 10953–10963): integrates the 3D Gaussians volumetrically to compute transmittance analytically, giving more physically accurate α than 3DGS; matches state-of-the-art 3DGS tomography with fewer points — [CVF open access](https://openaccess.thecvf.com/content/CVPR2025/html/Talegaonkar_Volumetrically_Consistent_3D_Gaussian_Rasterization_CVPR_2025_paper.html).
- Condor et al., "Don't Splat your Gaussians: Volumetric Ray-Traced Primitives for Modeling and Rendering Scattering and Emissive Media", ACM TOG 2025 (arXiv 2405.15425): closed-form transmittance/emission for Gaussian and Epanechnikov kernels; a Disney cloud represented with ~5.6k Gaussians (~224 KB) instead of a 1024³ grid (~4 GB), "at a potential cost of detail" — [arXiv](https://arxiv.org/abs/2405.15425); [OpenAlex DOI 10.1145/3711853](https://api.openalex.org/works/doi:10.1145%2F3711853).
- ParticleGS (Jiang et al., SC26, arXiv 2607.22956): 3DGS for 281-million-particle HACC cosmology data; 662 fps; 30.03 dB PSNR at 65× compression — [arXiv](https://arxiv.org/abs/2607.22956).
- Multi-layer Gaussian splatting for immersive anatomy visualization (IEEE TVCG 2025, arXiv 2410.16978): layered splat models trained on CT renderings for real-time VR viewing — [arXiv](https://arxiv.org/abs/2410.16978).

**Molecular orbitals / electron densities with splats**
- Two searches (Oct 2026) found no 3DGS-based work on molecular orbitals or electron densities; the closest recent work is MOrbVis (Ito, Tsuji, Nakano & Kasagi, ACS Omega 11(24), 36291–36301, 2026, DOI 10.1021/acsomega.6c04162), which evaluates GTOs (s–g shells) on grids in WebGPU compute shaders and extracts marching-cubes isosurfaces (± lobes as separate meshes), with volume rendering only listed as future work and no VR — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13294918/).

**Approximation theory**
- Location–scale mixtures of an essentially bounded PDF can approximate any PDF in L_p (finite p ≥ 1); location–scale mixtures of a continuous PDF approximate any continuous PDF uniformly on compact sets (Nguyen, Chamroukhi et al.; journal version Commun. Stat. Theory Methods 2023) — [arXiv 2008.09787](https://arxiv.org/abs/2008.09787v3); [IDEAS](https://ideas.repec.org/a/taf/lstaxx/v52y2023i14p5048-5059.html); [arXiv 1903.00147](https://arxiv.org/pdf/1903.00147).
- Mixture reduction: Runnalls, "Kullback-Leibler Approach to Gaussian Mixture Reduction", IEEE Trans. Aerosp. Electron. Syst. 43(3), 989–999 (2007), DOI 10.1109/TAES.2007.4383588 (bibliographic data verified; its pairwise moment-preserving merge with a KL-based cost is described from general knowledge, full text not read) — [Crossref query](https://api.crossref.org/works?query.bibliographic=Runnalls+Kullback-Leibler+approach+to+Gaussian+mixture+reduction&rows=2).

### Inferences
- Fitting-method map (synthesis of the sources above):

| Family | Weights | Shape | Objective | Optimiser | Fit to |
|---|---|---|---|---|---|
| Grant & Pickup / ROCS | positive, fixed (p = 2.7) | isotropic, atom-centred | none (parametric) | — | hard-sphere volume |
| gmconvert (Kawabata) | positive (mixture weights) | anisotropic, free centres | density-weighted log-likelihood (= KL to the normalised map) | EM (K-means init) | voxel map or atoms |
| RI / density fitting | signed | atom-centred shells (s, p, d…) | Coulomb (or overlap) metric | linear solve | ρ from basis products |
| ISA / GISA / LISA, BFit | non-negative | spherical (s; BFit also p) | KL divergence (BFit also LSQ, Tsallis) | alternating minimisation / fixed-point | QM density |
| VEG, R²-Gaussian, CryoSplat, 3DGS | non-negative opacity/density | anisotropic | image-space or projection loss | Adam + densify/prune | rendered images / projections |

- OrgoXR's target (a known 3D scalar field on every frame) is closest to gmconvert/BFit/GISA, not to 3DGS: no inverse rendering is needed, so a field-space loss is cheaper, view-independent and gives directly interpretable error metrics. 3DGS contributes the anisotropic parameterisation, the densify/prune heuristics and the renderer.

### Gaps
- No published electron-density (or MO) Gaussian-splat representation was found, hence no literature values for splat counts vs. error for 10–30-atom molecules; the numbers in Q6 are estimates plus toy results.
- Full texts of Kawabata 2018 (GMM-input EM equations), BFit 2023 and Amat & Carbó-Dorca 1997 were not read; positivity handling in ASA and the exact gmconvert update rules are unverified.

---

## Q2. Is the "analytic initialisation" claim correct? (Gaussian product theorem for s vs. p/d Cartesian Gaussians, contractions, negative density-matrix elements, number of terms) — and better initialisations

### Takeaway
The claim is only true for primitive s-type Gaussians. For p/d functions the product of two Cartesian Gaussians is a Gaussian times a polynomial (a finite sum of Hermite Gaussians, i.e. derivatives of Gaussians), which is sign-changing and is not a Gaussian; contraction coefficients and off-diagonal density-matrix elements can be negative; and the exact expansion is large — for the 16-atom Diels–Alder TS in def2-SVP, 7,503 primitive Gaussian envelopes (only 3,403 of them pure s–s Gaussians) carrying 30,240 signed Hermite terms. The density of a molecule described with p/d functions is, generically, not exactly representable as any finite Gaussian mixture (signed or non-negative), although non-negative mixtures approximate it arbitrarily well. Initialise instead from non-negative, chemically meaningful pieces: localized-orbital (IBO) densities by moment matching, atom-centred promolecule Gaussians, or density-weighted EM/k-means.

### Cited Findings
- The McMurchie–Davidson scheme (Hermite-Gaussian expansion of products of Cartesian Gaussians): McMurchie & Davidson, "One- and two-electron integrals over cartesian gaussian functions", J. Comput. Phys. 26(2), 218–231 (1978), DOI 10.1016/0021-9991(78)90092-X — [Crossref query](https://api.crossref.org/works?query.bibliographic=McMurchie+Davidson+one-+and+two-electron+integrals+over+cartesian+gaussian+functions&rows=2).
- Contraction coefficients are negative in common basis sets: carbon 6-31G "SP" shell, s-coefficients −0.1193324198, −0.1608541517, +1.143456438 — [Basis Set Exchange, 6-31G C](https://www.basissetexchange.org/api/basis/6-31g/format/gaussian94/?elements=6); def2-SVP Cl has e.g. −0.10009298909 (3-primitive s shell) and −0.00878 (5-primitive p shell) — [Basis Set Exchange, def2-SVP](https://www.basissetexchange.org/api/basis/def2-svp/format/gaussian94/?elements=1,6,17).
- def2-SVP shell structure (primitives per contracted shell): H s(3), s(1), p(1); C s(5), s(1), s(1), p(3), p(1), d(1); Cl s(5), s(3), s(1), s(1), p(5), p(1), p(1), d(1) — [Basis Set Exchange](https://www.basissetexchange.org/api/basis/def2-svp/format/gaussian94/?elements=1,6,17).
- Non-negative mixtures are dense in L_p for densities — [Nguyen et al., arXiv 2008.09787](https://arxiv.org/abs/2008.09787v3).
- IBOs are a unitary rotation of the occupied orbitals (hence the density is unchanged) showing cores, lone pairs, two- and multi-centre bonds directly — [Wikipedia: Intrinsic bond orbitals](https://en.wikipedia.org/wiki/Intrinsic_bond_orbitals); changes of IBOs along the reaction coordinate reproduce curly-arrow mechanisms — [Knizia & Klein, Angew. Chem. Int. Ed. 54, 5518 (2015), PubMed](https://pubmed.ncbi.nlm.nih.gov/25737294).
- Kawabata initialises density-map GMMs with K-means and fits by density-weighted EM — [PMC2576401](https://pmc.ncbi.nlm.nih.gov/articles/PMC2576401).

### Inferences
**(a) What the product theorem actually gives.** For primitive Cartesian Gaussians g_a = x_Aⁱ y_Aᵏ z_Aᵐ e^(−a r_A²) and g_b = x_Bʲ y_Bˡ z_Bⁿ e^(−b r_B²) (r_A = r − A):
- Exponential part (Boys' Gaussian product theorem): e^(−a r_A²) e^(−b r_B²) = K_AB e^(−p r_P²), with p = a + b, P = (aA + bB)/p, K_AB = exp(−(ab/p)|A−B|²). For s–s pairs this is a single isotropic Gaussian centred on the AB segment — note: isotropic, never anisotropic.
- Polynomial part survives: x_Aⁱ x_Bʲ = Σ_{t=0}^{i+j} E_t^{ij} Λ_t(x), where Λ_t = (∂/∂P_x)ᵗ e^(−p x_P²) are Hermite Gaussians (McMurchie–Davidson). Λ_0 is a Gaussian; Λ_t (t ≥ 1) changes sign and integrates to zero. Example: p_x(A)·p_x(B) ∝ (x−A_x)(x−B_x)e^(…) is negative for x between A_x and B_x; same-centre p_x² ∝ x_A² e^(−p r_A²) = [Λ_0/(2p) + Λ_2/(4p²)] is non-negative but vanishes on the plane x = A_x and is not a Gaussian.
- So "a product of two Gaussian functions is again a Gaussian" holds only for s-type primitives; for p/d products it is "a Gaussian envelope times a polynomial".

**(b) Exact representability (answer to the key question).**
- A non-negative finite mixture with at least one non-zero weight is strictly positive everywhere, so it cannot exactly represent any piece that vanishes somewhere (single orbital densities with nodal planes, π densities, ± parts of difference densities).
- For the total density (which is positive): collect ρ = Σ_μν P_μν φ_μ φ_ν by distinct Gaussian envelopes e^(q_k(r)), q_k(r) = −p_k|r−P_k|² (distinct (p_k, P_k) pairs; constant factors such as K_AB absorbed into the coefficients), giving ρ = Σ_k π_k(r) e^(q_k(r)) with polynomial coefficients π_k. Functions π(r)e^(q(r)) with distinct (p, P) are linearly independent (exponential-polynomial independence), so this representation is unique; a finite Gaussian mixture (any centres, covariances, signs) corresponds to all π_k being constants. Same-centre p/d terms (e.g. the quadratic form rᵀQr e^(−p r²) from P_xx, P_yy, P_xy… of one shell pair) are not constant, so ρ is generically not an exact finite Gaussian mixture of any sign pattern. It is a finite sum of Hermite Gaussians (signed), and it is a limit of non-negative mixtures (density result above). The standard approximations are therefore: (i) truncated non-negative mixtures fitted numerically (what OrgoXR proposes), (ii) signed atom-centred auxiliary expansions (RI), (iii) spherical non-negative pro-atom expansions (ISA/GISA/BFit/Grant–Pickup).
- Toy check (own computation, T1): a single 2p-orbital density (2 e) needs ≥ 2 non-negative splats for ~10% relative L1 error, 4 for ~4%, 8 for ~0.1% on a 32³ grid (K = 1: 68%). The π-bond (T2): K = 4 → 10.8%, K = 8 → 4.9%, K = 16 → 1.4%, K = 32 → 0.43%. So nodal structure is approximable with a modest number of lobed splats, but never exactly.

**(c) Contractions and density-matrix signs.** A contracted function φ_μ = Σ_k d_kμ g_k; each AO pair yields K_μ K_ν primitive products with prefactors P_μν d_kμ d_lν N_k N_l K_AB. Signs are negative whenever P_μν < 0 or d_kμ d_lν < 0 (negative contraction coefficients exist, see BSE data). P = 2C_occC_occᵀ is positive semidefinite with P_μμ ≥ 0, but off-diagonal P_μν take both signs (antibonding/phase combinations; the sign of an individual P_μν also flips with an arbitrary sign convention of φ_μ, so it carries no meaning on its own). Hence even an s-only "analytic" initialisation is a signed mixture and violates the proposal's non-negativity constraint.

**(d) Number of terms (own computation from BSE shell structures; no screening).**

| System, def2-SVP | AOs (sph.) | AO pairs | primitive Cartesian fns | primitive-fn pairs | primitive shell pairs (= Gaussian envelopes) | of which s–s (true Gaussians) | Hermite terms Σ C(l_a+l_b+3, 3) |
|---|---|---|---|---|---|---|---|
| Diels–Alder TS C6H10 (46 e) | 134 | 9,045 | 220 | 24,310 | 7,503 | 3,403 | 30,240 |
| Identity SN2 TS [Cl–CH3–Cl]⁻ (44 e) | 65 | 2,145 | 120 | 7,260 | 2,016 | 780 | 9,006 |

Schwarz-type screening on K_AB removes many tight cross-centre pairs, and a diffuse-augmented basis (advisable for the anion) increases the counts; either way the exact expansion is ~10³–10⁴ signed envelopes with ~4–4.5× more Hermite components, versus the ~10²–10³ non-negative anisotropic splats wanted on the headset. Moreover every Hermite term with t+u+v > 0 integrates to zero, so N = Tr(PS) is carried entirely by the Λ_000 coefficients: dropping all higher Hermite terms keeps the electron count exactly while producing a wrong density — an early illustration that count conservation says little about shape.

**(e) Better initialisations (recommended order).**
1. IBO/LMO moment matching (chemically labelled, non-negative, exact partition): ρ = Σ_i 2|ψ_i|² over localized occupied orbitals (unitary invariance). For each LMO compute centroid m_i = ⟨r⟩_i and covariance C_i = ⟨(r−m_i)(r−m_i)ᵀ⟩_i from dipole and second-moment AO integrals; seed one splat (w = 2 e, μ = m_i, Σ = C_i), then split it into 2–8 children along its principal axes (two lobes for π and lone-pair LMOs; core LMOs: 1–2 tight isotropic splats). Fit each LMO density separately (errors add: ‖ρ − Σ_i ρ̂_i‖ ≤ Σ_i ‖ρ_i − ρ̂_i‖) or jointly; splats inherit a label (core / σ(C–C) / π / lone pair) that maps directly onto bonds and curly arrows (Knizia & Klein).
2. Promolecule seeding: per element, fit once a few positive isotropic Gaussians to the spherically averaged free-atom density (BFit/GISA style); place them on the nuclei; refine anisotropically. Exact atom counts by construction; gives the promolecule needed for deformation density at no extra cost.
3. Data-driven: weighted k-means / EM on density-weighted grid or importance samples (gmconvert style) — positive by construction, chemistry-agnostic, robust.
4. Use the analytic s-only (Λ_000) collapse only as a diagnostic, not as an initial non-negative mixture.

### Gaps
- No literature quantifies how many non-negative anisotropic Gaussians a real valence density of a C/N/O molecule needs at a given L1 error; this must be measured in the first weeks with PySCF.
- PySCF APIs checked in source this session: `tools.cubegen.density`, `scf.hf.init_guess_by_atom(mol)` ("superposition of atomic HF density matrix… occupancy averaged RHF", via `scf.atom_hf`) — [hf.py](https://github.com/pyscf/pyscf/blob/master/pyscf/scf/hf.py), and `lo.ibo.ibo(mol, orbocc, locmethod='IBO', …)` (Knizia, JCTC 2013, 9, 4834) — [ibo.py](https://github.com/pyscf/pyscf/blob/master/pyscf/lo/ibo.py). Moment integrals (`int1e_r`, `int1e_rr`) and Becke grids (`dft.gen_grid`) are from developer knowledge, not re-checked.

---

## Q3. Recommended fitting formulation (non-negativity, loss, sampling, densification/pruning, warm starts, correspondence/interpolation)

### Takeaway
Fit valence density in field space, not image space: normalized anisotropic splats with w_j = softplus(u_j) (or NNLS/KL multiplicative updates for weights), log-scales + unit quaternions, a loss that balances orders of magnitude (log-space or 1/ρ-weighted L2, or generalized KL), samples from a Becke quadrature grid plus box-uniform and isovalue-band samples, residual-driven densification with KL/moment-preserving merging, and persistent splat identities across all 150 frames (warm start + Hirshfeld-weighted advection with the atoms + temporal regulariser), so the client can interpolate parameters linearly.

### Cited Findings
- 3DGS adaptive density control: densify every 100 iterations when the average view-space positional gradient exceeds τ_pos = 0.0002; clone small Gaussians (under-reconstruction), split large ones into two with scale divided by φ = 1.6 and positions sampled from the parent; prune when α < ε_α and very large Gaussians; reset α near zero every 3,000 iterations; Σ = R S Sᵀ Rᵀ with normalised quaternion and exponentiated scales — [Kerbl et al., ar5iv](https://ar5iv.labs.arxiv.org/html/2308.04079).
- EM on density-weighted voxels with K-means initialisation (Kawabata) — [PMC2576401](https://pmc.ncbi.nlm.nih.gov/articles/PMC2576401).
- ISA-family objective = Kullback–Leibler entropy with non-negative pro-atoms; ISA algorithms are alternating minimisations — [Benda et al. 2022, HAL](https://hal.archives-ouvertes.fr/hal-03338862); BFit offers LSQ, KL and Tsallis objectives for convex Gaussian sums — [PyPI qc-BFit](https://pypi.org/project/qc-BFit/).
- VEG initialises Gaussians directly from the volume data (no SfM) — [arXiv 2504.13339](https://arxiv.org/abs/2504.13339v2).
- Dynamic 3D Gaussians keep each Gaussian's colour, opacity and size fixed while letting it move/rotate over time; local-rigidity regularisation makes Gaussians track the same physical region and yields dense 6-DOF tracking without correspondence input — [Luiten et al., 3DV 2024, arXiv 2308.09713](https://arxiv.org/abs/2308.09713).
- SC-GS drives dense Gaussians with sparse control points (6-DoF transforms, interpolation weights) and an as-rigid-as-possible loss — [Huang et al., CVPR 2024](https://openaccess.thecvf.com/content/CVPR2024/html/Huang_SC-GS_Sparse-Controlled_Gaussian_Splatting_for_Editable_Dynamic_Scenes_CVPR_2024_paper.html).
- Lander et al. move each grid point by a linear combination of atomic displacements weighted by Hirshfeld weights to visualise density changes along reaction paths — [Caltech record of Mol. Phys. 2023 paper](https://authors.library.caltech.edu/records/atmme-72342).
- Moment/KL-preserving mixture reduction — [Runnalls 2007, Crossref](https://api.crossref.org/works?query.bibliographic=Runnalls+Kullback-Leibler+approach+to+Gaussian+mixture+reduction&rows=2).

### Inferences
**Parameterisation.** μ_j ∈ ℝ³; Σ_j = R(q_j) diag(e^{2s_j}) R(q_j)ᵀ (quaternion q_j, log-scales s_j) — or a precision Cholesky factor with exp-diagonal; w_j = softplus(u_j) ≥ 0 (smooth, lets splats fade continuously, which matters for interpolation). Use normalized Gaussians so the stored weight is the electron count (closed-form N̂ = Σw_j, independent of Σ_j); a 3DGS-style "opacity" is not a mass and would make mass depend on scale.

**Which density to fit.** Fit the valence density ρ_val = ρ − Σ_core 2|ψ_c|² (core = C/N/O 1s and Cl [Ne] LMOs; non-negative, integrates to N_val) and represent cores, if shown at all, with 1–2 fixed tight splats per heavy atom. Rationale: hydrogenic 1s² cores have ρ(nucleus) ≈ 2Z³/π (≈ 1.4×10² a.u. for C, ≈ 3×10³ for Cl — own estimate), versus ~10⁻¹ a.u. in bonds and 10⁻³–10⁻² a.u. at typical isovalues, so an unweighted L2 loss on ρ (which weights errors by ρ²-scale magnitudes) is dominated by the cusp regions of the cores. (The toy T3 σ bond does not show this penalty: its cusps were under-resolved by the 0.29-bohr grid, and it fitted as well as the π bond — K = 4/8/16/32 → 3.7/3.6/1.0/0.70% relative L1 — so real all-electron densities on fine atom-centred grids will be harder than the toy suggests.)

**Loss (pick one; all differentiable; all keep w ≥ 0 via parameterisation).**
1. Log-space L2: Σ_g ω_g [ln(ρ̂_g + ε) − ln(ρ_g + ε)]², ε ≈ 10⁻⁴ a.u. — matches what the eye sees (isosurfaces/transfer functions span decades).
2. Relative (chi-square-like) L2: Σ_g ω_g (ρ̂_g − ρ_g)²/(ρ_g + ε).
3. Generalized KL (I-divergence) D(ρ‖ρ̂) = ∫ [ρ ln(ρ/ρ̂) − ρ + ρ̂] dr — the ISA/BFit/EM objective; convex in w for fixed shapes; the multiplicative fixed-point update w_j ← w_j ∫ ρ G_j/ρ̂ / ∫ G_j keeps w ≥ 0 and drives ∫ρ̂ → ∫ρ. Emphasises where density is, tolerates tails.
Plain L2 (the analytic ‖ρ−ρ̂‖² = ∫ρ² − 2⟨ρ,ρ̂⟩ + Σ_jk w_j w_k N(μ_j; μ_k, Σ_j+Σ_k)) is possible but core-dominated; the cross term needs 3-centre overlaps of basis products with rotated anisotropic Gaussians, which standard integral libraries do not provide, so quadrature is simpler.
Optional final polish: a short image-space loss on renderings with the actual client shader (VEG/iVR-GS-style) if the visual look must match a ray-marched reference.

**Weights by NNLS (alternating).** With means/covariances frozen, weights solve a convex QP: min_{w ≥ 0} ‖A w − ρ‖²_Ω (A_gj = G_j(r_g)/w_j). Lawson–Hanson NNLS (scipy.optimize.nnls) is practical for M ≲ a few thousand splats and G ~ 10⁵ samples and yields exact zeros (natural pruning). Alternate: NNLS (or KL multiplicative) for w; Adam for μ, s, q; repeat 3–5 cycles.

**Sampling (per frame, ~2–5×10⁵ points, resampled every few hundred steps).**
- Becke-partitioned atom-centred quadrature grid (radial × Lebedev) with weights ω_g — integrals and L1 errors come out directly.
- Box-uniform (or Sobol) points in the bounding box + 3–4 bohr margin — penalises spurious mass in empty space.
- Isovalue-band samples: points where ρ is within a factor ~2 of each displayed isovalue (e.g. 0.002, 0.02, 0.1 a.u.) and in bond regions — where viewers judge shape.
- Evaluate ρ at arbitrary points with PySCF AO evaluation + density-matrix contraction (as in cubegen); cost O(G·N_AO²), seconds per frame for N_AO ≈ 130–300.

**Densification / pruning (adapted from 3DGS, residual-driven instead of gradient-driven).** Every ~200 iterations: (i) evaluate the residual r_g = ρ_g − ρ̂_g; spawn splats at the largest positive-residual clusters with w = local residual mass and Σ = local second moment (greedy matching pursuit); (ii) split a splat whose share of the loss is high and whose largest scale exceeds a cap (children at ±σ along the major axis, scales/1.6 as in 3DGS); (iii) prune w_j < 10⁻⁴ e, and merge near-duplicates with moment-preserving (Runnalls-type) merges; (iv) enforce a hard budget M_max (e.g. 500–3,000 per field per frame). For sequences, densify freely only on the reference frame (reactant end) and a few anchor frames (TS); elsewhere allow only "dormant" splats (w → 0) to wake up rather than creating/deleting, so identities persist.

**Warm starts and correspondence (150 IRC frames).**
- Warm starting alone does not guarantee smooth motion: the fit is non-unique (many mixtures represent nearly the same density), so successive optimisations can swap roles between neighbouring splats or let them wander along flat directions of the loss, which shows up as flicker; hence the advection step and the explicit temporal regulariser below (own toy: warm starting cut the error of the fitted frame difference from 188% to 75% with 8 splats and from 75% to 30% with 16 splats, but did not make it accurate — see Q4).
- Initialise frame t+1 from frame t's solution and advect splats with the nuclei: μ_j ← μ_j + Σ_A h_A(μ_j) ΔR_A, where h_A are Hirshfeld (promolecule) weights — the same mapping Lander et al. use for grid points; optionally rotate Σ_j by the local deformation gradient.
- Refine 200–500 iterations with a temporal regulariser λ_t Σ_j [‖μ_j − μ̃_j‖²/ℓ² + ‖s_j − s_j^(t)‖² + (w_j − w_j^(t))²/w₀²] (ℓ ≈ 0.1 bohr), in the spirit of Dynamic 3D Gaussians' rigidity/isometry terms and SC-GS's control points (atoms are the control points, and their motion is known exactly from the IRC).
- Run a forward pass from the reactant and a backward pass from the product, start both from the TS, or smooth parameter trajectories (e.g. cubic smoothing spline over frames) followed by a short per-frame re-polish with small λ_t — avoids drift accumulating in one direction.
- Interpolation in the client: same splat j on every frame ⇒ interpolate μ (linear or Catmull–Rom), w (linear: Σw stays exactly N_val because both endpoints sum to N_val), and Σ in log-scale + quaternion slerp (or log-Euclidean) to stay SPD. Validate by holding out frames (fit every k-th frame, compare interpolated vs. true held-out frames).
- Compute budget (own estimate): M = 2,000 splats × G = 2×10⁵ samples = 4×10⁸ kernel evaluations per iteration; on the RTX 5060 laptop this needs chunking or neighbour-limited evaluation (each splat only touches samples within ~3σ) to fit in memory; with warm starts (≤ 500 iterations) a 150-frame step should take of order an hour, i.e. overnight batches per lesson. PyTorch on a Blackwell (RTX 50-series) GPU needs a CUDA-12.8-era build — check before committing.

### Gaps
- No published convergence/accuracy study for any of these losses on molecular valence densities; the choice between log-L2 and KL should be decided empirically (fit error metrics in Q5 + visual A/B).
- Hirshfeld-weighted advection of splats is an adaptation of Lander et al.'s grid remapping; its effect on fit stability is untested.

---

## Q4. Signed fields: deformation density and frame-to-frame density change with splats — and why subtracting two splat sets fails under alpha blending

### Takeaway
Deformation density (ρ − ρ_promolecule) and density differences are signed; standard splat renderers only accept non-negative opacity. Do not render "splat set B minus splat set A": alpha compositing is nonlinear in the field (transmittance = e^(−τ)), negative α amplifies instead of attenuates, and the small difference of two large, separately fitted fields is buried in fitting noise. Instead compute the signed field exactly on the grid from PySCF (for frame changes: in the co-moving frame of Lander et al., or relative to a reference frame rather than adjacent frames), split it into Δρ⁺ = max(Δρ,0) and Δρ⁻ = max(−Δρ,0), fit two non-negative splat sets, and render them as two coloured media (or as ± isosurfaces). Signed splats are only correct with purely additive (linear, order-independent) rendering into a float target, which shows the line integral (an "X-ray" projection) and cancels depth information.

### Cited Findings
- 3DGS composites C = Σ_i c_i α_i Π_{j<i}(1 − α_j) over depth-sorted Gaussians, with opacity passed through a sigmoid (∈ [0,1)), α clamped at 0.99 and contributions below 1/255 skipped — [Kerbl et al., ar5iv](https://ar5iv.labs.arxiv.org/html/2308.04079).
- EWA volume splatting starts from the emission–absorption integral I = ∫ c(ξ) g(ξ) e^(−∫₀^ξ g) dξ with extinction g(x) = Σ_k g_k r_k(x), and reaches I = Σ_k c_k g_k q_k Π_{j<k}(1 − g_j q_j) only after assuming non-overlapping kernels along the ray ordered front to back, constant emission per kernel, e^(−x) ≈ 1 − x, and no self-occlusion (q_k = ray integral of kernel k) — [Zwicker et al., EWA Volume Splatting, MERL TR2001-27](https://www.merl.com/publications/TR2001-27) (read from the [PDF](https://shadow.merl.com/publications/docs/TR2001-27.pdf), §3.2, Eqs. 1–5).
- Subtracting densities of reactant/TS/product on a shared grid mostly shows atomic displacement rather than density change at key atoms and bonds; Lander, Satalkar, Yang … Shao (Mol. Phys. 121(9–10), e2113566, 2023, DOI 10.1080/00268976.2022.2113566) remap grid points with Hirshfeld-weighted atomic motion; tested on identity SN2, Claisen, Diels–Alder, [3+2] cycloaddition; plots then show density decreasing at breaking/weakening bonds and increasing at forming/strengthening bonds — [search summary of the NSF PAR / Caltech records](https://authors.library.caltech.edu/records/atmme-72342); [ChemRxiv preprint](https://chemrxiv.org/engage/chemrxiv/article-details/6276cb6b809e3278e78733a6).
- Deformation density = density of the combined system minus densities of isolated fragments, used along IRCs for ethylene + butadiene and Cl⁻ + CH3Cl; main electronic changes concentrate in the TS region — [Żurowska & Michalak, J. Mol. Model. (2025), DOI 10.1007/s00894-024-06239-x, PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11698791/).
- In cryo-EM/CT, image formation is a projection (line integral), and 3DGS's α-blending is a physics mismatch that CryoSplat and R²-Gaussian correct — [CryoSplat](https://arxiv.org/abs/2508.04929); [R²-Gaussian](https://proceedings.neurips.cc/paper_files/paper/2024/hash/4f550cb7b30b59553e50cd08a9dbf068-Abstract.html).
- Weighted sum rendering (order-independent): C = (c_B w_B + Σ_i c_i α_i w(d_i)) / (w_B + Σ_i α_i w(d_i)), implemented with additive hardware blending plus a normalisation subpass — [Hou et al., Sort-free GS, arXiv 2410.18931](https://arxiv.org/html/2410.18931v2).

### Inferences
**Definitions to implement.**
- Valence density ρ_val ≥ 0 (Q3).
- Deformation density Δρ_def = ρ − ρ_pro, ρ_pro = Σ_A ρ_A^free,sph(r − R_A) from spherically averaged neutral atoms in the same basis/method (PySCF's `scf.hf.init_guess_by_atom(mol)` returns a block-diagonal superposition of occupancy-averaged atomic RHF density matrices — a promolecule density matrix in the molecular basis — so Δρ_def = eval_rho(P_SCF − P_atom) on any grid; verified in PySCF source, [hf.py](https://github.com/pyscf/pyscf/blob/master/pyscf/scf/hf.py). Caveat: atomic densities are HF even if the molecule is DFT; for strict consistency compute free-atom densities at the same level.) Note ∫Δρ_def = −q (q = molecular charge): 0 for Diels–Alder, +1 e for [Cl–CH3–Cl]⁻ with neutral pro-atoms.
- Frame change: avoid the Eulerian adjacent-frame difference ρ_{t+1}(x) − ρ_t(x) (dominated by nuclear motion, per Lander et al.); use the co-moving difference ρ_{t+1}(x + u_t(x)) − ρ_t(x) with u_t(x) = Σ_A h_A(x) ΔR_A, and accumulate it relative to a reference (reactant) rather than between adjacent frames, which are only 1/150 of a step apart.

**Why "set B − set A" does not render correctly with alpha blending.**
1. Nonlinearity: the emission–absorption image of a field σ is I = c(1 − e^(−τ)) + I_bg e^(−τ), τ = ∫σ ds; R[σ_B − σ_A] ≠ R[σ_B] − R[σ_A] because τ ↦ 1 − e^(−τ) is concave. Alpha blending is the discrete form of this map, so it cannot represent a subtraction of fields.
2. Negative α: a splat with negative weight gives τ_j < 0, α_j = 1 − e^(−τ_j) < 0 and a transmittance factor (1 − α_j) > 1 — the medium amplifies light behind it; with UNORM targets results clamp to [0,1], with float targets they are order-dependent and unphysical; 3DGS's sigmoid opacity cannot express it at all.
3. Order dependence and non-cancellation: ρ_B and ρ_A overlap almost everywhere (both ~ρ); alpha-composited, each set occludes the other, so the picture shows both large clouds rather than their small difference, and the result flips with the per-pixel sort order (popping).
4. Fit noise dominates the signal: each frame's fit error ε_t enters the difference. With 150 frames, adjacent-frame changes are tiny; e.g. in identity SN2 roughly one electron's worth of charge moves from nucleophile to leaving group over the whole step (by symmetry), i.e. ~0.007 e per frame on average, far below a "1% of 44 e" = 0.44 e per-frame fit tolerance. Own toy result (T3 σ bond stretched R = 1.40 → 1.42 bohr; Eulerian ‖Δρ‖₁ = 0.0172 e; both frames fitted with non-negative splats, then Δρ̂ = ρ̂_B − ρ̂_A compared with the exact Δρ):

| Splats K | per-frame relative L1 error (A / B independent / B warm-started) | frame-A L1 error (e) vs. signal 0.0172 e | ‖Δρ̂ − Δρ‖₁/‖Δρ‖₁, independent fits | same, B warm-started from A (500 it.) |
|---|---|---|---|---|
| 8 | 1.74% / 0.96% / 1.45% | 0.035 (2.0× the signal) | 188% | 75% |
| 16 | 0.75% / 0.57% / 0.69% | 0.015 (0.87× the signal) | 75% | 30% |

Frames that are individually fitted to ≤ 1.7% (K = 8) or < 1% (K = 16) relative L1 still give a difference field that is 30–190% wrong; warm starting helps (errors become correlated and partly cancel) but does not fix it. Hence: fit the exact difference field itself (split into ±), never subtract fitted frames.

5. Even splitting a signed mixture by weight sign is wrong: Σ_{w_j>0} G_j ≠ max(Σ_j G_j, 0) wherever positive and negative splats overlap, so the ± split must be done on the exact field before fitting.

**When can signed splats work?** With order-independent additive emission (blend ONE/ONE into an R16F/RG16F target), the image is the exact line integral Σ_j w_j ∫ G_j ds — linear in the field, so signed weights and set subtraction are mathematically correct; a resolve pass maps the signed value to a diverging colormap. Limitation: positive and negative regions on the same ray cancel and depth ordering is lost (an "X-ray difference projection"). Useful as an optional "projected charge shift" mode, not as the default 3D view.

**Recommended signed-field pipeline.** Exact signed field on the grid (PySCF) → Δρ⁺, Δρ⁻ (disjoint supports separated by the zero surface; equal masses ∫Δρ⁺ = ∫Δρ⁻ = ½‖Δρ‖₁ for frame changes, ∫Δρ⁺ − ∫Δρ⁻ = −q for deformation) → two non-negative splat sets fitted as in Q3 (with temporal warm starts) → render as two media (accumulation blue, depletion red as proposed) or as ± isosurfaces at ±c from the same grid (chemists' standard; Q8). The mass balance Σw⁺ − Σw⁻ is the meaningful closed-form "conservation" check for signed layers.

### Gaps
- No source evaluates splat-based rendering of signed chemical fields; the alternatives above are derived, not benchmarked.
- The magnitude of per-frame co-moving Δρ along GFN2-xTB IRCs (and hence the needed relative fit accuracy) has to be measured on OrgoXR's own reactions.

---

## Q5. The right metrics: fit error, electron count before vs. after normalisation, valence vs. total electrons

### Takeaway
"Count error < 1% on every frame" is a necessary sanity check but a weak quality metric: it is exact by construction if weights are renormalised, it is a signed integral in which errors cancel, it is dominated by core electrons, and it is automatically zero for difference fields. Report instead per-frame L1 error in electrons (which bounds the charge error of every region), errors on the valence density normalised by N_val, isosurface distance at the displayed isovalues, rendered-image error vs. a ray-marched reference, and — most stringent — relative L1 error of the (co-moving) difference field; keep the closed-form count, but report it raw (before normalisation) and compare it with the grid-integrated count to detect "phantom mass".

### Cited Findings
- 3DGS-family scientific work evaluates rendered-image quality (PSNR/SSIM/LPIPS) against references, e.g. VEG reports performance on transfer functions unseen in training; ParticleGS reports PSNR at given compression ratios and criticises compressors that give "no guarantees on downstream visualization fidelity" — [VEG](https://arxiv.org/abs/2504.13339v2); [ParticleGS](https://arxiv.org/abs/2607.22956).
- PySCF density cubes are in e/bohr³ on a default 80³ grid with 3 bohr margin — [PySCF cubegen.py](https://github.com/pyscf/pyscf/blob/master/pyscf/tools/cubegen.py).
- Main electronic changes along the IRC concentrate in the TS region for ethylene + butadiene and Cl⁻ + CH3Cl — [Żurowska & Michalak, PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11698791/).

### Inferences
**Why the count is weak (proofs/examples).**
- Bound: |N̂ − N| = |∫(ρ̂ − ρ)| ≤ ∫|ρ̂ − ρ| = ε_L1. The converse fails: equal-and-opposite errors cancel.
- Own toy results (non-negative fits, 2-electron targets): T1 p-density K = 2: L1 error 10.2%, count error −1.3%; K = 4: L1 4.0%, count −0.27%. T2 π bond K = 4: L1 10.8%, count −0.77% (passes the proposal's < 1% target while visibly wrong); K = 8: L1 4.9%, count +0.25%. T3 σ bond K = 2: L1 12.6%, count −3.3%.
- Phantom mass: T2 K = 32 had L1 0.43% on the grid but closed-form count +2.0% (2.040 vs 2.004 e on the grid) — ~0.04 e sat in splats the samples did not constrain (outside the box or between samples). This is the genuinely useful role of the closed-form integral: compare N̂_closed = Σw_j with N̂_grid = Σ_g ω_g ρ̂(r_g); a gap means unsampled mass.
- After renormalisation (w_j ← w_j·N/N̂) the count error is zero by construction; report the raw N̂ and the scale factor, never only the post-normalisation count.
- Difference fields integrate to zero (frame changes) or −q (deformation), so "count conservation" is trivially satisfied by Δρ and uninformative.
- Reference: the SCF density integrates to N = Tr(PS) analytically; grid integration error of a Becke grid should be checked once (it bounds the measurement floor of all metrics).

**Valence vs. total electrons (own arithmetic).**

| System | Total N | Core electrons | Valence N_val | 1% of total = | as % of valence |
|---|---|---|---|---|---|
| Diels–Alder TS C6H10 | 46 | 12 (6 × C 1s²) | 34 | 0.46 e | 1.4% |
| Identity SN2 [Cl–CH3–Cl]⁻ | 44 | 22 (C 1s² + 2 × Cl [Ne]) | 22 | 0.44 e | 2.0% |
| SN2 OH⁻ + CH3Br (Br all-electron, as in def2 sets where ECPs start at Rb — not re-verified) | 54 | 32 (O, C 1s²; Br [Ar]3d¹⁰) | 22 | 0.54 e | 2.5% |

Core densities are near-spherical and easy to fit, so a total-density count can look excellent while the valence (what students see) is poor. Normalise every metric by N_val and fit/report valence and core separately.

**Recommended metric set (targets are proposals to calibrate in weeks 1–3).**
1. ε₁ = ∫|ρ̂_val − ρ_val| dr / N_val per frame (Becke quadrature); report max over frames. Proposed target ≤ 2% (bounds any region's charge error by 0.02·N_val ≈ 0.4–0.7 e — still coarse, so also use 2–4).
2. Isosurface error at each displayed isovalue: mean and 95th-percentile symmetric surface distance between marching-cubes surfaces of ρ̂ and ρ; proposed ≤ 0.05 Å mean, ≤ 0.2 Å p95.
3. Image error: PSNR/SSIM (optionally LPIPS) of the client splat shader vs. a ray-marched rendering of the exact grid with the same transfer function, 6–12 fixed viewpoints, per frame.
4. Signed-field error: ‖Δρ̂ − Δρ‖₁/‖Δρ‖₁ (co-moving or reference-relative Δρ) and sign agreement weighted by |Δρ|; proposed ≤ 25% and ≥ 90%. This is the metric that decides whether the "change" layer is trustworthy.
5. Temporal: flicker F_t = ‖(ρ̂_{t+1} − ρ̂_t) − (ρ_{t+1} − ρ_t)‖₁ and held-out-frame interpolation error.
6. Counts: raw N̂_closed, N̂_grid, their gap, the renormalisation factor; for signed layers the mass balance Σw⁺ − Σw⁻ vs. −q.
7. Optional chemistry check: Hirshfeld (or Becke) atomic charges from ρ̂ vs. ρ, |Δq_A| ≤ 0.02 e.

### Gaps
- Toy frame-difference numbers (T3, R 1.40 → 1.42 bohr) are in Q4 (point 4): with K = 16 splats per frame the per-frame L1 error is ~0.7% but the fitted difference is 30% (warm start) to 75% (independent) wrong. No literature values exist for splat fits of real molecular densities or their differences.
- No literature threshold links isosurface distance or ε₁ to perceptual adequacy for students; the targets above are engineering proposals.

---

## Q6. Rendering approach and performance on Quest 3 (EWA vs. 3DGS sorted α-blending vs. order-independent additive emission; splat counts; memory; package size; fallbacks)

### Takeaway
For a density cloud, use EWA-consistent physical opacity (optical depth = κ × line integral of the normalized splat), not 3DGS's free opacity. For a single-colour total-density cloud the emission–absorption result c(1 − e^(−Στ_j)) is exactly order-independent, so ordinary premultiplied alpha blending needs no sorting at all; two-colour signed layers need sorting (trivial on CPU at ≤ 10⁴ splats) or an OIT approximation. Splat count is not the bottleneck on Quest 3 (published on-device budgets are ~1.8×10⁵ Gaussians at 72 fps; OrgoXR needs ~10³); fill rate/overdraw of large soft splats is, so render the density layer at reduced resolution and cull low-τ fragments. ≥ 72 fps is realistic with these measures but must be profiled on the device. Per-frame data are tens of KB, so 150 frames fit in a few MB (binary) — far below cube files (~300 MB per field at PySCF's default 80³ float32).

### Cited Findings
**What EWA assumes** — sum-of-kernels extinction, low-albedo emission–absorption, non-overlapping kernel supports along each ray composited front to back, constant emission per kernel, e^(−x) ≈ 1 − x, no self-occlusion; footprint q_k = ray integral of the 3D kernel; antialiasing by an EWA resampling filter (footprint convolved with a screen-space low-pass), assuming roughly constant attenuation over a footprint; perspective handled by a local affine approximation of the projection at each kernel ("ray space") — [Zwicker et al. 2001, MERL TR2001-27 PDF](https://shadow.merl.com/publications/docs/TR2001-27.pdf). Published at IEEE Visualization 2001, pp. 29–36 — [MERL](https://www.merl.com/publications/TR2001-27); DOI 10.1109/VISUAL.2001.964490 ([Crossref record](https://api.crossref.org/works?query.bibliographic=EWA+volume+splatting+Zwicker+Pfister+van+Baar+Gross&rows=4); Crossref's page field "29-538" is a metadata glitch). Journal extension: "EWA Splatting", IEEE TVCG 8(3), 223–238 (2002), DOI 10.1109/TVCG.2002.1021576 — [Harvard VCG](https://vcg.seas.harvard.edu/publications/20020101-ewa-splatting).

**What 3DGS assumes** — Σ' = J W Σ Wᵀ Jᵀ (citing Zwicker 2001), drop third row/column; per-Gaussian learned opacity (sigmoid) times the 2D Gaussian; front-to-back α-blending; 16×16 tiles, one 64-bit key per Gaussian–tile instance (tile ID high bits, depth low 32 bits), one global GPU radix sort; per-tile (not per-pixel) ordering makes blending "approximate in some configurations", approximations becoming negligible "as splats approach the size of individual pixels"; α ≤ 0.99, skip α < 1/255, stop at accumulated opacity 0.9999; 1–5 M Gaussians, ~410–730 MB per trained scene — [Kerbl et al., ar5iv](https://ar5iv.labs.arxiv.org/html/2308.04079).

**Volumetric consistency** — 3DGS has an integration bias for density/tomography (R²-Gaussian) and analytic volumetric transmittance gives more physical α (Talegaonkar et al.); ray-traced volumetric primitives give closed-form transmittance/emission for emissive media (Condor et al.) — [R²-Gaussian](https://proceedings.neurips.cc/paper_files/paper/2024/hash/4f550cb7b30b59553e50cd08a9dbf068-Abstract.html); [Talegaonkar et al.](https://openaccess.thecvf.com/content/CVPR2025/html/Talegaonkar_Volumetrically_Consistent_3D_Gaussian_Rasterization_CVPR_2025_paper.html); [Condor et al.](https://arxiv.org/abs/2405.15425).

**Sorting cost on mobile GPUs** — Snapdragon 8 Gen 3 (Adreno, Vulkan, 1920×1080, ~3–4 M Gaussians): 3DGS sort 7.4–40.3 ms per frame and total 42–678 ms (graphics-pipeline variant); compute-shader variant sort up to 246.65 ms; the sort-free weighted-sum variant averages 1.23× faster (when resources are not exhausted), uses ~63% of the memory, removes popping, with PSNR −0.02 to +0.47 dB vs. 3DGS — [Hou et al., ICLR 2025, arXiv HTML](https://arxiv.org/html/2410.18931v2); [ICLR proceedings](https://proceedings.iclr.cc/paper_files/paper/2025/hash/10e9204f14c4daa08041343455435308-Abstract.html).
- Order-independent transparency alternative: weighted blended OIT needs only classic blending and bounded memory, suited to mobile — [McGuire & Bavoil, JCGT 2(2) 2013](https://www.jcgt.org/published/0002/02/09/paper.pdf).

**Quest 3 numbers** — Snapdragon XR2 Gen 2, 8 GB RAM, 2064 × 2208 per eye, 72/80/90/120 Hz, GPU ≈ 2.5× Quest 2 — [Meta device comparison](https://developers.meta.com/horizon/resources/device-optimization-comparison/); claimed FOV 110° horizontal × 96° vertical — [Meta compare page](https://www.meta.com/gb/quest/compare/); [Road to VR review](https://www.roadtovr.com/meta-quest-3-review-mixed-reality/). Meta: many VR apps are fragment- or fill-rate-bound; aim to shade each pixel close to once — [Meta WebXR performance best practices](https://developers.meta.com/horizon/documentation/web/webxr-perf-bp/).
- SqueezeMe (Meta Reality Labs, 2025; authors include F. Iandola, S. Saito, T. Simon — author order not verified): ~60k Gaussians per avatar, 3 avatars concurrently at 72 fps on Quest 3; the mobile-GPU visualiser handles ~180,000 Gaussians per frame at 72 fps; custom Vulkan pipeline (compute for projection/colour, graphics shaders for rasterisation); "the mobile GPU visualization limits latency" — [arXiv 2412.15171](https://arxiv.org/html/2412.15171v1).
- Community/anecdotal: Unity-VR-Gaussian-Splatting (fork of Aras Pranckevičius' UnityGaussianSplatting) "works on desktop as well as Quest 3", instanced and foveated rendering, lower sort precision and pruning as speed knobs; no fps table — [GitHub](https://github.com/ninjamode/Unity-VR-Gaussian-Splatting). A Meta forum developer reports "extremely poor" standalone performance with a 50k-splat file in Spatial SDK — [Meta forum](https://communityforums.atmeta.com/discussions/Questions_Discussions/issues-with-gaussian-splatting-integration-in-meta-spatial-sdk-v0-9-2-%E2%80%93-standalo/1358674). VRSplat targets ≥ 72 fps at native HMD resolution but its Quest 3 results are PC-tethered (RTX 4090) — [VRSplat, ACM DL, DOI 10.1145/3728311](https://dl.acm.org/doi/full/10.1145/3728311).
- Browser: Spark (World Labs, MIT) renders splats in three.js on desktop, mobile and WebXR via WebGL2; sorts with a bucket sort in a background worker, so order lags ≥ 1 frame — [Spark docs](https://sparkjs.dev/docs/overview/); [system design](https://sparkjs.dev/docs/system-design/).

**Compactness of Gaussian volumes** — 5.6k Gaussians (~224 KB) for a cloud vs. a 1024³ grid (~4 GB) — [Condor et al.](https://arxiv.org/abs/2405.15425); VEG claims up to 3600× compression — [VEG](https://arxiv.org/abs/2504.13339v2).

**Fallbacks** — MOrbVis builds marching-cubes isosurfaces (± lobes as separate meshes) from GPU-evaluated grids; benzene cc-pVTZ density on a 100-point grid takes 115–337 ms on five GPUs incl. an iPhone (A18 Pro) — [MOrbVis, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13294918/). VR volume ray casting must hold native refresh without drops; empty-space skipping/acceleration structures make it feasible on modern (desktop) hardware — [Eurographics HPG paper](https://diglib.eg.org/items/4ba7c057-275e-4652-ae0b-13c52d297e6b/full); a 2023 study notes triangulated volumes with several hundred thousand triangles are inapplicable to untethered VR and that ray marching allows trading fidelity for speed — [SciTePress 2023](https://scitepress.org/publishedPapers/2023/117796/pdf/index.html). I found no published Quest 2/3 standalone ray-marching benchmarks.

### Inferences
**Recommended splat shading (derivation).** Per pixel ray r(t) = o + t·d (|d| = 1) through splat j: with A = dᵀΣ_j⁻¹d, B = dᵀΣ_j⁻¹(o − μ_j), C = (o − μ_j)ᵀΣ_j⁻¹(o − μ_j),
∫ G_j(r(t)) dt = w_j (2π)⁻¹ |Σ_j|^(-1/2) A^(-1/2) exp(−½(C − B²/A)) (exact for every ray; equals the EWA 2D footprint, normalised with |Σ_2D| = |Σ| A, under the affine approximation). Set τ_j = κ·∫G_j dt and α_j = 1 − e^(−τ_j); κ is the user's "density contrast" slider. This makes the image mass-consistent (a splat's visual weight follows its electron count) — unlike 3DGS opacity. Footprint truncation matters for mass consistency: a 2D Gaussian footprint cut at the 3σ ellipse keeps 1 − e^(−9/2) ≈ 98.9% of its projected mass (a 3D Gaussian keeps only ≈ 97.1% inside its 3σ ellipsoid), so prefer an adaptive cut where τ_j falls below ~1/255.

**Monochrome total density needs no sort (exact).** For emission ∝ extinction with one colour c, the volume-rendering integral gives I = c(1 − e^(−τ_tot)) + I_bg e^(−τ_tot), τ_tot = Σ_j τ_j. Premultiplied "over" blending (src = (cα_j, α_j), blend ONE / ONE_MINUS_SRC_ALPHA on colour and alpha) yields exactly c(1 − Π(1 − α_j)) + I_bg Π(1 − α_j) = the same expression in any order, because the product of transmittances commutes. The EWA non-overlap assumption is also unnecessary here: extinction is linear in the splats, so τ_tot is exact for any overlap. Output alpha = 1 − Π(1 − α_j) is then the correct coverage if the passthrough layer is composited under the eye buffer by its alpha (check Meta's passthrough compositing docs; not verified here). Depth cueing (colour varying with depth), lighting or colour-coding by a second scalar break this and reintroduce order dependence.

**Two-colour (signed ±) layers.** Options: (i) CPU sort of ≤ 10⁴ splat centres per frame (center-eye, in a Burst/Job thread; ~sub-millisecond for 10⁴ keys — own estimate) then front-to-back premultiplied blending; popping is possible because OrgoXR's splats are large relative to pixels (the regime where 3DGS says its ordering approximation is not negligible); (ii) weighted-sum/WBOIT approximations (no sort, no popping, approximate); (iii) accumulate τ⁺ and τ⁻ additively in an RG16F target and resolve C = (c⁺τ⁺ + c⁻τ⁻)/(τ⁺ + τ⁻)·(1 − e^(−(τ⁺+τ⁻))) — exact when both media are uniformly mixed along the ray, wrong-depth-order otherwise; (iv) show ± isosurfaces instead (chemists' convention, Q8).

**Which model suits an emission/absorption density cloud?** EWA's physically derived α (with the exact per-ray integral) — yes; 3DGS's learned opacity — no (it is a view-synthesis surface model, and its sorting approximations are only negligible for pixel-sized splats); pure additive emission — correct for signed/projection views and cheapest, but no occlusion, so 3D structure reads poorly. For OrgoXR: monochrome emission–absorption for total/valence density; two-medium or isosurface rendering for signed layers; additive projection as an optional mode.

**Splat counts (estimates).** Toy fits reach ~1–5% relative L1 per 2-electron feature with 8–16 splats (π bond 4.9% at 8, 1.4% at 16, 0.43% at 32; Slater σ bond 3.6% at 8, 1.0% at 16, 0.70% at 32; single p-density 0.1% at 8), with no densification and single random restarts, so these are upper bounds on the splats needed for the toy shapes and lower bounds for real molecules (overlapping bonds, cusps on fine grids, diffuse lone pairs). A C6H10 valence density has 17 valence electron pairs; at 8–32 splats per LMO that is ~150–550 splats, plus 1–2 per heavy-atom core; 30-atom molecules with heteroatom lone pairs: ~500–2,000. Budget 3,000 per field per frame as a cap. Even 10k splats is ~20× below SqueezeMe's on-device 180k budget.

**Overdraw estimate (own back-of-envelope; must be profiled).** A ~25 cm molecule at ~50 cm subtends ~28°; with ~110° horizontal FOV it covers ~6–10% of each 2064×2208 eye buffer ≈ 0.3–0.45 Mpx/eye. If ~30 soft splats overlap per covered pixel (3σ cut-off), that is ~18–27 M blended fragments per stereo frame ≈ 1.3–1.9 G fragments/s at 72 Hz with an exp() each — risky on a mobile GPU next to passthrough (a rectilinear eye buffer gives a central object slightly fewer pixels than its angular share, so this is an upper-end estimate). Mitigations: render the density layer to a ½×½ (or ⅓) resolution offscreen target and upsample (the field is smooth); clip each quad where τ_j < 1/255 (adaptive radius from w_j and κ, not a fixed 3σ); merge tiny splats; fixed foveated rendering; GPU instancing of quads (one draw call). With ½-resolution the estimate drops 4× to ~0.3–0.5 G fragments/s, which is a plausible 72-fps budget. Profile with the device's GPU metrics before committing to ≥ 72 fps in the proposal.

**Per-frame memory and package size (own arithmetic).**

| Representation (per field, per frame) | Size | 150 frames |
|---|---|---|
| Splat, fp16-packed (μ 6 B + log-scales 6 B + quaternion 8 B + w 2 B + label 2 B = 24 B) × 2,000 | 48 KB | 7.2 MB |
| Splat, fp32 (μ 12 + Σ 24 + w 4 + label 4 = 44 B) × 2,000 | 88 KB | 13.2 MB |
| Same splats as JSON text (~3× fp32 binary) | ~260 KB | ~40 MB |
| Cube grid 80³ float32 (PySCF default) | 2.05 MB | 307 MB |
| 3D texture 96³ R16F (ray-marching fallback) | 1.77 MB | 265 MB |
| Isosurface mesh, ~20k triangles (indexed, fp16 positions+normals) | ~0.3–0.5 MB | 45–75 MB per isovalue |

With all layers per elementary step — valence (≤ 2,000 splats) plus four signed half-fields (deformation ±, change ±; ≤ 1,000 splats each), i.e. ≤ 6,000 splats per frame: ≤ 40 MB raw fp32 binary or ≤ 22 MB fp16 for 150 frames, and ~4–13 MB if only every 3rd–5th frame is stored and the client interpolates (validated by held-out frames), before zstd/gzip. Store splat arrays as binary buffers referenced from (or base64-embedded in) the JSON lesson package rather than as JSON number arrays.

**Fallbacks.** (1) Precomputed marching-cubes isosurfaces from the PySCF grids (keep this as the robust baseline; topology changes between frames, so switch or cross-fade frames instead of morphing); transparent isosurfaces still need back-to-front order but only a few layers. (2) 3D-texture ray marching (one R16F volume per displayed frame, streamed; 32–64 steps at reduced resolution with empty-space skipping) — no Quest benchmarks found, and it needs either all frames resident (~265 MB per field) or streaming. (3) Hybrid: splat cloud for the total valence density, isosurfaces for deformation/change.

**Consequence of the toy frame-difference result for rendering (Q4, point 4).** Because subtracting fitted frames is 30–190% wrong even at < 1% per-frame error, the client must never compute "change" by rendering frame t+1 splats against frame t splats; it should load dedicated Δρ⁺/Δρ⁻ splat sets (or ± isosurfaces) precomputed from the exact field.

### Gaps
- No measured Quest 3 numbers for soft, large, overlapping density splats (fill-rate-bound regime); the 180k figure (SqueezeMe) and "≈400k" community claims are for small, mostly opaque splats and may not transfer.
- The Adreno GPU model/clock in XR2 Gen 2 and Quest 3's default eye-buffer resolution were not confirmed from Meta sources in this session.
- 3D ASTC/BC texture compression support on Quest for the ray-marching fallback was not checked.

---

## Q7. Temporal coherence: which dynamic/4D Gaussian-splatting techniques fit a 150-frame IRC with smooth interpolation?

### Takeaway
The best match is the "persistent Gaussians, per-timestep optimisation initialised from the previous step, with rigidity regularisers" design of Dynamic 3D Gaussians, combined with SC-GS's idea of sparse control points (here: atoms with known motion) and 3DGStream's on-the-fly per-frame updates with occasional spawning. Canonical-space + neural deformation fields (4DGS/HexPlane) are unnecessary because the target field is known exactly in 3D on every frame, and an MLP would have to run on the headset.

### Cited Findings
- Dynamic 3D Gaussians (Luiten, Kopanas, Leibe & Ramanan, 3DV 2024): Gaussians move/rotate over time while colour, opacity and size stay fixed; local-rigidity regularisation lets each Gaussian track the same physical region; dense 6-DOF tracking emerges without correspondence input — [arXiv 2308.09713](https://arxiv.org/abs/2308.09713).
- 3DGStream (Sun et al., CVPR 2024, pp. 20675–20685): per-frame training via a compact Neural Transformation Cache for translations/rotations plus adaptive spawning of new Gaussians; per-frame reconstruction within 12 s; 200 fps rendering — [CVF open access](https://openaccess.thecvf.com/content/CVPR2024/html/Sun_3DGStream_On-the-Fly_Training_of_3D_Gaussians_for_Efficient_Streaming_of_CVPR_2024_paper.html).
- 4D Gaussian Splatting (Wu et al., CVPR 2024, pp. 20310–20320, DOI 10.1109/CVPR52733.2024.01920): canonical 3D Gaussians + HexPlane-inspired 4D neural voxels + small MLP predicting per-Gaussian deformation; 82 fps at 800×800 on an RTX 3090 — [CVF open access](https://openaccess.thecvf.com/content/CVPR2024/html/Wu_4D_Gaussian_Splatting_for_Real-Time_Dynamic_Scene_Rendering_CVPR_2024_paper.html).
- SC-GS (Huang et al., CVPR 2024, pp. 4220–4230): sparse control points with 6-DoF transforms and interpolation weights drive dense Gaussians; control-point positions/number adapted during training; ARAP loss for local rigidity — [CVF open access](https://openaccess.thecvf.com/content/CVPR2024/html/Huang_SC-GS_Sparse-Controlled_Gaussian_Splatting_for_Editable_Dynamic_Scenes_CVPR_2024_paper.html).
- Sort-free weighted-sum rendering eliminates popping caused by sorting changes — [Hou et al.](https://arxiv.org/html/2410.18931v2).
- Further dynamic-GS methods often cited (Deformable 3D Gaussians, Yang et al. CVPR 2024; Spacetime Gaussians, Li et al. CVPR 2024; real-time 4D GS with time as a 4th Gaussian dimension, Yang et al. ICLR 2024; Gaussian-Flow, Lin et al. CVPR 2024) — not verified in this session.

### Inferences
- Mapping: IRC frame ↔ video time step; atoms ↔ SC-GS control points with exactly known trajectories; Hirshfeld weights ↔ SC-GS interpolation weights; Dynamic-3DG per-step warm start + rigidity ↔ Q3's warm start + temporal regulariser. Unlike video GS, OrgoXR has no inverse-rendering ambiguity, so per-frame field fits converge in a few hundred iterations.
- Keep splat identity fixed for the whole elementary step (fixed M; dormant splats with w ≈ 0 instead of add/delete); this gives the correspondence needed for linear interpolation and removes popping from topology changes.
- Store per-splat trajectories compactly: every k-th frame + linear/Catmull–Rom interpolation, or a cubic B-spline per parameter with ~20–30 control points across 150 frames; both are cheap to evaluate in a vertex shader.
- Interpolated intermediate states are morphs, not physics; validate against true intermediate frames (held-out) and show the true frames when the scrubber stops.

### Gaps
- No dynamic-GS paper addresses scalar-field (density) sequences with known control-point motion; the adaptation is untested.

---

## Q8. How chemists and chemistry educators visualize deformation density and density changes along reaction paths (benchmark for visual design)

### Takeaway
The community standard is two-colour isosurfaces of signed fields at a fixed ±isovalue (or 2D contour maps), orbitals as isosurfaces enclosing ~80% of their density (IboView), and — for reaction paths — localized-orbital (IBO) changes along the IRC, which reproduce curly arrows. Lander et al. (2023) showed that naive same-grid density subtraction along a path mostly shows nuclear displacement and proposed a Hirshfeld-weighted remapping, tested exactly on identity SN2 and Diels–Alder — OrgoXR's two target reactions. The splat layer should be benchmarked against these displays, not replace them.

### Cited Findings
- Curly-arrow bond rearrangements are observed in ab initio calculations as IBO transformations along the reaction coordinate; Knizia & Klein, Angew. Chem. Int. Ed. 54(18), 5518–5522 (2015), DOI 10.1002/anie.201410637; IboView is free at iboview.org — [PubMed](https://pubmed.ncbi.nlm.nih.gov/25737294); [Wikipedia: IBOs](https://en.wikipedia.org/wiki/Intrinsic_bond_orbitals).
- IboView derives isovalues so that surfaces enclose 80% of the electron's density (user-adjustable) — [Knizia, molpro-user list 2017](https://www.molpro.net/pipermail/molpro-user/2017-February/006889.html); IboView's 80% default is also used in other visualisation work — [arXiv 1902.01284](https://arxiv.org/pdf/1902.01284).
- Lander et al. 2023 (Mol. Phys. 121, e2113566): remapped electron-density-change plots; density falls at breaking/weakening bonds and rises at forming/strengthening bonds; tested on identity SN2, Claisen, Diels–Alder, [3+2] cycloaddition, pericosine A, Cu-triflate N2O fragmentation — [Caltech record](https://authors.library.caltech.edu/records/atmme-72342).
- Żurowska & Michalak: deformation density and ΔMEP along IRCs of ethylene + butadiene, Cl⁻ + CH3Cl, water-assisted HCN/CNH, CO + HF; changes concentrate in the TS region; ΔMEP agrees with deformation density for neutral reactions and highlights charge transfer otherwise (ADF calculations) — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11698791/).
- Isovalue/colour examples: deformation density maps with increased density in blue at ±0.03 e·au⁻³ — [PMC figure](https://pmc.ncbi.nlm.nih.gov/articles/PMC11215749/figure/fig4); static deformation density in crystallography with contrasting ± isosurfaces, e.g. ±0.05 e·Å⁻³ — [IUCrJ figure](https://journals.iucr.org/m/issues/2025/03/00/me6323/me6323fig1.html); "chemical deformation density" against an oriented promolecule (Schwarz, Mensching, Ruedenberg et al.) for consistent bond and lone-pair deformations — [summary source](https://spf.pt/magazines/Portugaliae_Phy/510/article/2127/pdf).
- Orbital viewers (Molden etc.) render isosurfaces at a user-set contour value from cube files — [Molden page](https://www.cup.uni-muenchen.de/ch/compchem/pop/orb_MOLDEN.html); MOrbVis colours ± lobes as separate meshes — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13294918/).
- A EuroVis state-of-the-art report covers visual analysis of electronic densities and transitions in molecules — [Eurographics DL](https://diglib.eg.org/items/22a3741d-3b80-40c3-9b3c-5f193aaf2429/full) (contents not read).

### Inferences
- Visual design benchmark for OrgoXR: (1) a "surface" mode with ± isosurfaces at fixed isovalues (state them in the UI, e.g. ±0.002–0.005 a.u. for frame-change, ±0.01–0.03 a.u. for deformation — to tune), red/blue with a legend; (2) the splat "cloud" mode for total/valence density; (3) an IBO mode (bonds and lone pairs as labelled splat groups whose motion reproduces the curly arrows — the most pedagogically aligned with OrgoXR's arrow layer).
- Use the co-moving (Lander-type) difference for "change between frames", otherwise students will mainly see atoms moving. Fixed isovalues across frames are necessary for comparability; percent-enclosed isovalues (IboView) suit single orbitals, not signed difference fields.
- Colour: red/blue (or orange/blue) diverging pairs are distinguishable under common red–green colour-vision deficiencies; always pair colour with a legend and, ideally, shape cues (solid vs. mesh surface).

### Gaps
- No chemistry-education study comparing splat clouds vs. isosurfaces for learning was found; this is a possible evaluation contribution of OrgoXR.
- Exact isovalues used by Lander et al. and Żurowska & Michalak were not extracted.

---

## Q9. Reference verification (proposal reference [14]) and annotated source list

### Takeaway
Reference [14] is correct in authors, title, journal, volume, issue and year, but incomplete: it lacks the article number, page range and DOI 10.1145/3592433 (minor error). Crossref gives pages 1–14 and online publication 26 Jul 2023; the ACM article number (commonly cited as 139) could not be confirmed in this session.

### Cited Findings
- Crossref: "3D Gaussian Splatting for Real-Time Radiance Field Rendering", Bernhard Kerbl, Georgios Kopanas, Thomas Leimkuehler, George Drettakis; ACM Transactions on Graphics 42(4), pages 1–14; online 2023-07-26, print 2023-08; DOI 10.1145/3592433; no article-number field — [Crossref API](https://api.crossref.org/works/10.1145/3592433).
- arXiv preprint 2308.04079 (8 Aug 2023); ≥ 30 fps 1080p real-time novel-view synthesis — [Hugging Face/arXiv mirror](https://huggingface.co/papers/2308.04079); [arXiv HTML](https://ar5iv.labs.arxiv.org/html/2308.04079).
- The project BibTeX lists volume 42, number 4, month July, year 2023 (no article number); one indexing source shows "Article 1 (August 2023), 14 pages", likely the ACM-template placeholder of the preprint — [search result summary incl. arXiv PDF](https://arxiv.org/pdf/2308.04079). The ACM DL page (dl.acm.org/doi/10.1145/3592433) returned HTTP 403 to automated access.

**Verification table**

| Ref. | As written | Status | Corrected citation (IEEE style) | DOI |
|---|---|---|---|---|
| [14] | B. Kerbl, G. Kopanas, T. Leimkühler, and G. Drettakis, "3D Gaussian splatting for real-time radiance field rendering," ACM Trans. Graph., vol. 42, no. 4, 2023. | Minor error (incomplete: no article no./pages/month/DOI; all given fields correct) | B. Kerbl, G. Kopanas, T. Leimkühler, and G. Drettakis, "3D Gaussian splatting for real-time radiance field rendering," *ACM Trans. Graph.*, vol. 42, no. 4, Art. no. 139 [article no. unverified — confirm on ACM DL], pp. 1–14, Jul. 2023, doi: 10.1145/3592433. | 10.1145/3592433 |

**Annotated list of further sources recommended for the proposal (verification status from this session)**

| Source | Use in OrgoXR | Status | DOI / ID |
|---|---|---|---|
| Zwicker, Pfister, van Baar, Gross, "EWA volume splatting," Proc. IEEE Visualization 2001, pp. 29–36 | physical splat projection, assumptions | verified (MERL TR text; Crossref DOI) | 10.1109/VISUAL.2001.964490 |
| Grant & Pickup, "A Gaussian description of molecular shape," J. Phys. Chem. 99(11), 3503–3510, 1995 | prior Gaussian molecular representation | verified (Crossref) | 10.1021/j100011a016 |
| Kawabata, "Multiple subunit fitting … Gaussian mixture model," Biophys. J. 95(10), 4643–4658, 2008 | EM on density-weighted voxels | verified (PMC) | 10.1529/biophysj.108.137125 |
| Kawabata, "Gaussian-input Gaussian mixture model for representing density maps and atomic models," J. Struct. Biol. 203(1), 1–16, 2018 | gmconvert | verified (Crossref) | 10.1016/j.jsb.2018.03.002 |
| McMurchie & Davidson, J. Comput. Phys. 26(2), 218–231, 1978 | Hermite expansion of Gaussian products | verified (Crossref) | 10.1016/0021-9991(78)90092-X |
| Dunlap, Connolly & Sabin, "On some approximations in applications of Xα theory," J. Chem. Phys. 71(8), 3396–3402, 1979; Whitten, "Coulombic potential energy integrals and approximations," J. Chem. Phys. 58(10), 4496–4501, 1973 | density fitting / Coulomb-metric precedent | verified (Crossref) | 10.1063/1.438728; 10.1063/1.1679012 |
| Benda, Cancès, Ehrlacher & Stamm, J. Chem. Phys. 156, 164107, 2022 | KL/ISA non-negative fitting theory | verified (HAL/arXiv) | DOI not checked |
| Tehrani et al. (BFit), J. Comput. Chem. 44(25), 1998–2015, 2023 | non-negative Gaussian fitting software | as cited by package maintainers | 10.1002/jcc.27170 |
| Luiten et al., "Dynamic 3D Gaussians," 3DV 2024 | persistent splats, warm starts | verified (arXiv) | arXiv:2308.09713 |
| Sun et al., "3DGStream," CVPR 2024, pp. 20675–20685 | per-frame streaming updates | verified (CVF) | — |
| Wu et al., "4D Gaussian splatting …," CVPR 2024, pp. 20310–20320 | canonical + deformation (not recommended) | verified (CVF, DOI via mlanthology) | 10.1109/CVPR52733.2024.01920 |
| Huang et al., "SC-GS," CVPR 2024, pp. 4220–4230 | control points (atoms) | verified (CVF) | — |
| Hou et al., "Sort-free Gaussian splatting via weighted sum rendering," ICLR 2025 | mobile sort cost, OIT | verified (ICLR/arXiv) | arXiv:2410.18931 |
| Talegaonkar et al., CVPR 2025, pp. 10953–10963 | analytic volumetric α | verified (CVF) | — |
| Zha et al., "R²-Gaussian," NeurIPS 2024 | Gaussians as density, integration bias | verified (NeurIPS) | arXiv:2405.20693 |
| Condor et al., "Don't splat your Gaussians," ACM TOG 2025 | emissive media, compactness | verified (arXiv/OpenAlex) | 10.1145/3711853 |
| Tang, Yao & Wang, "iVR-GS," IEEE TVCG 31(6), 2025 | 3DGS for volume visualisation | verified (arXiv/NSF PAR) | arXiv:2504.17954 |
| Dyken et al., "Volume encoding Gaussians (VEG)," arXiv 2504.13339 (TVCG/PacificVis 2026 per mirror) | scalar-valued Gaussians, TF-agnostic | verified (arXiv); venue per mirror only | arXiv:2504.13339 |
| "SqueezeMe: Efficient Gaussian Avatars for VR" (Meta Reality Labs), 2025 | on-device Quest 3 GS budget | verified (arXiv HTML); author order unverified | arXiv:2412.15171 |
| Lander et al., "Visualization of electron density changes along chemical reaction pathways," Mol. Phys. 121(9–10), e2113566, 2023 | co-moving density change; SN2 & Diels–Alder | verified (Caltech record via search) | 10.1080/00268976.2022.2113566 |
| Żurowska & Michalak, J. Mol. Model., 2025 | deformation density along IRC (same reactions) | verified (PMC) | 10.1007/s00894-024-06239-x |
| Knizia & Klein, Angew. Chem. Int. Ed. 54(18), 5518–5522, 2015 | IBOs ↔ curly arrows | verified (PubMed) | 10.1002/anie.201410637 |
| Knizia, "Intrinsic atomic orbitals: an unbiased bridge between quantum theory and chemical concepts," J. Chem. Theory Comput. 9(11), 4834–4843, 2013 | IAO/IBO localisation used by `pyscf.lo.ibo` (LMO-based splat initialisation) | verified (Crossref) | 10.1021/ct400687b |
| McGuire & Bavoil, "Weighted blended order-independent transparency," JCGT 2(2), 122–141, 2013 | OIT fallback | verified (JCGT) | — |
| Runnalls, IEEE TAES 43(3), 989–999, 2007 | mixture reduction for pruning/merging | verified (Crossref) | 10.1109/TAES.2007.4383588 |
| Ito et al., "MOrbVis," ACS Omega 11(24), 36291–36301, 2026 | browser MO/density baseline (marching cubes) | verified (PMC) | 10.1021/acsomega.6c04162 |

### Inferences
- Add the DOI and article number to [14] and add EWA (Zwicker 2001) as the origin of the projection that 3DGS uses — the density layer relies on EWA's physically based splatting, not on 3DGS's radiance-field opacity.
- The proposal's sentence "because a product of two Gaussian functions is again a Gaussian, the density can be initialized analytically" should be rewritten (e.g. "the density is a finite sum of products of Gaussian-type functions, each a polynomial times a Gaussian (McMurchie–Davidson); we initialise non-negative anisotropic splats from localized-orbital moments and refine them by fitting").
- The success criterion "count error below 1% on every frame" should be replaced (or complemented) by valence-normalised L1 error, isosurface distance, difference-field error and the closed-form vs. grid count gap (Q5).

### Gaps
- The ACM article number for [14] (cited elsewhere as 139) and the DOI of Benda et al. 2022 were not confirmed in this session (ACM DL blocked automated access; Crossref has no article-number field).
