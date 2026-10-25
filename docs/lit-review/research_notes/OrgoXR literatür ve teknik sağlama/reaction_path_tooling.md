# Automated organic reaction paths with GFN2-xTB and open-source TS/IRC tooling: feasibility notes for the OrgoXR "mechanism compiler" (status checked 25 Oct 2026)

Conventions used in these notes:
- **Verified** means I read it in a primary source during this session (GitHub API, PyPI, anaconda.org, official docs, source code, Crossref, arXiv HTML). Each claim carries an inline link.
- **(snippet)** means the number or quote came from a search-engine extract of the page. I could not open the full text, so treat it as lower confidence.
- **Inference** means my own reasoning, kept in the "Inferences" subsections.
- All dates are UTC. Tool status is as of 25 Oct 2026. Older information is labelled with its date.
- I did not see the proposal text itself, so the "claims to correct" in section 11 are based on the project context in the assignment brief.

---

## 1. Annotated sources (citation/DOI or official URL, summary, relevance)

### Takeaway
The sources that matter most for the decision are the tools' own code and docs: autodE `methods.py`/`config.py`, the pysisyphus README and docs, the xtb docs and the tblite API docs. They settle what each tool can and cannot do with xTB alone. Four benchmark studies put numbers on GFN2-xTB transition-state (TS) and barrier quality: Transition1x CI-NEB, cyclization cascades, MOBH35 and RMSD-PP. I found no benchmark specific to SN2 with halides, carbocations, bromonium ions or boranes.

### Cited Findings

**A. Method and software papers (metadata verified via Crossref)**
- **GFN2-xTB.** C. Bannwarth, S. Ehlert, S. Grimme, "GFN2-xTB—An Accurate and Broadly Parametrized Self-Consistent Tight-Binding Quantum Chemical Method with Multipole Electrostatics and Density-Dependent Dispersion Contributions," *J. Chem. Theory Comput.* 15(3), 1652–1671 (2019), DOI 10.1021/acs.jctc.8b01176 — [Crossref](https://api.crossref.org/works?filter=doi:10.1021/acs.jctc.8b01176,doi:10.1002/anie.202011941,doi:10.1002/qua.26390,doi:10.1063/5.0006074).
  - Defines the Hamiltonian. The authors report lower errors than other semiempirical methods for "off-target" properties such as barrier heights, and say the method needs no classical halogen- or hydrogen-bond corrections — [ChemRxiv preprint](https://chemrxiv.org/doi/pdf/10.26434/chemrxiv.7246238.v2) (snippet).
  - Relevance: the core method, and proposal ref. [10].
- **xTB review.** C. Bannwarth et al., "Extended tight-binding quantum chemistry methods," *WIREs Comput. Mol. Sci.* 11(2), e1493 (Crossref "issued" 2020), DOI 10.1002/wcms.1493 — [Crossref](https://api.crossref.org/works?filter=doi:10.7717/peerj-pchem.15,doi:10.1021/acs.jctc.9b01266,doi:10.1002/wcms.1493,doi:10.1021/acs.jctc.1c00471,doi:10.1021/acs.jctc.2c00395,doi:10.1021/acs.jcim.8b00324,doi:10.1063/1.4952956,doi:10.1021/acs.jctc.2c00239).
  - The review describes accuracy as "acceptable to good" for non-covalent interactions and barrier heights — [Wiley](https://wires.onlinelibrary.wiley.com/doi/10.1002/wcms.1493) (snippet).
  - Relevance: a citable statement of scope and limits.
- **ALPB.** S. Ehlert, M. Stahn, S. Spicher et al., "Robust and Efficient Implicit Solvation Model for Fast Semiempirical Methods," *J. Chem. Theory Comput.* 17(7), 4250–4261 (2021), DOI 10.1021/acs.jctc.1c00471 — [Crossref](https://api.crossref.org/works?filter=doi:10.7717/peerj-pchem.15,doi:10.1021/acs.jctc.9b01266,doi:10.1002/wcms.1493,doi:10.1021/acs.jctc.1c00471,doi:10.1021/acs.jctc.2c00395,doi:10.1021/acs.jcim.8b00324,doi:10.1063/1.4952956,doi:10.1021/acs.jctc.2c00239).
  - The ALPB/GBSA implicit-solvent paper. Relevance: cite it for "implicit solvent".
- **RMSD-biased metadynamics.** S. Grimme, "Exploration of Chemical Compound, Conformer, and Reaction Space with Meta-Dynamics Simulations Based on Tight-Binding Quantum Chemical Calculations," *J. Chem. Theory Comput.* 15(5), 2847–2862 (2019), DOI 10.1021/acs.jctc.9b00143 — [Crossref](https://api.crossref.org/works?filter=doi:10.1039/d4ra00066h,doi:10.1039/d5sc05616k,doi:10.1021/jp004192w,doi:10.1002/anie.196400011,doi:10.1021/acs.jctc.9b00143).
  - The RMSD-bias metadynamics paper behind CREST. Linking it to the `xtb --path` RMSD push/pull bias is my inference.
- **autodE.** T. A. Young, J. J. Silcock, A. J. Sterling, F. Duarte, "autodE: Automated Calculation of Reaction Energy Profiles— Application to Organic and Organometallic Reactions," *Angew. Chem. Int. Ed.* 60(8), 4266–4274 (2021), DOI 10.1002/anie.202011941 — [Crossref](https://api.crossref.org/works?filter=doi:10.1021/acs.jctc.8b01176,doi:10.1002/anie.202011941,doi:10.1002/qua.26390,doi:10.1063/5.0006074). Proposal ref. [11].
- **pysisyphus.** J. Steinmetzer, S. Kupfer, S. Gräfe, "pysisyphus: Exploring potential energy surfaces in ground and excited states," *Int. J. Quantum Chem.* 121(3), e26390 (2021), DOI 10.1002/qua.26390 — [Crossref](https://api.crossref.org/works?filter=doi:10.1021/acs.jctc.8b01176,doi:10.1002/anie.202011941,doi:10.1002/qua.26390,doi:10.1063/5.0006074). Proposal ref. [12].
- **Sella.** E. D. Hermes, K. Sargsyan, H. N. Najm, J. Zádor, "Sella, an Open-Source Automation-Friendly Molecular Saddle Point Optimizer," *J. Chem. Theory Comput.* 18(11), 6974–6988 (2022), DOI 10.1021/acs.jctc.2c00395 — [Crossref](https://api.crossref.org/works?filter=doi:10.7717/peerj-pchem.15,doi:10.1021/acs.jctc.9b01266,doi:10.1002/wcms.1493,doi:10.1021/acs.jctc.1c00471,doi:10.1021/acs.jctc.2c00395,doi:10.1021/acs.jcim.8b00324,doi:10.1063/1.4952956,doi:10.1021/acs.jctc.2c00239); [Sella README](https://github.com/zadorlab/sella).
- **geomeTRIC.** L.-P. Wang, C. Song, "Geometry optimization made simple with translation and rotation coordinates," *J. Chem. Phys.* 144(21), 214108 (2016), DOI 10.1063/1.4952956 — [Crossref](https://api.crossref.org/works?filter=doi:10.7717/peerj-pchem.15,doi:10.1021/acs.jctc.9b01266,doi:10.1002/wcms.1493,doi:10.1021/acs.jctc.1c00471,doi:10.1021/acs.jctc.2c00395,doi:10.1021/acs.jcim.8b00324,doi:10.1063/1.4952956,doi:10.1021/acs.jctc.2c00239).
- **CREST 3.** P. Pracht, S. Grimme, C. Bannwarth et al., "CREST—A program for the exploration of low-energy molecular chemical space," *J. Chem. Phys.* 160(11), 114110 (2024), DOI 10.1063/5.0197592 — [Crossref](https://api.crossref.org/works?filter=doi:10.1063/5.0197592,doi:10.1186/s13321-014-0037-3).
- **CREST QCG.** S. Spicher, C. Plett, P. Pracht et al., "Automated Molecular Cluster Growing for Explicit Solvation by Efficient Force Field and Tight Binding Methods," *J. Chem. Theory Comput.* 18(5), 3174–3189 (2022), DOI 10.1021/acs.jctc.2c00239 — [Crossref](https://api.crossref.org/works?filter=doi:10.7717/peerj-pchem.15,doi:10.1021/acs.jctc.9b01266,doi:10.1002/wcms.1493,doi:10.1021/acs.jctc.1c00471,doi:10.1021/acs.jctc.2c00395,doi:10.1021/acs.jcim.8b00324,doi:10.1063/1.4952956,doi:10.1021/acs.jctc.2c00239).
  - Automated explicit microsolvation. Relevance: SN1 and proton-transfer steps (section 9).
- **PySCF.** Q. Sun et al., "Recent developments in the PySCF program package," *J. Chem. Phys.* 153(2), 024109 (2020), DOI 10.1063/5.0006074 — [Crossref](https://api.crossref.org/works?filter=doi:10.1021/acs.jctc.8b01176,doi:10.1002/anie.202011941,doi:10.1002/qua.26390,doi:10.1063/5.0006074). Proposal ref. [16].
- **CIP algorithm.** R. M. Hanson, S. Musacchio, J. W. Mayfield et al., "Algorithmic Analysis of Cahn–Ingold–Prelog Rules of Stereochemistry: Proposals for Revised Rules and a Guide for Machine Implementation," *J. Chem. Inf. Model.* 58(9), 1755–1765 (2018), DOI 10.1021/acs.jcim.8b00324 — [Crossref](https://api.crossref.org/works?filter=doi:10.7717/peerj-pchem.15,doi:10.1021/acs.jctc.9b01266,doi:10.1002/wcms.1493,doi:10.1021/acs.jctc.1c00471,doi:10.1021/acs.jctc.2c00395,doi:10.1021/acs.jcim.8b00324,doi:10.1063/1.4952956,doi:10.1021/acs.jctc.2c00239).
  - The algorithm behind RDKit's rdCIPLabeler — [RDKit docs](https://www.rdkit.org/docs/source/rdkit.Chem.rdCIPLabeler.html).
- **RDKit MMFF.** P. Tosco, N. Stiefl, G. Landrum, "Bringing the MMFF force field to the RDKit: implementation and validation," *J. Cheminform.* 6, 37 (2014), DOI 10.1186/s13321-014-0037-3 — [Crossref](https://api.crossref.org/works?filter=doi:10.1063/5.0197592,doi:10.1186/s13321-014-0037-3).
  - Relevance: the ETKDG+MMFF step.
- **g-xTB.** "g-xTB: A General-Purpose Extended Tight-Binding Electronic Structure Method For the Elements H to Lr (Z=1–103)," ChemRxiv preprint (June 2025; author list not re-verified) — [ChemRxiv](https://chemrxiv.org/engage/chemrxiv/article-details/685434533ba0887c335fc974).
  - The preprint reports consistently better results than GFN2-xTB on about 32k relative energies including barriers, often halving the MAE, and a GMTKN55 WTMAD-2 of 9.3 kcal/mol (snippet).
  - Relevance: a possible drop-in upgrade or cross-check (sections 5 and 10).

**B. Benchmark and accuracy studies**
- **RMSD-PP paths.** M. H. Rasmussen, J. H. Jensen, "Fast and automatic estimation of transition state structures using tight binding quantum chemical calculations," *PeerJ Phys. Chem.* 2, e15 (2020), DOI 10.7717/peerj-pchem.15 — [PeerJ](https://peerj.com/articles/pchem-15/).
  - GFN2-xTB RMSD-PP paths, i.e. xtb's push/pull path method. Barrier MAE versus DFT was 14.9–19.2 kcal/mol overall and about 5.3 kcal/mol for reactions with DFT barriers below 30 kcal/mol (snippet; the page returned HTTP 403 to my fetch).
  - Relevance: quality of `xtb --path`.
- **MOBH35 organometallics.** S. Dohm, M. Bursch, A. Hansen et al., "Semiautomated Transition State Localization for Organometallic Complexes with Semiempirical Quantum Chemical Methods," *J. Chem. Theory Comput.* 16(3), 2002–2012 (2020), DOI 10.1021/acs.jctc.9b01266 — [PubMed](https://pubmed.ncbi.nlm.nih.gov/32074450/).
  - On a modified MOBH35 set (29 reactions), GFN2-xTB located the correct TS in 86.2% of cases with a barrier MAE of 8.2 kcal/mol (snippet).
  - Relevance: TS-search success rates.
- **Transition1x CI-NEB.** S. Darouich, V. Tong, T. Bien, J. Kästner, M. Niepert, "Adaptive Transition State Refinement with Learned Equilibrium Flows," arXiv:2507.16521 (22 Jul 2025; preprint) — [arXiv HTML](https://arxiv.org/html/2507.16521v1). Verified figures:
  - GFN2-xTB CI-NEB was run "using ASE and the tblite Python interface" on the Transition1x test set.
  - 1,073 reactions; 945 converged.
  - Mean TS RMSD versus the DFT (ωB97x/6-31G(d)) TS: 0.31 Å.
  - Median barrier error 2.673 kcal/mol; mean |ΔE_TS| 10.426 kcal/mol.
  - "only 25%" of the GFN2-xTB structures fall within 1.58 kcal/mol.
  - Relevance: the strongest large-scale evidence for the ASE+tblite NEB route and for GFN2 TS quality.
- **Cyclization cascades.** N. Casetti, D. Anstine, O. Isayev, C. W. Coley, "Anticipating the Selectivity of Intramolecular Cyclization Reaction Pathways with Neural Network Potentials," arXiv:2507.10400 v2 (9 Oct 2025; preprint) — [arXiv HTML](https://arxiv.org/html/2507.10400v2). Verified figures:
  - GFN2-xTB activation-energy MAE 11.2 kcal/mol and R² 0.406 versus ωB97M-V/def2-TZVPP, excluding 2 outliers.
  - GFN2-xTB "was unable to localize a transition state" for an 8π electrocyclization.
  - Reactions were 4π/6π/8π electrocyclizations and [1,5]-H shifts, not Diels–Alder.
  - Relevance: the closest evidence for pericyclic (Diels–Alder-like) chemistry.
- **Generative TS models.** arXiv:2601.16469: the mean deviation between DFT and GFN2-xTB energy differences "remains below 25%" across its Transition1x-based datasets — [arXiv](https://arxiv.org/pdf/2601.16469) (snippet; low weight).
- **Failure-mode sources:**
  - Fixed minimal basis "cannot accurately capture orbital expansions and contractions" when charge changes, so ionization potentials and electron affinities need larger basis sets — [arXiv:2405.05761](https://arxiv.org/pdf/2405.05761) (snippet).
  - Self-interaction error causes "overdelocalization, inaccurate energy barriers" and SCF convergence problems in polar or charge-delocalized systems — [arXiv:2505.09606](https://arxiv.org/pdf/2505.09606) (preprint, snippet).
  - GFN2-xTB overestimates Li⁺/Na⁺–TFSI⁻ interactions — [Molecules 2023, PMC10537190](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10537190/) (snippet).
- **Timing anchor.** A numerical GFN2-xTB Hessian for a 77-atom drug-like molecule took about 8 s on 4 CPU threads — [arXiv:2408.08174](https://arxiv.org/pdf/2408.08174) (snippet). The xtb docs show an example single-point-Hessian printout estimating 0.06 min of CPU time for a small molecule — [xtb docs, Hessian](https://xtb-docs.readthedocs.io/en/latest/hessian.html).

**C. Literature on steps without a transition state**
- **Cluster–continuum model.** J. R. Pliego, J. M. Riveros, "The Cluster−Continuum Model for the Calculation of the Solvation Free Energy of Ionic Species," *J. Phys. Chem. A* 105(30), 7241–7247 (2001), DOI 10.1021/jp004192w — [Crossref](https://api.crossref.org/works?filter=doi:10.1039/d4ra00066h,doi:10.1039/d5sc05616k,doi:10.1021/jp004192w,doi:10.1002/anie.196400011,doi:10.1021/acs.jctc.9b00143).
- **Borderline SN1–SN2.** K. N. de Andrade, B. P. Peixoto, J. W. de M. Carneiro et al., "Exploring borderline SN1–SN2 mechanisms: the role of explicit solvation protocols in the DFT investigation of isopropyl [chloride hydrolysis]," *RSC Adv.* 14(7), 4692–4701 (2024), DOI 10.1039/d4ra00066h — [RSC](https://pubs.rsc.org/en/content/articlepdf/2024/ra/d4ra00066h).
  - Explicit water clusters plus implicit solvent give a loose-SN2-like mechanism with nucleophilic solvent assistance, barriers near 21 kcal/mol, and 9 waters from Monte Carlo configurations were sufficient (snippet).
- **Solvent cage.** A. J. Schaefer, T. Mallavia, D. H. Ess, "Dynamics-based transition states reveal solvent cage effect and SN2 transition state motion in Lewis acid catalyzed…," *Chem. Sci.* 16(45), 21554–21561 (2025), DOI 10.1039/d5sc05616k — [RSC](https://pubs.rsc.org/en/content/articlehtml/2025/sc/d5sc05616k).
  - QM/MM dynamics show the intimate ion pair "is the result of the solvent cage", and without the cage a free carbocation forms (snippet).
- **Proton-transfer kinetics.** M. Eigen, "Proton Transfer, Acid-Base Catalysis, and Enzymatic Hydrolysis. Part I: Elementary Processes," *Angew. Chem. Int. Ed. Engl.* 3(1), 1–19 (1964), DOI 10.1002/anie.196400011 — [Crossref](https://api.crossref.org/works?filter=doi:10.1039/d4ra00066h,doi:10.1039/d5sc05616k,doi:10.1021/jp004192w,doi:10.1002/anie.196400011,doi:10.1021/acs.jctc.9b00143).
  - The classic source for treating favourable heteroatom proton transfers as diffusion-controlled. Metadata verified; the content summary is from general knowledge.
- **t-BuCl SN1 (not peer-reviewed).** H. S. Rzepa's blog: stretching C–Cl in a gas-phase or continuum-only model gives no real TS; at least 13 explicit waters are needed; a 16-water cluster in a continuum cavity allows easy TS location — [Rzepa blog 1135](https://www.ch.imperial.ac.uk/rzepa/blog/?p=1135), [Rzepa blog 63](https://www.ch.ic.ac.uk/rzepa/blog/?p=63) (snippet).
- **Br₂ vs 2Br₂.** Islam & Poirier, adamantylideneadamantane + Br₂ vs 2Br₂ — [Macquarie research portal](https://researchers.mq.edu.au/en/publications/addition-reaction-of-adamantylideneadamantane-with-br-2-and-2br2-/) (snippet):
  - One Br₂ gives a bromonium/Br⁻ ion pair.
  - 2Br₂ gives bromonium/Br₃⁻ ion pairs and is "strongly favored".
  - PCM results (CCl₄, DCE) were similar to the gas phase.
- **Alkyne bromination (DFT).** A 2:1 Br₂:alkyne π-complex pathway is more realistic in solution than 1:1 and can avoid ionic intermediates — [istina.msu.ru](https://istina.msu.ru/publications/article/562177/) (snippet).
- **Ethylene bromination (blog, not peer-reviewed).** ωB97XD with SCRF dichloromethane: the bromide ion pair needs solvation and possibly Br₃⁻ formation; a TS with a barrier of about 7 kcal/mol was reported — [Rzepa blog 7964](https://www.ch.imperial.ac.uk/rzepa/blog/?p=7964) (snippet).
- **Epoxide opening.** Hansen, Vermeeren, Bickelhaupt, Hamlin et al., "Regioselectivity of Epoxide Ring-Openings via SN2 Reactions Under Basic and Acidic Conditions," *Eur. J. Org. Chem.* 2020 — [UJ research portal](https://pure.uj.ac.za/en/publications/regioselectivity-of-epoxide-ring-openings-via-ssubnsub2-reactions/) (snippet).
  - OLYP/TZ2P; hydroxide models basic conditions and protonated epoxide + water models acidic conditions; both are treated as SN2.
  - Under acid, regioselectivity is controlled by strain because protonation lengthens the more hindered C–O bond.
  - DOI not retrieved.

**D. Official documentation, repositories and package indexes (checked 25 Oct 2026)**
- autodE source: [`methods.py`](https://github.com/duartegroup/autodE/blob/master/autode/methods.py), [`config.py`](https://github.com/duartegroup/autodE/blob/master/autode/config.py), [`wrappers/XTB.py`](https://github.com/duartegroup/autodE/blob/master/autode/wrappers/XTB.py).
- autodE project pages: [README](https://github.com/duartegroup/autodE), [install docs](https://duartegroup.github.io/autodE/install.html), [releases API](https://api.github.com/repos/duartegroup/autodE/releases?per_page=8), [tutorials](https://github.com/duartegroup/autodE/tree/master/examples/tutorials), [issue #259](https://github.com/duartegroup/autode/issues/259).
- pysisyphus: [README](https://github.com/eljost/pysisyphus), [PyPI history](https://pypi.org/project/pysisyphus/#history), [install docs](https://pysisyphus.readthedocs.io/en/latest/installation.html), [TS-opt docs](https://pysisyphus.readthedocs.io/en/latest/tsoptimization.html), [IRC docs](https://pysisyphus.readthedocs.io/en/latest/irc.html), [`calculators/XTB.py`](https://github.com/eljost/pysisyphus/blob/master/pysisyphus/calculators/XTB.py).
- xtb docs: [solvation (ALPB/GBSA)](https://xtb-docs.readthedocs.io/en/latest/gbsa.html), [reaction path](https://xtb-docs.readthedocs.io/en/latest/path.html), [command line](https://xtb-docs.readthedocs.io/en/latest/commandline.html), [properties](https://xtb-docs.readthedocs.io/en/latest/properties.html), [Hessian](https://xtb-docs.readthedocs.io/en/latest/hessian.html), [Debian man page](https://dokk.org/manpages/debian/12/xtb/xtb.1.en).
- xtb distribution: [releases API](https://api.github.com/repos/grimme-lab/xtb/releases?per_page=6), [conda-forge xtb](https://anaconda.org/conda-forge/xtb), [xtb feedstock](https://github.com/conda-forge/xtb-feedstock).
- tblite: [Python API](https://tblite.readthedocs.io/en/latest/api/python.html), [ASE calculator](https://tblite.readthedocs.io/en/latest/users/ase.html), [releases API](https://api.github.com/repos/tblite/tblite/releases?per_page=4), [conda-forge tblite-python files](https://anaconda.org/conda-forge/tblite-python/files), [tblite feedstock](https://github.com/conda-forge/tblite-feedstock).
- g-xTB: [releases API](https://api.github.com/repos/grimme-lab/g-xtb/releases?per_page=4).
- Sella: [README](https://github.com/zadorlab/sella), [releases API](https://api.github.com/repos/zadorlab/sella/releases?per_page=4), [LICENSE](https://github.com/zadorlab/sella/blob/master/LICENSE).
- geomeTRIC: [docs](https://geometric.readthedocs.io/en/latest/), [releases API](https://api.github.com/repos/leeping/geomeTRIC/releases?per_page=4), [LICENSE](https://github.com/leeping/geomeTRIC/blob/master/LICENSE).
- pyGSM: [repo](https://github.com/ZimmermanGroup/pyGSM), [docs](https://zimmermangroup.github.io/pyGSM/).
- YARP: [repo](https://github.com/Savoie-Research-Group/yarp), [LICENSE.md](https://github.com/Savoie-Research-Group/yarp/blob/master/LICENSE.md).
- CREST: [releases](https://github.com/grimme-lab/crest/releases), [crest feedstock](https://github.com/conda-forge/crest-feedstock).
- ORCA: [MPI KOFO announcement of ORCA 6.1](https://www.kofo.mpg.de/1018457/2025-06-17_Orca-6_1), [FACCTs ORCA 6.1.1](https://www.faccts.de/orca-6-1-1/), [NEB-TS tutorial (ORCA 6.0)](https://faccts.de/docs/orca/6.0/tutorials/react/nebts.html).
- PySCF: [install docs](https://pyscf.org/user/install.html), [PyPI history](https://pypi.org/project/pyscf/#history).
- RDKit: [rdCIPLabeler docs](https://www.rdkit.org/docs/source/rdkit.Chem.rdCIPLabeler.html), [releases API](https://api.github.com/repos/rdkit/rdkit/releases?per_page=4).
- ASE: [PyPI history](https://pypi.org/project/ase/#history).
- Repository metadata (stars, open issues, last push, licence): [GitHub API search, queried 25 Oct 2026](https://api.github.com/search/repositories?q=repo:eljost/pysisyphus+repo:ZimmermanGroup/pyGSM+repo:Savoie-Research-Group/yarp+repo:duartegroup/autodE+repo:zadorlab/sella+repo:leeping/geomeTRIC+repo:grimme-lab/xtb+repo:tblite/tblite+repo:crest-lang/crest+repo:pyscf/pyscf+repo:rdkit/rdkit+repo:grimme-lab/g-xtb&per_page=20).

### Inferences
- Transition1x is the only large GFN2 TS benchmark I found, and from general knowledge (not re-verified) it covers small neutral C/H/N/O molecules. The anionic, halide, cationic and boron chemistry in OrgoXR's eight reactions is therefore outside every benchmark I found. Expect worse and less predictable errors than those numbers.
- Several key numbers (PeerJ, Dohm 2020, g-xTB) come only from abstract snippets. If they go into the written report, open the full texts first.

### Gaps
- PeerJ (HTTP 403), the autodE ChemRxiv page (HTTP 403) and the WIREs full text could not be fetched, so their numbers are snippet-level.
- No peer-reviewed GFN2-xTB benchmark was found for SN2 with halide anions, E2, carbocation chemistry, bromonium ions, or hydroboration/organoboranes.

---

## 2. Tool comparison table (status 25 Oct 2026)

### Takeaway
Only three options give a fully xTB-only, open-source chain from TS to IRC:
- **pysisyphus**: most complete, but declared unmaintained.
- **ASE + tblite + Sella**: actively maintained, IRC included, in-process Python.
- **geomeTRIC**: NEB, TS and IRC since v1.1, via its ASE engine.

autodE cannot optimise TSs with xTB alone. `xtb --path` only estimates TSs. ORCA is free for academics but not open source. YARP is container-based, needs ORCA for its DFT stage and has a non-commercial licence clause.

### Cited Findings

**Main table.** Each row's sources are listed under the table.

| Tool | What it does | xTB only, or needs a DFT code? | IRC | Implicit solvent | Input | License | OS incl. native Windows | Latest release (date) | Maintenance signal (25 Oct 2026) |
|---|---|---|---|---|---|---|---|---|---|
| **autodE** | Automated reaction profiles: conformers, bond-rearrangement enumeration ("atom mapping"), xTB constrained scans → TS guess, TS optimisation by a high-level code; NEB/CI-NEB classes; thermochemistry | **Needs a high-level code** for TS optimisation: ORCA, G09, NWChem, G16 or QChem. XTB and MOPAC are low-level only | **None.** Checks the imaginary mode and falls back to a "quick reaction coordinate", not an IRC | `solvent_name`. xtb gets `--gbsa` only ("Only GBSA implemented"). ORCA: CPCM/SMD. G09/G16/NWChem/QChem: SMD | Python API; SMILES or xyz | MIT | Linux/macOS. Windows from source (needs C++ compiler) or WSL | v1.4.5, 2025-06-06 (conda-forge 1.4.5) | Last push 2026-03-10; 216★; 27 open issues; no release for about 16 months |
| **pysisyphus** | Chain-of-states (NEB, string, growing string), TS optimisation (RS-P-RFO, RS-I-RFO, TRIM, dimer), IRC, end-point optimisation; YAML runner and library | **xTB only works** (xtb binary for energy, gradient and Hessian) | **Yes:** EulerPC (default), LQA, GS, DVV, IMK, RK4, Euler | `gbsa:` or `alpb:` keyword, passed to xtb as `--gbsa` or `--alpb` | YAML + xyz; Python | GPL-3.0 | Linux-oriented (Nix flake; xtb must be on `$PATH`); no OS classifiers; Windows undocumented | 1.0.0, 2025-08-31 (PyPI) | README: "Consider pysisyphus to be unmaintained" (author left academia Nov 2024). Last push 2026-02-11; 66 open issues |
| **xtb `--path`** | RMSD-biased push/pull path between reactant and product; outputs an "estimated TS" (`xtbpath_ts.xyz`) and forward/backward barriers | **xTB only** (GFN2; GFN-FF can only break bonds) | No (the xtb docs I read describe no IRC driver) | xtb has `--alpb`/`--gbsa`; combining them with `--path` is not documented here (inference) | Start and end xyz (same atom order, inferred from example) + `$path` block | LGPL-3.0 | Linux tarball; **Windows zip (6.7.1pre)**; conda-forge feedstock lists a win_64 build | xtb 6.7.1, 2024-07-23, still the latest stable (continuous "bleed" build 2026-10-24) | Active: push 2026-10-24; 877★; 116 open issues |
| **Sella** | Saddle-point optimiser, minimiser and IRC for ASE Atoms | xTB only works with any ASE calculator, e.g. `tblite.ase.TBLite` (inference) | **Yes** (IRC fixes in 2.5.0 and 2.6.0) | Through the calculator, e.g. TBLite `solvation=("alpb","water")` | Python / ASE | LGPL-3.0 (Sandia/NTESS copyright) | Not documented; Python ≥3.9; Sella 2.6.0 needs ASE ≥3.26 | v2.6.0, 2026-09-09 | Active: 4 releases in 2026; push 2026-09-02; 5 open issues |
| **geomeTRIC** | Optimiser in TRIC coordinates; TS optimisation; IRC (since v1.1); NEB (since v1.1) | xTB only works via the ASE engine (tblite) or QCEngine (inference) | **Yes** (v1.1 adds IRC; v1.1.1 adds `--irc_direction`) | Through the engine | CLI with engine input; Python `run_json` | "BSD 3-clause (aka BSD 2.0) Non-AI License" (adds a clause against AI training use) | Not stated (Python; inference: cross-platform) | 1.1.1, 2026-05-18 (1.1: 2025-01-24) | Push 2026-07-19; 229★; 42 open issues |
| **ASE NEB/AutoNEB + tblite** | ASE NEB/CI-NEB optimisation (AutoNEB/DyNEB exist in ASE: general knowledge, docs not re-fetched) with the tblite GFN2/GFN1/IPEA1 calculator | **xTB only** | Not in ASE core (not re-checked); pair with Sella IRC | tblite ASE calculator: ALPB, GBSA, COSMO, CPCM, PCM, GBE, GB | Python | ASE: LGPL-2.1-or-later. tblite: LGPL-3.0 | ASE: pure-Python wheel. **tblite-python: conda-forge win-64 builds (0.7.0)**; PyPI wheels seen only for Linux/macOS | ASE 3.29.0 (2026-06-21); tblite 0.7.0 (2026-07-13) | Both active (tblite push 2026-10-24). Used at scale: GFN2 CI-NEB on 1,073 reactions |
| **pyGSM** | Double- and single-ended growing string method; MECP/MECI optimisation | xTB support not verified this session (design uses "level of theory" objects) | Not mentioned in docs | Through the level of theory (not verified) | Python | MIT | Docs claim "greater cross-platform support" than C++ GSM; OS not stated | No GitHub releases | Push 2026-08-13; 82★; 32 open issues |
| **YARP** | High-throughput reaction exploration: break-n/form-m enumeration, EGAT barrier model, CREST + DE-GSM at xTB for TS guesses, xTB refinement via pysisyphus, DFT via ORCA | xTB stages exist, but ORCA set-up is presented as required; runs in Docker/Apptainer | Via pysisyphus (inference) | Not stated | Python + containers | **BSD 4-Clause with a non-commercial clause** | Linux containers (Docker on PCs, Apptainer on HPC) | v3.0.1 (date not shown) | Push 2026-10-23; 39★ |
| **ORCA NEB-TS** | NEB followed by TS optimisation (`NEB-TS` keyword), inside a full QC package | ORCA is the driver; its xTB interface was not verified this session | ORCA has IRC (general knowledge, not re-verified) | CPCM/SMD (as autodE's ORCA settings show) | ORCA input file | **Proprietary:** free for academics, commercial via FACCTs | Not verified this session | 6.1 (2025-06-17); 6.1.1 bug-fix (2025-12-01) | Actively developed product, but fails a strict "open-source only" rule |
| **CREST** | Conformer/rotamer ensembles (metadynamics-based); QCG explicit solvation | **xTB only** (GFN-xTB/GFN-FF) | N/A | Via xtb/tblite solvation (not re-verified) | xyz + CLI | LGPL-3.0-or-later | conda-forge: linux_64, linux_aarch64, linux_ppc64le, osx_64, osx_arm64. **No win_64** | GitHub shows only a continuous "latest" pre-release (notes created 2026-06-16, Ubuntu binaries); numbered version not verified | Continuous builds active; CREST 3 paper 2024 |

**Main-table sources by row:**
- **autodE:** [methods.py](https://github.com/duartegroup/autodE/blob/master/autode/methods.py), [config.py](https://github.com/duartegroup/autodE/blob/master/autode/config.py), [XTB.py](https://github.com/duartegroup/autodE/blob/master/autode/wrappers/XTB.py), [README](https://github.com/duartegroup/autodE), [install](https://duartegroup.github.io/autodE/install.html), [releases](https://api.github.com/repos/duartegroup/autodE/releases?per_page=8), [conda-forge](https://anaconda.org/conda-forge/autode), [issue #259](https://github.com/duartegroup/autode/issues/259) (snippet).
- **pysisyphus:** [README](https://github.com/eljost/pysisyphus), [PyPI](https://pypi.org/project/pysisyphus/#history), [IRC docs](https://pysisyphus.readthedocs.io/en/latest/irc.html), [TS docs](https://pysisyphus.readthedocs.io/en/latest/tsoptimization.html), [XTB.py](https://github.com/eljost/pysisyphus/blob/master/pysisyphus/calculators/XTB.py), [install](https://pysisyphus.readthedocs.io/en/latest/installation.html).
- **xtb `--path`:** [path docs](https://xtb-docs.readthedocs.io/en/latest/path.html), [xtb releases](https://api.github.com/repos/grimme-lab/xtb/releases?per_page=6), [xtb feedstock](https://github.com/conda-forge/xtb-feedstock).
- **Sella:** [README](https://github.com/zadorlab/sella), [releases](https://api.github.com/repos/zadorlab/sella/releases?per_page=4), [LICENSE](https://github.com/zadorlab/sella/blob/master/LICENSE).
- **geomeTRIC:** [docs](https://geometric.readthedocs.io/en/latest/), [releases](https://api.github.com/repos/leeping/geomeTRIC/releases?per_page=4), [LICENSE](https://github.com/leeping/geomeTRIC/blob/master/LICENSE).
- **ASE + tblite:** [ASE PyPI](https://pypi.org/project/ase/#history), [tblite ASE](https://tblite.readthedocs.io/en/latest/users/ase.html), [tblite-python files](https://anaconda.org/conda-forge/tblite-python/files), [tblite releases](https://api.github.com/repos/tblite/tblite/releases?per_page=4), [Darouich et al. 2025](https://arxiv.org/html/2507.16521v1).
- **pyGSM:** [repo](https://github.com/ZimmermanGroup/pyGSM), [docs](https://zimmermangroup.github.io/pyGSM/).
- **YARP:** [README](https://github.com/Savoie-Research-Group/yarp), [LICENSE.md](https://github.com/Savoie-Research-Group/yarp/blob/master/LICENSE.md).
- **ORCA:** [MPI KOFO](https://www.kofo.mpg.de/1018457/2025-06-17_Orca-6_1), [FACCTs](https://www.faccts.de/orca-6-1-1/), [NEB-TS tutorial](https://faccts.de/docs/orca/6.0/tutorials/react/nebts.html); the solvation note is from autodE [config.py](https://github.com/duartegroup/autodE/blob/master/autode/config.py).
- **CREST:** [crest feedstock](https://github.com/conda-forge/crest-feedstock), [CREST releases](https://github.com/grimme-lab/crest/releases), [CREST 3 paper (Crossref)](https://api.crossref.org/works?filter=doi:10.1063/5.0197592,doi:10.1186/s13321-014-0037-3).
- **Stars, issues, pushes and licence IDs:** [GitHub API search](https://api.github.com/search/repositories?q=repo:eljost/pysisyphus+repo:ZimmermanGroup/pyGSM+repo:Savoie-Research-Group/yarp+repo:duartegroup/autodE+repo:zadorlab/sella+repo:leeping/geomeTRIC+repo:grimme-lab/xtb+repo:tblite/tblite+repo:crest-lang/crest+repo:pyscf/pyscf+repo:rdkit/rdkit+repo:grimme-lab/g-xtb&per_page=20).

**Supporting engines and libraries:**

| Component | Role | License | Latest (date) | Windows | Source |
|---|---|---|---|---|---|
| xtb | GFN2-xTB engine, ALPB/GBSA/CPCM-X, `wbo` file | LGPL-3.0 | 6.7.1 (2024-07-23); conda-forge 6.7.1 (updated 2026-06-10) | Windows zip; build labelled **6.7.1pre** "due to the deprecation of the C++ compiler" | [releases](https://api.github.com/repos/grimme-lab/xtb/releases?per_page=6), [conda-forge](https://anaconda.org/conda-forge/xtb) |
| tblite | Library implementation of xTB; Python API with `"bond-orders"`; ASE calculator | LGPL-3.0 | 0.7.0 (2026-07-13); conda-forge tblite-python 0.7.0 | conda-forge win-64 builds for Python 3.11–3.15 | [releases](https://api.github.com/repos/tblite/tblite/releases?per_page=4), [files](https://anaconda.org/conda-forge/tblite-python/files), [API](https://tblite.readthedocs.io/en/latest/api/python.html) |
| g-xTB | Successor method to GFN2 (preliminary) | GPL-3.0 (repo) | v2.0.1 (2026-05-14); v2.0.0 (2026-04-22) moved to the tblite implementation with analytic gradients | Statically linked Windows x86-64 binary provided | [releases](https://api.github.com/repos/grimme-lab/g-xtb/releases?per_page=4) |
| PySCF | DFT/HF densities on keyframes | Apache-2.0 | 2.14.0 (2026-07-18) | **"not supported natively on Windows. You must use the Windows Subsystem for Linux"**; no win_amd64 wheel | [install](https://pyscf.org/user/install.html), [PyPI](https://pypi.org/project/pyscf/#history) |
| RDKit | SMILES → 3D, CIP labels | BSD-3-Clause | 2026_09_1 (2026-10-03) | Windows packages not re-verified this session | [releases](https://api.github.com/repos/rdkit/rdkit/releases?per_page=4) |

### Inferences
- **For an xTB-only, open-source, laptop pipeline:**
  - Primary: pysisyphus. It works now and has all pieces in one YAML.
  - Maintained fallback: ASE + tblite + Sella.
  - Third option: geomeTRIC.
  - Seed generator: `xtb --path`.
  - autodE is not viable as the main TS engine without ORCA/Gaussian/QChem or a slow DFT run with NWChem.
- **Licences:**
  - pysisyphus is GPL-3.0.
  - geomeTRIC uses a modified BSD with a no-AI-training clause.
  - YARP has a non-commercial clause.
  - None of these blocks an academic capstone. Distributing the compiler's source alongside GPL code brings GPL obligations, but the generated JSON lesson packages are not derivative works. This is my reading, not legal advice.

### Gaps
- Not verified this session:
  - Native-Windows status of Sella and geomeTRIC.
  - pyGSM's xTB interface.
  - ORCA's OS builds and xTB coupling.
  - CREST's current numbered version (anaconda.org returned HTTP 429).
  - ASE's NEB/AutoNEB documentation pages.

---

## 3. Can autodE locate and optimise TSs with only xTB? What does it need as its high-level method, and how does it handle solvent, atom mapping and IRC?

### Takeaway
**No.** autodE's TS workflow chooses its high-level method only from ORCA, Gaussian 09, NWChem, Gaussian 16 and QChem, and raises `MethodUnavailable` if none is installed. XTB (or MOPAC) is used only for low-level tasks: conformers and constrained scans that produce TS guesses. Implicit solvent for xtb is GBSA only. autodE does its own atom mapping from reactant and product SMILES, and it has no IRC.

### Cited Findings
- **High-level candidates.** `get_hmethod()` candidates are `h_methods = [ORCA(), G09(), NWChem(), G16(), QChem()]`. If `Config.hcode` is unset it takes the first available one, and otherwise raises `MethodUnavailable("No electronic structure methods available")`. XTB appears only in `get_lmethod()`'s list (`[XTB(), MOPAC(), ORCA(), G16(), G09(), NWChem(), QChem()]`) — [autodE methods.py](https://github.com/duartegroup/autodE/blob/master/autode/methods.py).
- **Config comments.**
  - hcode: "DFT code to use… 1. 'orca', 2. 'g09' 3. 'nwchem'".
  - lcode: "Semi-empirical/tight binding method… 1. 'xtb', 2. 'mopac'".
  - Default ORCA `opt_ts` keywords: OptTS + Freq with PBE0-D3BJ/def2-SVP, `Calc_Hess true`, `Recalc_Hess 20`.
  - Source: [autodE config.py](https://github.com/duartegroup/autodE/blob/master/autode/config.py).
- **Solvent.**
  - XTB: `implicit_solvation_type = solv.gbsa`, commented "Only GBSA implemented".
  - ORCA: CPCM or SMD. G09, G16, NWChem and QChem: "Only SMD implemented". MOPAC: COSMO, and "all optimisations at this low level will be in the gas phase".
  - The XTB wrapper adds `--gbsa <solvent>`.
  - Source: [config.py](https://github.com/duartegroup/autodE/blob/master/autode/config.py), [XTB.py](https://github.com/duartegroup/autodE/blob/master/autode/wrappers/XTB.py).
- **XTB wrapper capabilities.** The wrapper offers an `optimiser_from` hook (`XTBOptimiser`), writes distance and Cartesian constraints to an xcontrol file passed with `--input`, and has no TS-optimisation or Hessian methods — [XTB.py](https://github.com/duartegroup/autodE/blob/master/autode/wrappers/XTB.py).
- **README.**
  - Dependencies: one of "ORCA > v. 4.0", "Gaussian09", "Gaussian16", "NWChem > 6.5", "QChem > 5.4", plus one of "XTB > v. 6.1", "MOPAC".
  - Features: "transition state location, conformer searching, atom mapping".
  - MIT licence; `conda install autode -c conda-forge`.
  - Source: [autodE README](https://github.com/duartegroup/autodE).
- **Install docs.** autodE "relies on external electronic structure codes and requires" one high-level and one low-level code. Windows source installs are supported but "slightly more involved" (needs a C++ compiler), and WSL is supported — [autodE install](https://duartegroup.github.io/autodE/install.html).
- **Tutorials.**
  - `o_transition_states.py` sets `ade.Config.lcode = "xtb"` and `ade.Config.hcode = "orca"` ("Use ORCA DFT optimisations").
  - `j_NEB.py` runs `ade.NEB` with ORCA PBE/def2-SV(P) gradients and notes "To use a climbing image NEB replace ade.NEB with ade.CINEB".
  - Tutorial files `k_1d_pes.py` and `l_2d_pes.py` (PES scans) and `r_hessians.py` exist.
  - Source: [tutorials folder](https://github.com/duartegroup/autodE/tree/master/examples/tutorials), [o_transition_states.py](https://raw.githubusercontent.com/duartegroup/autodE/master/examples/tutorials/o_transition_states.py), [j_NEB.py](https://raw.githubusercontent.com/duartegroup/autodE/master/examples/tutorials/j_NEB.py).
- **Releases.**
  - v1.4.5 (2025-06-06): dropped Python 3.8; skips a test when xTB is unavailable.
  - v1.4.4 (2024-09-27): "Improved CRFO and PRFO optimiser", trust-radius optimiser.
  - v1.4.0 (2023-07-27): "Fix tests that use xTB on Windows", "Add option to change xTB parameterisation version".
  - No release note mentions IRC.
  - Source: [releases API](https://api.github.com/repos/duartegroup/autodE/releases?per_page=8).
- **No IRC.** A maintainer explains that the connectivity check is a "quick reaction coordinate" (QRC), preferred over an IRC. It runs only when imaginary-mode displacements are inconclusive, and relies on "magic numbers" for bond-length thresholds — [issue #259](https://github.com/duartegroup/autode/issues/259) (snippet).
- **XTB via ORCA as "high level".** A user's attempt to run xTB through ORCA as the high-level method failed with `CouldNotGetProperty` because ORCA's output lacked the Cartesian gradient; maintainers considered it an ORCA output problem — [Lightrun mirror of an autodE issue](https://lightrun.com/answers/duartegroup-autode-how-to-get-xtb-as-hmethod-using-orca) (snippet).
- **Repository activity.** Last push 2026-03-10; 216★; 27 open issues — [GitHub API](https://api.github.com/search/repositories?q=repo:eljost/pysisyphus+repo:ZimmermanGroup/pyGSM+repo:Savoie-Research-Group/yarp+repo:duartegroup/autodE+repo:zadorlab/sella+repo:leeping/geomeTRIC+repo:grimme-lab/xtb+repo:tblite/tblite+repo:crest-lang/crest+repo:pyscf/pyscf+repo:rdkit/rdkit+repo:grimme-lab/g-xtb&per_page=20).

### Inferences
- **Fully open-source autodE needs NWChem as the high-level code.** NWChem is open source (licence not re-verified here). DFT TS optimisation and Hessians for 10–30 atoms on a laptop would take tens of minutes to hours per TS. That fits a validation run, not the week-2 SN2 target.
- **autodE can still serve as a front end:** SMILES → reactant/product complexes, bond-rearrangement enumeration, and xTB-level 1D/2D constrained scans for a TS guess, handed to pysisyphus or Sella. This is undocumented glue; budget 2–3 days. Not recommended before the SN2 package works.
- **Forcing XTB as the high-level method** (monkey-patching `get_hmethod`) and relying on autodE's internal PRFO is unsupported. It would need Hessians from xtb (`--hess`, numerical). Avoid.
- **Solvent mismatch.** autodE's xtb solvent is GBSA (`--gbsa`). Anything autodE computes would be inconsistent with an ALPB pipeline.
- **Atom maps.** autodE maps atoms itself, so OrgoXR's curated atom maps would only serve as a consistency check against autodE's bond rearrangement.

### Gaps
- Whether autodE's internal PRFO/CRFO optimisers can be pointed at a TS guess with XTB through the public API: no documentation found.
- Whether autodE's own SMILES parser accepts atom-map numbers such as `[CH3:1]`: not verified.
- autodE paper success rates and timings were not accessible (ChemRxiv returned HTTP 403).

---

## 4. What does pysisyphus offer, and what are its licence, maintenance status and OS support?

### Takeaway
pysisyphus is the most complete xTB-only toolkit:
- Chain-of-states path searches (NEB, string, growing string).
- Hessian-based TS optimisers (RS-P-RFO, RS-I-RFO, TRIM) and the dimer method.
- Seven IRC integrators, EulerPC by default.
- Optional end-point optimisation.
- ALPB/GBSA passed straight to xtb.

It is **GPL-3.0**. v1.0.0 was released on 2025-08-31, but the author calls it **unmaintained**. It is Linux-oriented.

### Cited Findings
- **Features.** Searches for minima and first-order saddle points, "IRC methods and chain-of-states methods, including Nudged Elastic Band and Growing String", with an xtb example (alanine dipeptide TS by growing string). GPL-3.0; 5,758 commits — [README](https://github.com/eljost/pysisyphus).
- **Maintenance.** The author "left academia in November 2024", no longer has access to commercial codes, and writes "Consider pysisyphus to be unmaintained" — [README](https://github.com/eljost/pysisyphus).
- **Releases.** 1.0.0 on Aug 31, 2025 (latest); 0.8.0b0 on Jun 13, 2023; 0.7.6.post2 on Jun 17, 2022. Python ≥3.9; GPLv3; no OS classifiers — [PyPI](https://pypi.org/project/pysisyphus/#history).
- **Repository activity.** Last push 2026-02-11; 134★; 66 open issues — [GitHub API](https://api.github.com/search/repositories?q=repo:eljost/pysisyphus+repo:ZimmermanGroup/pyGSM+repo:Savoie-Research-Group/yarp+repo:duartegroup/autodE+repo:zadorlab/sella+repo:leeping/geomeTRIC+repo:grimme-lab/xtb+repo:tblite/tblite+repo:crest-lang/crest+repo:pyscf/pyscf+repo:rdkit/rdkit+repo:grimme-lab/g-xtb&per_page=20).
- **Installation.** `python -m pip install pysisyphus`. A `.pysisyphusrc` `[xtb]` section with `cmd=xtb` requires xtb on `$PATH`. The only OS remark is a Linux one ("On some linux distributions 'python3' is used… e.g. Ubuntu") — [install docs](https://pysisyphus.readthedocs.io/en/latest/installation.html).
- **TS optimisers.**
  - `rsprfo`, `rsirfo` and `trim` need an exact or model Hessian; the dimer method needs gradients only.
  - Options: `hessian_init: calc`, `hessian_recalc: n`, `hessian_update: bofill` ("Should not be modified for TS optimizations").
  - Advice: "preoptimize the TS using a cheap method (xtb) that allows hessian_recalc: 1".
  - Source: [TS docs](https://pysisyphus.readthedocs.io/en/latest/tsoptimization.html).
- **IRC.**
  - Integrators: EulerPC ("Recommended IRC integrator and default choice"), LQA, Gonzalez–Schlegel, Damped Velocity Verlet, IMK ("Similar to the algorithm implemented by ORCA 4"), RK4 ("very slow"), Euler ("Not recommended").
  - The first displacement lowers the energy by 0.0005 au; the optional fixed step `displ_length` defaults to 0.1 √amu·bohr.
  - Output: `irc_data.h5`, plotted with `pysisplot --irc`.
  - End points are optimised only if an `endopt:` section is present (with `fragments` options).
  - Source: [IRC docs](https://pysisyphus.readthedocs.io/en/latest/irc.html).
- **xtb calculator.**
  - Signature begins `__init__(self, gbsa="", alpb="", gfn=2, acc=1.0, iterations=250, …)`.
  - Passes `--gbsa <solvent>` or `--alpb <solvent>`; energy via `--grad`, Hessian via `--hess`; `run_opt` uses `--opt tight`.
  - **It does not parse the `wbo` file.**
  - Source: [XTB.py](https://github.com/eljost/pysisyphus/blob/master/pysisyphus/calculators/XTB.py).
- **Adoption.** YARP v3.0.1 uses pysisyphus for xTB-level refinement — [YARP README](https://github.com/Savoie-Research-Group/yarp).

### Inferences
- pysisyphus is still the fastest route to an SN2 package by week 2. A single YAML can chain pre-optimisation → growing string → `tsopt` (rsprfo, `hessian_recalc: 1`, `do_hess: True`) → `irc` (eulerpc) → `endopt`.
- Because it is unmaintained, freeze a conda-forge environment with pysisyphus 1.0.0 and pinned NumPy/SciPy/h5py from day 1, and keep Sella as a drop-in replacement.
- Wiberg bond orders must come from a separate per-frame pass (section 6).

### Gaps
- No statement found on native Windows support or NumPy 2.x compatibility for 1.0.0.
- The chain-of-states docs page (`cos.html`) returned HTTP 404, so COS details come from the README.

---

## 5. How accurate is GFN2-xTB for barriers and TS geometries of polar organic reactions, what fails, and is ALPB or GBSA recommended?

### Takeaway
- **Geometries are qualitatively right; barrier numbers are not.**
  - On Transition1x, GFN2-xTB CI-NEB TSs are on average 0.31 Å RMSD from the DFT TSs, but the mean barrier error is about 10.4 kcal/mol (median 2.7), and only 25% are within 1.6 kcal/mol.
  - On pericyclic cyclization cascades the MAE is 11.2 kcal/mol, and one TS could not be found.
  - On organometallic reactions, 86% of TSs were found, with an MAE of 8.2 kcal/mol.
- **Known weak points:** anions and charge changes (minimal basis), charge delocalization and ion pairing (self-interaction error).
- **No class-specific benchmarks found** for SN2/E2 with halides, carbocations, bromonium ions or boranes.
- **Solvent model:** ALPB is the primary xtb model (≥6.3.3); GBSA is labelled legacy. tblite also offers ALPB, GBSA, ddX, CPCM and others.

### Cited Findings
- **Transition1x (C/H/N/O), GFN2 CI-NEB with ASE + tblite.** 1,073 reactions, 945 converged; mean TS RMSD 0.31 Å versus ωB97x/6-31G(d); median |ΔE‡| 2.673 kcal/mol; mean |ΔE_TS| 10.426 kcal/mol; "only 25%" within 1.58 kcal/mol — [Darouich et al., arXiv:2507.16521](https://arxiv.org/html/2507.16521v1).
- **Electrocyclizations and [1,5]-H shifts.** MAE 11.2 kcal/mol, R² 0.406 versus ωB97M-V/def2-TZVPP (2 outliers excluded); no TS localized for an 8π electrocyclization — [Casetti et al., arXiv:2507.10400v2](https://arxiv.org/html/2507.10400v2).
- **Organometallic MOBH35 (29 reactions).** Correct TS in 86.2% of cases; barrier MAE 8.2 kcal/mol — [Dohm et al. 2020, PubMed](https://pubmed.ncbi.nlm.nih.gov/32074450/) (snippet).
- **RMSD-PP (`xtb --path`) barriers versus DFT.** MAE 14.9–19.2 kcal/mol, about 5.3 kcal/mol below 30 kcal/mol DFT barriers — [Rasmussen & Jensen 2020](https://peerj.com/articles/pchem-15/) (snippet).
- **Authors' and reviewers' positioning.**
  - GFN2-xTB has lower errors than other semiempirical methods for "off-target" barrier heights — [GFN2 preprint](https://chemrxiv.org/doi/pdf/10.26434/chemrxiv.7246238.v2) (snippet).
  - The review rates barrier heights "acceptable to good" — [WIREs](https://wires.onlinelibrary.wiley.com/doi/10.1002/wcms.1493) (snippet).
- **Failure-mode evidence:**
  - Minimal-basis limitation for charge changes and electron affinities — [arXiv:2405.05761](https://arxiv.org/pdf/2405.05761) (snippet).
  - Self-interaction error causes overdelocalization, inaccurate barriers and SCF convergence trouble in polar or charge-delocalized systems — [arXiv:2505.09606](https://arxiv.org/pdf/2505.09606) (snippet).
  - Cation–anion interactions are overestimated (Li⁺/Na⁺–TFSI⁻) — [PMC10537190](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10537190/) (snippet).
- **g-xTB.**
  - The preprint claims about half the MAE of GFN2 across about 32k relative energies including barriers; WTMAD-2 9.3 kcal/mol — [ChemRxiv](https://chemrxiv.org/engage/chemrxiv/article-details/685434533ba0887c335fc974) (snippet).
  - v2.0.0 (2026-04-22) moved to "the `tblite` implementation interfaced with `xtb`" with "support for analytic g-xTB energy gradients".
  - v2.0.1 (2026-05-14) "remains a preliminary release for testing purposes", and "Not all `xtb` features are currently supported for g-xTB".
  - Source: [g-xtb releases](https://api.github.com/repos/grimme-lab/g-xtb/releases?per_page=4).
- **ALPB versus GBSA in xtb.**
  - ALPB is invoked with `--alpb`; it "is implemented in version 6.3.3 or newer, use `--gbsa` in older versions instead".
  - It is parameterized for GFN1, GFN2 and GFN-FF, not GFN0.
  - "To get the legacy GBSA model" one sets `$gbsa kernel=still` and uses `--gbsa`.
  - "For normal production runs, the option `bar1mol` should be used"; by default no solution-state correction is applied (`gsolv`).
  - 25 solvents are available for GFN2/ALPB, including water, methanol, ethanol, DMSO, acetone, CH₂Cl₂, CHCl₃ and THF.
  - Source: [xtb solvation docs](https://xtb-docs.readthedocs.io/en/latest/gbsa.html).
  - **Conflict:** the Debian man page says the `--alpb` reference state defaults to `bar1M` — [man page](https://dokk.org/manpages/debian/12/xtb/xtb.1.en).
- **Version history.** xtb 6.6.0 (2023-02-09): "Using `--alpb` in the CLI will now explicitly activate the ALPB model (#767)". xtb 6.7.0 (2024-03-04) added CPCM-X — [xtb releases](https://api.github.com/repos/grimme-lab/xtb/releases?per_page=6).
- **tblite solvation.**
  - Python API: `alpb-solvation`, `gbsa-solvation`, `ddX-solvation`, `gbe-solvation`, `gb-solvation` — [tblite Python API](https://tblite.readthedocs.io/en/latest/api/python.html).
  - ASE calculator: `solvation=("alpb","water")`, plus GBSA, COSMO, CPCM, PCM, GBE, GB — [tblite ASE](https://tblite.readthedocs.io/en/latest/users/ase.html).
- **Classic textbook chemistry in DFT studies:**
  - Epoxide opening is modelled as SN2 under both basic (hydroxide) and acidic (protonated epoxide + water) conditions — [Hansen et al. 2020](https://pure.uj.ac.za/en/publications/regioselectivity-of-epoxide-ring-openings-via-ssubnsub2-reactions/) (snippet).
  - Br₂ addition is strongly favoured via 2Br₂ (Br₃⁻) — [Islam & Poirier](https://researchers.mq.edu.au/en/publications/addition-reaction-of-adamantylideneadamantane-with-br-2-and-2br2-/) (snippet).

### Inferences
Expected GFN2-xTB/ALPB behaviour for each OrgoXR reaction class. None of this is benchmarked unless the row says so.

| Reaction (elementary step) | Charge character | Expected GFN2/ALPB behaviour | Risk |
|---|---|---|---|
| SN2 (e.g., HO⁻/Cl⁻ + CH₃Br) | Anion → anion, charge delocalized at TS | A first-order saddle point usually exists in a continuum. Ion–dipole complexes may be very shallow, so the IRC can end at loose complexes. The barrier is likely biased by the anion description (minimal basis, self-interaction error) | Medium |
| E2 (alkoxide or hydroxide + 2-bromopropane) | Anionic | TS exists if the anti-periplanar conformer is used. The search can slip into SN2. The SN2/E2 competition ordering is unreliable | Medium–high |
| SN1 ionization (t-BuBr → t-Bu⁺ + Br⁻) | Neutral → ion pair | Continuum alone usually gives no TS (literature, section 9). Use a scan or explicit waters | High (by design) |
| Carbocation capture, proton transfers | Ion + nucleophile, or acid/base pair | Typically barrierless in a continuum | High (by design) |
| Br₂ + alkene → bromonium | Neutral → ion pair | The 1:1 pathway may lack an ionic TS. The literature favours 2Br₂/Br₃⁻ | High |
| Bromonium + Br⁻ (anti opening) | Cation + anion | SN2-like TS plausible in ALPB | Medium |
| Hydroboration (BH₃ + alkene) | Neutral, four-centre | π-complex then four-centre TS; likely clean | Low–medium (no boron benchmark found) |
| Hydroboration oxidation (HOO⁻ + R₃B, 1,2-alkyl shift) | Anionic, multi-step | Addition likely barrierless; the 1,2-shift TS is plausible | High |
| Diels–Alder (butadiene + ethylene, or similar) | Neutral pericyclic | Clean concerted TS expected. Barrier is qualitative only (about 10 kcal/mol class errors in the pericyclic benchmark) | Low (geometry), medium (energy) |
| Epoxide, basic (RO⁻/HO⁻ attack) | Anionic SN2 | Clean TS expected | Medium |
| Epoxide, acidic (protonated epoxide + H₂O) | Cationic | TS may collapse (protonated epoxide opens spontaneously) depending on substituents. Protonation and deprotonation are proton transfers | High |
| Carbonyl addition (CN⁻/BH₄⁻/RO⁻ + C=O) | Anionic | Strong anionic nucleophiles may add without a barrier in a continuum. Alkoxide protonation is a proton transfer | Medium–high |

Practical mitigations (inference):
- Use ALPB with the textbook solvent and `bar1mol` for any free-energy labels.
- Raise the electronic temperature (`--etemp`, a documented xtb flag) only to rescue SCF convergence near bond-breaking.
- Always check for exactly one imaginary frequency.
- Cross-check suspicious steps with g-xTB single points or a PySCF DFT single point at stationary points. Keep the displayed energies qualitative.

### Gaps
- No GFN2 benchmarks found for halide SN2/E2 barriers, carbocations, bromonium ions or organoboranes.
- No GMTKN55 barrier-subset (BH76, BHPERI) numbers for GFN2 retrieved.
- g-xTB's barrier-subset numbers and its ALPB support in the v2.0.x binaries are not stated in the release notes.

---

## 6. Does xtb write Wiberg bond orders for every single point? Does tblite's Python API expose them? What do ~150 single points per step cost?

### Takeaway
**Yes.**
- xtb prints Wiberg bond orders (WBO) by default ("done by default") and writes a `wbo` file from every SCC calculation, compatible with `--namespace`.
- The documented `xtbout.json` contents (from `--json`) do not include WBOs.
- tblite's Python API returns `"bond-orders"` through `Result.get()`. Its ASE calculator does not list bond orders.
- For 10–30 atoms, 150 single points cost seconds in-process, or well under a minute via subprocess (estimate).

### Cited Findings
- **CLI flag.** `--wbo` "requests Wiberg bond order printout (done by default)" — [xtb command line](https://xtb-docs.readthedocs.io/en/latest/commandline.html).
- **Output files.** `wbo` "contains Wiberg bond order calculated in SCC, --namespace compatible". `--json` writes `xtbout.json`. `charges` holds Mulliken charges — [xtb man page](https://dokk.org/manpages/debian/12/xtb/xtb.1.en).
- **Default printout and JSON.**
  - GFN2 default single-point printout includes WBOs.
  - `$write json=true` writes `xtbout.json` "containing partial charges, cumulative atomic multipole moments, occupation number and orbtial energies".
  - Output can be redirected with `$write output file=…`.
  - Source: [xtb properties docs](https://xtb-docs.readthedocs.io/en/latest/properties.html).
- **Independent parsers.** An external project parses `xtbout.json` for energies, dipoles and charges, but reads WBOs from the `wbo` text file — [delfta xtb module](https://delfta.readthedocs.io/en/latest/_modules/delfta/xtb.html).
- **tblite Python API.**
  - `Result.get()` keys include `"energy"`, `"gradient"`, `"charges"`, `"bond-orders"`, `"dipole"`, `"orbital-energies"`, `"density-matrix"`, among others.
  - `Calculator(method, numbers, positions, charge=None, uhf=None, …)` with built-in "GFN2-xTB", "GFN1-xTB" and "IPEA1-xTB".
  - Solvation is added through `add('alpb-solvation', …)`.
  - Source: [tblite Python API](https://tblite.readthedocs.io/en/latest/api/python.html).
- **tblite ASE calculator.** Results are energy, energies, forces, stress, dipole and charges; bond orders are not listed — [tblite ASE](https://tblite.readthedocs.io/en/latest/users/ase.html).
- **xtb Hessian.**
  - "Vibrational frequency calculations are available only through two-sided numerical differentiation of analytical gradients".
  - `--ohess` optimises first.
  - A distorted `xtbhess.coord` is written along an imaginary mode.
  - `--bhess` (biased single-point Hessian) is recommended for non-equilibrium geometries.
  - Source: [xtb Hessian docs](https://xtb-docs.readthedocs.io/en/latest/hessian.html).
- **Timing anchor.** A 77-atom numerical GFN2 Hessian takes about 8 s on 4 threads — [arXiv:2408.08174](https://arxiv.org/pdf/2408.08174) (snippet).
- **Parallel runs.** `--namespace` names all files of a run, which allows parallel runs in one directory; `-P/--parallel` sets the number of parallel processes — [xtb command line](https://xtb-docs.readthedocs.io/en/latest/commandline.html).

### Inferences
- **Cost estimate.**
  - A two-sided numerical Hessian for 77 atoms needs about 6N = 462 gradients, so 8 s implies roughly 17 ms per GFN2 gradient at 77 atoms.
  - For 10–30 atoms, a single point plus WBO should take about 2–15 ms of compute.
  - **150 frames** then take about 1–3 s through tblite in-process. Through the xtb binary as 150 subprocesses, roughly 5–30 s, since process start and file I/O dominate.
  - These are estimates to measure on the i5-13450HX in week 1.
- **Implementation recommendation.**
  - Loop over the resampled IRC frames with one tblite `Calculator` per frame (or update positions), add ALPB with the same solvent as the path, and read the WBO matrix with `res.get("bond-orders")`. Check the API docs for position units.
  - Store the N×N WBO matrix per frame in the lesson JSON (sparse, keeping pairs above 0.05).
  - The xtb-binary alternative: run `xtb frame.xyz --gfn 2 --alpb water --chrg q --namespace fNNN` and parse `fNNN.wbo`.
- **Curved arrows.** Bond-electron tables from WBO differences need hysteresis thresholds, because WBOs at TS frames are fractional and solvent-dependent. Use the same charge, multiplicity and ALPB setting for every frame.

### Gaps
- No measured timing on the target laptop.
- I did not verify whether the tblite Python API accepts a previous result as an SCF guess (useful for speed along a path).

---

## 7. Which of PySCF, xtb, tblite, pysisyphus, autodE and RDKit install natively on Windows, and which need Linux/WSL? What is PySCF's official stance?

### Takeaway
- **PySCF officially does not support native Windows** ("You must use the Windows Subsystem for Linux").
- CREST has no Windows build, and pysisyphus is Linux-oriented.
- xtb (Windows zip, conda-forge win_64), tblite-python (conda-forge win-64), ASE (pure Python) and autodE (from source with a C++ compiler) can run natively.
- Because the chain needs PySCF and Linux-first tools, **run the whole compiler in WSL2 Ubuntu with conda-forge**.

### Cited Findings

| Package | Native Windows? | Evidence |
|---|---|---|
| PySCF | **No**: "PySCF is not supported natively on Windows. You must use the Windows Subsystem for Linux." The 2.14.0 (2026-07-18) wheels are Linux and macOS only | [PySCF install](https://pyscf.org/user/install.html), [PyPI](https://pypi.org/project/pyscf/#history) |
| xtb | **Yes (binary)**: Windows zip per release. The 6.7.1 Windows build is "6.7.1pre" "due to the deprecation of the C++ compiler". The conda-forge feedstock lists a win_64 build | [xtb releases](https://api.github.com/repos/grimme-lab/xtb/releases?per_page=6), [xtb feedstock](https://github.com/conda-forge/xtb-feedstock) |
| tblite / tblite-python | **Yes via conda-forge**: win-64 builds of tblite-python 0.7.0 for Python 3.11–3.15. The GitHub/PyPI wheels in the visible asset list are macOS and manylinux only | [tblite-python files](https://anaconda.org/conda-forge/tblite-python/files), [tblite releases](https://api.github.com/repos/tblite/tblite/releases?per_page=4), [tblite feedstock](https://github.com/conda-forge/tblite-feedstock) |
| autodE | **Partly**: "Installing autodE on Windows from source is… slightly more involved" (C++ compiler needed); WSL supported; v1.4.0 fixed xTB tests on Windows | [autodE install](https://duartegroup.github.io/autodE/install.html), [releases](https://api.github.com/repos/duartegroup/autodE/releases?per_page=8) |
| pysisyphus | **Undocumented / Linux-oriented**: no OS classifiers, Nix flake, xtb expected on `$PATH` | [PyPI](https://pypi.org/project/pysisyphus/#history), [README](https://github.com/eljost/pysisyphus), [install](https://pysisyphus.readthedocs.io/en/latest/installation.html) |
| CREST | **No**: conda-forge builds for linux_64, linux_aarch64, linux_ppc64le, osx_64 and osx_arm64 only; GitHub assets are Ubuntu builds | [crest feedstock](https://github.com/conda-forge/crest-feedstock), [CREST releases API](https://api.github.com/repos/grimme-lab/crest/releases?per_page=4) |
| ASE | **Yes**: pure-Python wheel `ase-3.29.0-py3-none-any.whl` | [ASE PyPI](https://pypi.org/project/ase/#history) |
| g-xTB | **Yes (binary)**: "statically linked binaries for Linux, Windows, and ARM-based macOS" (v2.0.0); x86-64 macOS added in v2.0.1 | [g-xtb releases](https://api.github.com/repos/grimme-lab/g-xtb/releases?per_page=4) |
| RDKit | Not re-verified this session (widely distributed for Windows via PyPI/conda-forge; general knowledge) | — |

### Inferences
- **Recommended set-up:**
  - WSL2 Ubuntu with a single miniforge environment from conda-forge: python, rdkit, xtb, tblite-python, ase, sella, geometric, pyscf, crest, plus pysisyphus via pip.
  - Keep working directories on the WSL ext4 filesystem rather than `/mnt/c` for I/O speed (general WSL behaviour, not verified here).
  - Export lesson JSON to a Windows-visible folder for Unity and three.js.
- **Native Windows is possible only for a reduced chain** (RDKit + tblite + ASE + Sella). It loses PySCF and CREST, so it is not worth maintaining two environments in a 12-week project.

### Gaps
- Sella and geomeTRIC Windows wheels/tests: not checked.
- RDKit Windows packages: not re-verified.

---

## 8. RDKit: 3D structures from atom-mapped SMILES with atom maps preserved; accuracy of rdCIPLabeler versus legacy stereo perception

### Takeaway
- rdCIPLabeler is documented as "an accurate CIP rules implementation" ("a true CIP ranking"). It is a port of John Mayfield's *centres*, following Hanson et al. 2018, new since 2020.09 and still receiving fixes in the 2026 releases. Use it for the CIP labels shown to students. I found no quantitative head-to-head comparison with the legacy labeller.
- Atom maps can drive a consistent atom ordering between reactant and product complexes. That ordering is mandatory for `xtb --path`, NEB/GS and IRC end-point matching. Hydrogens and force-field coverage need explicit handling (MMFF94 has no standard boron parameters).

### Cited Findings
- **rdCIPLabeler docs.**
  - "Module containing a function to assign stereochemical labels based on an accurate CIP rules implementation", a port of the *centres* code.
  - Citation: Hanson et al., *J. Chem. Inf. Model.* 2018, 58, 1755–1765.
  - `AssignCIPLabels` is a "New implementation of Stereo assignment using a true CIP ranking".
  - `maxRecursiveIterations` protects against "pseudo-infinite recursion for highly symmetrical structures"; "Most structures require fewer than 10,000 recursive comparisons".
  - Source: [rdCIPLabeler docs](https://www.rdkit.org/docs/source/rdkit.Chem.rdCIPLabeler.html).
- **RDKit 2020.09 release.** Introduced "a new, much more accurate, algorithm… for calculating CIP labels on atoms and bonds" — [Zenodo 2020_09_1b1](https://zenodo.org/records/4082929) (snippet).
- **2026 releases.**
  - Release_2026_09_1 (2026-10-03): "CIP labeler: fix Mancude calculation" and "CIP labeler: some bug fixing and refactoring".
  - Release_2026_03_6 (2026-08-28): "CIPLabeler: backport 'recent' fixes".
  - 2026_09_1 also changes `MolToSmiles`: with `canonical=false` and `ignoreAtomMapNumbers=true`, atom map numbers are no longer stripped.
  - Source: [RDKit releases API](https://api.github.com/repos/rdkit/rdkit/releases?per_page=4).
- **MMFF94 coverage.**
  - Atom types cover H, C, N, O, F, Si, P, S, Cl, Br, I plus common ions — [Open Babel MMFF94 docs](https://open-babel.readthedocs.io/en/latest/Forcefields/mmff94.html) (snippet).
  - OpenEye describes a separate *extension* of MMFF94 for tricoordinate boron, which implies boron is not in the standard set — [OpenEye OMEGA TK 2.4.5 notes](https://docs.eyesopen.com/toolkits/cpp/omegatk/releasenotes/version2_4_5.html) (snippet).
  - A KNIME user reports MMFF94 "Force field creation failed" for borate-containing BODIPY while UFF works — [KNIME forum](https://forum.knime.com/t/geometry-optimisation-fails-with-mmff94/21585) (snippet).
- **RDKit's MMFF paper:** [Tosco, Stiefl, Landrum 2014](https://api.crossref.org/works?filter=doi:10.1063/5.0197592,doi:10.1186/s13321-014-0037-3).

### Inferences
Recipe for atom-mapped reaction SMILES → paired 3D geometries (not documented as a single RDKit feature; based on standard RDKit behaviour):
1. Split the reaction SMILES and parse reactant and product sides separately with sanitization. Check that every heavy atom has a map number and that the map numbers are the same on both sides.
2. `Chem.AddHs`. New H atoms carry no map number, so assign maps to H by matching each H to its mapped heavy-atom neighbour. Moving H atoms (proton transfers, hydroboration H) must be mapped by hand in the curated SMILES, using explicit `[H:n]` atoms.
3. Renumber atoms so that index order equals map-number order on both sides (`Chem.RenumberAtoms`). This gives xtb, pysisyphus and ASE identical atom order.
4. Embed with ETKDGv3 using a fixed random seed.
   - For multi-fragment complexes, embed the combined molecule (disconnected fragments) or place fragments by hand at about 3–4 Å along the attack direction (e.g., backside for SN2, anti-periplanar for E2).
   - Then optimise with MMFF94 if `MMFFHasAllMoleculeParams` is true, otherwise with UFF (boron, possibly bromonium).
   - Finally re-optimise with GFN2-xTB/ALPB, which is what matters.
5. Before interpolation, align the product onto the reactant (Kabsch on mapped atoms) to avoid rotation artefacts in NEB/GS.
6. Assign CIP with `rdCIPLabeler.AssignCIPLabels` from the 3D geometry (`AssignStereochemistryFrom3D` first) at the reactant, product and TS-adjacent IRC frames. Show labels only on true stereocentres (sp³ minima), not at the TS.

### Gaps
- No RDKit documentation was retrieved on atom-map preservation through `AddHs`/`EmbedMolecule`; the recipe above is inference.
- No quantitative accuracy comparison of new and legacy CIP labelling was found.
- Whether MMFF94 can type a bromonium cation was not verified.

---

## 9. Strategies for steps without a clean TS in implicit solvent (proton transfers, SN1 ionization, ion capture)

### Takeaway
The literature uses five approaches:
- Explicit microsolvation inside a continuum (cluster–continuum), which can turn a barrierless continuum curve into a located TS.
- Constrained or relaxed coordinate scans with qualitative labelling.
- Explicit-solvent dynamics when ion pairs and solvent cages matter.
- Treating thermodynamically favourable heteroatom proton transfers as fast (diffusion-controlled) or modelling them through explicit water bridges.
- Choosing a mechanistic variant that does have a TS (e.g., the 2Br₂/Br₃⁻ bromination pathway).

For OrgoXR, scans plus optional small explicit clusters (CREST QCG) are the only options within budget.

### Cited Findings
- **SN1, t-BuCl.** A continuum-only model of stretching C–Cl gives no real TS; at least 13 explicit waters are needed; a 16-water cluster in a continuum cavity "allows really easy transition state location" — [Rzepa blog](https://www.ch.imperial.ac.uk/rzepa/blog/?p=1135), [Rzepa blog 63](https://www.ch.ic.ac.uk/rzepa/blog/?p=63) (snippet; not peer-reviewed).
- **Borderline SN1–SN2 (isopropyl chloride).** Explicit clusters plus implicit solvent give a loose-SN2 mechanism with nucleophilic solvent assistance; barriers near 21 kcal/mol for larger clusters; nine waters from Monte Carlo configurations sufficient — [de Andrade et al., RSC Adv. 2024](https://pubs.rsc.org/en/content/articlepdf/2024/ra/d4ra00066h) (snippet).
- **Solvent cage.** In explicit-solvent QM/MM dynamics, the intimate ion pair "is the result of the solvent cage" and without the cage a free carbocation forms — [Schaefer, Mallavia, Ess, Chem. Sci. 2025](https://pubs.rsc.org/en/content/articlehtml/2025/sc/d5sc05616k) (snippet).
- **Cluster–continuum model** for ionic solvation free energies — [Pliego & Riveros 2001](https://doi.org/10.1021/jp004192w) (metadata verified via [Crossref](https://api.crossref.org/works?filter=doi:10.1039/d4ra00066h,doi:10.1039/d5sc05616k,doi:10.1021/jp004192w,doi:10.1002/anie.196400011,doi:10.1021/acs.jctc.9b00143)).
- **Automated explicit solvation at xTB/GFN-FF level** (CREST QCG) — [Spicher et al. 2022](https://doi.org/10.1021/acs.jctc.2c00239) (metadata verified via [Crossref](https://api.crossref.org/works?filter=doi:10.7717/peerj-pchem.15,doi:10.1021/acs.jctc.9b01266,doi:10.1002/wcms.1493,doi:10.1021/acs.jctc.1c00471,doi:10.1021/acs.jctc.2c00395,doi:10.1021/acs.jcim.8b00324,doi:10.1063/1.4952956,doi:10.1021/acs.jctc.2c00239)).
- **Proton-transfer kinetics:** classic treatment as near diffusion-controlled elementary steps — [Eigen 1964](https://doi.org/10.1002/anie.196400011) (metadata verified; content from general knowledge).
- **Hybrid explicit/implicit models for an excess proton.** Proton "rattling" pathways appear only when symmetric explicit shells and implicit bulk solvent are both present — [PCCP 2019, issue 40](https://pubs.rsc.org/en/content/articlelanding/2019/cp/c9cp03827b) (snippet).
- **Bromination.**
  - 2Br₂ (bromonium/Br₃⁻ ion pairs) is strongly favoured over 1Br₂, and PCM results resemble the gas phase — [Islam & Poirier](https://researchers.mq.edu.au/en/publications/addition-reaction-of-adamantylideneadamantane-with-br-2-and-2br2-/) (snippet).
  - For alkynes, the 2:1 Br₂ pathway is more realistic in solution — [istina.msu.ru](https://istina.msu.ru/publications/article/562177/) (snippet).
  - For ethylene, a Br₃⁻-forming TS of about 7 kcal/mol was found in a DCM continuum — [Rzepa blog 7964](https://www.ch.imperial.ac.uk/rzepa/blog/?p=7964) (snippet; not peer-reviewed).
- **Acid-catalysed epoxide opening** is modelled as water attacking the *protonated* epoxide (SN2), so protonation is a separate proton-transfer step — [Hansen et al. 2020](https://pure.uj.ac.za/en/publications/regioselectivity-of-epoxide-ring-openings-via-ssubnsub2-reactions/) (snippet).
- **Constrained optimisation in the tooling.**
  - xtb accepts distance constraints through an xcontrol input passed with `--input` (autodE writes `distance: i, j, d` entries) — [autodE XTB.py](https://github.com/duartegroup/autodE/blob/master/autode/wrappers/XTB.py), [xtb command line](https://xtb-docs.readthedocs.io/en/latest/commandline.html).
  - autodE ships 1D and 2D PES-scan tutorials — [tutorials](https://github.com/duartegroup/autodE/tree/master/examples/tutorials).

### Inferences
OrgoXR recipe for each step type (inference):
- **SN1 ionization (C–X heterolysis):**
  - Relaxed 1D scan of r(C–X) from equilibrium to about 4 Å in 0.1 Å steps at GFN2/ALPB, with closed-shell singlet and charge 0.
  - Each point is a constrained optimisation; about 30 points give the frames, densified by spline.
  - Label `"path_type": "constrained_scan", "energy": "qualitative"`. Optionally add 3–6 explicit waters (CREST QCG or hand placement) around the leaving group as a "microsolvated" variant. A TS may then appear, but cluster conformations dominate the energetics.
- **Carbocation capture** (t-Bu⁺ + H₂O or Br⁻; bromonium opening if it has no TS): scan r(C–Nu) from about 3.5 Å inwards. Barrierless curves are fine to show as "no barrier in solution model".
- **Proton transfers** (oxonium deprotonation, epoxide protonation, alkoxide protonation):
  - Either a linear-synchronous-transit-style constrained scan of the antisymmetric coordinate d(O–H) − d(H–O′), with one explicit water as acceptor or donor.
  - Or the textbook convention: show as a fast step with no computed barrier, citing Eigen-type diffusion control.
- **Br₂ addition:**
  - Teach the textbook 1:1 bromonium, but compute either the 2Br₂ variant (bromonium/Br₃⁻) or a scan from the π-complex.
  - Mark the energetics as model-dependent. The anti attack of Br⁻ (or Br₃⁻) on the bromonium is a normal TS + IRC case.
- **Acidic epoxide opening:** protonation (proton-transfer scan) → water attack on the protonated epoxide (TS + IRC if the protonated epoxide is a minimum in ALPB; otherwise a scan) → deprotonation (proton transfer).
- **Recording.** Every scan frame stores the constrained coordinate and the energy so the client can scrub it exactly like an IRC.

### Gaps
- No peer-reviewed tert-butyl halide cluster–continuum study at GFN2-xTB level was found.
- No automated tool was found that decides "no TS → scan" by itself; this logic must be written in the OrgoXR compiler.

---

## 10. Recommended pipeline with fallbacks and expected laptop runtimes (10–30 atoms)

### Takeaway
Run everything in WSL2 Ubuntu with conda-forge, using a primary chain, three fallbacks, and scans for steps without a TS:
- **Primary chain:** RDKit (mapped, renumbered, embedded) → GFN2-xTB/ALPB pre-optimisation (xtb or tblite) → **pysisyphus** (growing string or NEB → RS-P-RFO TS with exact xtb Hessians → EulerPC IRC → endopt) → frequency check → arc-length resampling to 150 frames → tblite WBO per frame → PySCF density on keyframes.
- **Fallback 1:** ASE CI-NEB + tblite → **Sella** TS + Sella IRC (maintained, in-process).
- **Fallback 2:** geomeTRIC (NEB/TS/IRC via its ASE engine).
- **Fallback 3:** `xtb --path` estimated TS as a seed.
- **No-TS steps:** constrained scans (section 9).
- **Expected compute:** about 5–30 min per elementary step and a few CPU-hours for the whole 8-reaction set. Human set-up and debugging, not CPU, are the bottleneck.

### Cited Findings
- **Building blocks verified above:**
  - pysisyphus TS optimisers, IRC integrators and xtb `--alpb` passthrough — [TS docs](https://pysisyphus.readthedocs.io/en/latest/tsoptimization.html), [IRC docs](https://pysisyphus.readthedocs.io/en/latest/irc.html), [XTB.py](https://github.com/eljost/pysisyphus/blob/master/pysisyphus/calculators/XTB.py).
  - ASE + tblite CI-NEB at scale (945/1,073 converged) — [Darouich et al.](https://arxiv.org/html/2507.16521v1).
  - Sella IRC (2.5.0/2.6.0 notes) — [Sella releases](https://api.github.com/repos/zadorlab/sella/releases?per_page=4).
  - geomeTRIC IRC/NEB (1.1, 1.1.1) — [geomeTRIC releases](https://api.github.com/repos/leeping/geomeTRIC/releases?per_page=4).
  - `xtb --path` estimated TS — [xtb path docs](https://xtb-docs.readthedocs.io/en/latest/path.html).
  - tblite bond orders — [tblite API](https://tblite.readthedocs.io/en/latest/api/python.html).
  - PySCF on WSL — [PySCF install](https://pyscf.org/user/install.html).
- **`xtb --path` caveats:**
  - Trial paths differ greatly in barrier height (116.09 vs 12.52 kcal/mol in the doc example).
  - It "might not be as reliable for more difficult reaction paths" than NEB or GSM.
  - Settings are "somewhat system dependent".
  - The example ended with "terminated because max. # cycles reached".
  - Source: [xtb path docs](https://xtb-docs.readthedocs.io/en/latest/path.html).
- **Timing anchors:** 77-atom GFN2 Hessian ≈ 8 s on 4 threads — [arXiv:2408.08174](https://arxiv.org/pdf/2408.08174) (snippet). Small-molecule SPH example ≈ 0.06 min CPU — [xtb Hessian docs](https://xtb-docs.readthedocs.io/en/latest/hessian.html).

### Inferences

**Pipeline, step by step:**
1. **Curate.** For each elementary step, write an atom-mapped reaction SMILES with explicit mapped H where H moves, plus charge, multiplicity and ALPB solvent (e.g., water for SN1/epoxide/carbonyl hydration; CH₂Cl₂ or CHCl₃ for Br₂; THF for hydroboration; methanol or ethanol for SN2/E2).
2. **RDKit.** Parse, AddHs, map H, renumber, ETKDGv3, MMFF or UFF, then reactant-complex and product-complex geometries with identical atom order (section 8).
3. **Conformers (optional).** Use a few RDKit conformers optimised at GFN2/ALPB. Run CREST only where flexible chains matter. For 10–30-atom textbook molecules, CREST is usually unnecessary.
4. **End points.** GFN2-xTB/ALPB optimisation of reactant and product complexes, then a frequency check (no imaginary modes).
5. **Path and TS guess.** pysisyphus growing string (or NEB with about 10–16 images) at GFN2/ALPB. If it fails or stalls, try (a) ASE CI-NEB + tblite or (b) `xtb --path`.
6. **TS optimisation.** pysisyphus `rsprfo` with `hessian_init: calc` and `hessian_recalc: 1` (cheap at xTB), then `do_hess`. Accept only if there is exactly one imaginary mode and its displacement vector involves the mapped forming and breaking bonds. Fallback: Sella on the same guess.
7. **IRC.** pysisyphus EulerPC in both directions, plus `endopt`. Accept if the end-point bond graph (WBO > 0.5 or distance criteria) matches the curated reactant and product graphs; this is the "IRC connects R and P" KPI. Fallback: Sella IRC.
8. **Resample.** Join the backward-reversed and forward branches, then spline-interpolate in Cartesian coordinates at equal arc length (mass-weighted) to exactly 150 frames, with a keyframe at the TS. IRC point counts vary with the step length (pysisyphus `displ_length` default 0.1 √amu·bohr), so resampling is required.
9. **Per-frame properties.** One tblite GFN2/ALPB single point per frame gives energy, Mulliken charges and the WBO matrix, stored in the lesson JSON.
10. **Keyframe densities.** PySCF in WSL for about 3–5 keyframes per step (reactant, TS, product, plus mid-points). DFT cost dominates here, so choose the functional and basis deliberately; that is a separate study.
11. **No-TS steps.** Constrained scans and microsolvated variants (section 9), stored with the same frame format and a `"qualitative_scan"` flag.

**Expected runtimes** on a recent laptop CPU, 4–8 threads, GFN2/ALPB, 10–30 atoms. These are estimates scaled from the anchors above; measure them in week 1.

| Stage | Estimate |
|---|---|
| Single point (+ WBO) | about 2–15 ms compute, plus about 20–100 ms per call if launched as an xtb subprocess |
| 150 WBO single points | about 1–3 s in-process (tblite); about 5–30 s via the xtb binary |
| Numerical Hessian (6N gradients) | about 0.3–3 s |
| End-point optimisations (2×) | seconds to about 1 min |
| Growing string or NEB (10–16 images) | about 1–15 min, dominated by per-image subprocess overhead in pysisyphus |
| TS optimisation (RS-P-RFO, Hessian every cycle, 10–50 cycles) | about 0.5–3 min |
| IRC both directions + endopt | about 1–10 min |
| Relaxed scan (30–40 constrained optimisations) | about 1–5 min |
| CREST conformer search (only if used) | minutes to tens of minutes |
| **Per elementary step (clean TS)** | **about 5–30 min** |
| **8 reactions (about 15–20 steps incl. scans)** | **a few CPU-hours in total**; human iteration dominates |

**Schedule check against the proposal:**
- **SN2 by week 2 (8 Nov 2026):** feasible with the pysisyphus chain if WSL2 + conda is set up in the first 2–3 days.
- **All 8 reactions by week 6:** feasible only with the KPI restated (section 11). The risky steps are SN1, Br₂ addition, hydroboration oxidation and acidic epoxide opening.

### Gaps
- No laptop-specific measurements exist yet.
- The DFT cost of PySCF densities on keyframes is outside this note's evidence base.

---

## 11. Proposal claims that need correction (based on the project context provided)

### Takeaway
The main corrections:
- autodE cannot provide TS + IRC with GFN2-xTB alone.
- pysisyphus is declared unmaintained.
- "IRC that connects R and P for all 8 reactions" is chemically impossible for several required steps in implicit solvent.
- MMFF cannot handle boron.
- PySCF needs WSL.
- "Implicit solvent" should name ALPB explicitly.
- Reference [10]'s title is truncated.

### Cited Findings
1. **"TS search and IRC with autodE or pysisyphus using GFN2-xTB."**
   - autodE's high-level method must be ORCA, G09, NWChem, G16 or QChem — [methods.py](https://github.com/duartegroup/autodE/blob/master/autode/methods.py).
   - autodE has no IRC; it uses a quick reaction coordinate check — [issue #259](https://github.com/duartegroup/autode/issues/259) (snippet).
   - Correct to: "TS optimisation and IRC with pysisyphus (primary) or ASE/Sella (fallback) at GFN2-xTB/ALPB; autodE optional for TS guesses only."
2. **"pysisyphus" as a supported dependency.** The author writes "Consider pysisyphus to be unmaintained" (left academia Nov 2024); the latest release is 1.0.0 (2025-08-31); licence GPL-3.0 — [README](https://github.com/eljost/pysisyphus), [PyPI](https://pypi.org/project/pysisyphus/#history). State the pinning and fallback plan.
3. **"Implicit solvent" (unspecified).**
   - xtb's primary model is ALPB (≥6.3.3), with GBSA as "legacy"; `bar1mol` is recommended for production — [xtb docs](https://xtb-docs.readthedocs.io/en/latest/gbsa.html).
   - autodE's xtb solvent is GBSA only — [config.py](https://github.com/duartegroup/autodE/blob/master/autode/config.py).
   - Write "GFN2-xTB with the ALPB implicit solvation model [Ehlert et al. 2021]".
4. **"All 8 core reactions compiled with an IRC that connects reactant and product by week 6."**
   - SN1 ionization and carbocation capture typically have no TS in a continuum — [Rzepa](https://www.ch.imperial.ac.uk/rzepa/blog/?p=1135), [RSC Adv. 2024](https://pubs.rsc.org/en/content/articlepdf/2024/ra/d4ra00066h) (snippets).
   - Acidic epoxide opening and carbonyl additions contain proton transfers, and Br₂ addition may require 2Br₂ — [Hansen 2020](https://pure.uj.ac.za/en/publications/regioselectivity-of-epoxide-ring-openings-via-ssubnsub2-reactions/), [Islam & Poirier](https://researchers.mq.edu.au/en/publications/addition-reaction-of-adamantylideneadamantane-with-br-2-and-2br2-/) (snippets).
   - Restate as: "every elementary step that is a first-order saddle point in GFN2-xTB/ALPB has a verified TS (one imaginary mode) and an IRC whose end points match the mapped R/P graphs; all other steps are delivered as labelled constrained scans."
5. **"RDKit 3D structures (ETKDG + MMFF)" for all reactions.** MMFF94's standard atom types do not include boron; boron needs an extension or UFF fallback — [Open Babel MMFF94](https://open-babel.readthedocs.io/en/latest/Forcefields/mmff94.html), [OpenEye notes](https://docs.eyesopen.com/toolkits/cpp/omegatk/releasenotes/version2_4_5.html), [KNIME report](https://forum.knime.com/t/geometry-optimisation-fails-with-mmff94/21585) (snippets). Hydroboration (BH₃, R₃B) therefore needs "MMFF where parameters exist, else UFF, then GFN2-xTB".
6. **PySCF on the Windows 11 laptop.** "PySCF is not supported natively on Windows. You must use the Windows Subsystem for Linux" — [PySCF install](https://pyscf.org/user/install.html). CREST also has no Windows build — [crest feedstock](https://github.com/conda-forge/crest-feedstock). State that the whole compiler runs in WSL2.
7. **"Wiberg bond orders per frame."**
   - Correct in principle, but the source should be stated: the xtb `wbo` file (the documented JSON contents lack WBO) or tblite `Result.get("bond-orders")`.
   - pysisyphus does not parse WBOs.
   - Sources: [xtb man page](https://dokk.org/manpages/debian/12/xtb/xtb.1.en), [xtb properties](https://xtb-docs.readthedocs.io/en/latest/properties.html), [tblite API](https://tblite.readthedocs.io/en/latest/api/python.html), [pysisyphus XTB.py](https://github.com/eljost/pysisyphus/blob/master/pysisyphus/calculators/XTB.py).
8. **"~150 frames per elementary step" from the IRC.** The number of IRC points depends on the step length (default `displ_length` 0.1 √amu·bohr) — [pysisyphus IRC docs](https://pysisyphus.readthedocs.io/en/latest/irc.html). The 150 frames must come from resampling or interpolation, and the proposal should say so.
9. **"Energies are presented as qualitative."** Correct and necessary. Back it with numbers: mean barrier errors of about 10 kcal/mol (Transition1x) and an 11 kcal/mol MAE on pericyclic cascades — [Darouich](https://arxiv.org/html/2507.16521v1), [Casetti](https://arxiv.org/html/2507.10400v2). Competing-pathway orderings (SN2 vs E2, regiochemistry) should not be "derived" from GFN2 energies; take them from textbook or experiment.
10. **"Free/open-source software only."**
    - If ORCA (NEB-TS) or Gaussian appears anywhere: ORCA is free for academics but proprietary, distributed by FACCTs — [FACCTs](https://www.faccts.de/orca-6-1-1/).
    - YARP has a non-commercial clause — [YARP LICENSE](https://github.com/Savoie-Research-Group/yarp/blob/master/LICENSE.md).
    - geomeTRIC has a no-AI-training clause — [geomeTRIC LICENSE](https://github.com/leeping/geomeTRIC/blob/master/LICENSE).
11. **"Hydroboration (and possibly the oxidation step)."** The oxidation involves anionic HOO⁻ addition, a 1,2-alkyl shift and hydrolysis with proton transfers. Mark it "stretch / qualitative" (inference based on the anion and proton-transfer findings in sections 5 and 9).
12. **Acidic epoxide opening described as "SN1-like".** A DFT analysis models both acidic and basic openings as SN2, with regioselectivity under acid controlled by strain — [Hansen 2020](https://pure.uj.ac.za/en/publications/regioselectivity-of-epoxide-ring-openings-via-ssubnsub2-reactions/) (snippet). Use "borderline SN2 on the protonated epoxide".
13. **Reference [10]'s title is truncated.** See section 12.

### Inferences
- **Tools cited without versions.** If the proposal cites xtb or tblite without versions, pin and cite xtb 6.7.1 (2024-07-23), tblite 0.7.0 (2026-07-13), RDKit 2026_09_1 (2026-10-03), PySCF 2.14.0 (2026-07-18), pysisyphus 1.0.0 (2025-08-31) and Sella 2.6.0 (2026-09-09). These are the versions current as of 25 Oct 2026.
- **Possible upgrade.** Mention g-xTB as an optional cross-check only. It is a preliminary release (v2.0.1, 2026-05-14).

### Gaps
- The proposal text itself was not available, so other wording-level claims could not be checked.

---

## 12. Reference-verification table (proposal refs [10]–[13], [16])

### Takeaway
[11], [12], [13] and [16] are correct; add DOIs. [10] has a **minor error**: the title is truncated and the official title uses an em dash. No reference is missing or has a major error.

### Cited Findings

| Ref | As written | Status | Problem | Corrected citation (IEEE) | DOI |
|---|---|---|---|---|---|
| [10] | Bannwarth, Ehlert, Grimme, "GFN2-xTB: An accurate and broadly parametrized self-consistent tight-binding quantum chemical method," JCTC 15(3) 1652–1671, 2019 | **Minor error** | Title truncated: missing "…with multipole electrostatics and density-dependent dispersion contributions". The official title uses "GFN2-xTB—An…" (em dash), not a colon. Authors, volume, issue, pages and year are correct | C. Bannwarth, S. Ehlert, and S. Grimme, "GFN2-xTB—An accurate and broadly parametrized self-consistent tight-binding quantum chemical method with multipole electrostatics and density-dependent dispersion contributions," *J. Chem. Theory Comput.*, vol. 15, no. 3, pp. 1652–1671, 2019, doi: 10.1021/acs.jctc.8b01176. | [10.1021/acs.jctc.8b01176](https://doi.org/10.1021/acs.jctc.8b01176) |
| [11] | Young, Silcock, Sterling, Duarte, "autodE: Automated calculation of reaction energy profiles, application to organic and organometallic reactions," Angew. Chem. Int. Ed. 60(8) 4266–4274, 2021 | **Correct** (punctuation only) | The official title uses an em dash before "Application". All bibliographic fields match. Crossref "issued" is 2020 (online), print 2021 | T. A. Young, J. J. Silcock, A. J. Sterling, and F. Duarte, "autodE: Automated calculation of reaction energy profiles—Application to organic and organometallic reactions," *Angew. Chem. Int. Ed.*, vol. 60, no. 8, pp. 4266–4274, 2021, doi: 10.1002/anie.202011941. | [10.1002/anie.202011941](https://doi.org/10.1002/anie.202011941) |
| [12] | Steinmetzer, Kupfer, Gräfe, "pysisyphus: Exploring potential energy surfaces in ground and excited states," Int. J. Quantum Chem. 121(3) e26390, 2021 | **Correct** | None (Crossref "issued" 2020 = online first; print 2021) | J. Steinmetzer, S. Kupfer, and S. Gräfe, "pysisyphus: Exploring potential energy surfaces in ground and excited states," *Int. J. Quantum Chem.*, vol. 121, no. 3, Art. no. e26390, 2021, doi: 10.1002/qua.26390. | [10.1002/qua.26390](https://doi.org/10.1002/qua.26390) |
| [13] | "RDKit: Open-source cheminformatics. [Online]. Available: https://www.rdkit.org" | **Correct** (web citation) | Not an error, but no version or access date. Recommend citing the version actually used, e.g. Release 2026_09_1 (2026-10-03), plus the Zenodo archive record | RDKit: Open-source cheminformatics, Release 2026_09_1, 2026. [Online]. Available: https://www.rdkit.org (accessed 25 Oct 2026). Zenodo record: https://zenodo.org/record/591637 | Zenodo concept record [591637](https://zenodo.org/record/591637) (the corresponding DOI string 10.5281/zenodo.591637 is inferred from the record number, not opened) |
| [16] | Q. Sun et al., "Recent developments in the PySCF program package," J. Chem. Phys. 153(2) 024109, 2020 | **Correct** | None | Q. Sun *et al.*, "Recent developments in the PySCF program package," *J. Chem. Phys.*, vol. 153, no. 2, Art. no. 024109, 2020, doi: 10.1063/5.0006074. | [10.1063/5.0006074](https://doi.org/10.1063/5.0006074) |

- **Metadata sources:**
  - Crossref, all four journal DOIs — [Crossref query](https://api.crossref.org/works?filter=doi:10.1021/acs.jctc.8b01176,doi:10.1002/anie.202011941,doi:10.1002/qua.26390,doi:10.1063/5.0006074&select=DOI,title,author,container-title,volume,issue,page,article-number,published-print,published-online,issued).
  - RDKit release date — [RDKit releases API](https://api.github.com/repos/rdkit/rdkit/releases?per_page=4).
  - Zenodo record — [Zenodo](https://zenodo.org/record/591637) (snippet: "Published May 29, 2026").

**Suggested additional references** (all metadata verified via Crossref above):
- ALPB: Ehlert et al. 2021, DOI 10.1021/acs.jctc.1c00471.
- Sella: Hermes et al. 2022, DOI 10.1021/acs.jctc.2c00395.
- geomeTRIC: Wang & Song 2016, DOI 10.1063/1.4952956.
- CREST 3: Pracht et al. 2024, DOI 10.1063/5.0197592.
- CREST QCG: Spicher et al. 2022, DOI 10.1021/acs.jctc.2c00239.
- xTB review: Bannwarth et al. WIREs, DOI 10.1002/wcms.1493.
- CIP algorithm: Hanson et al. 2018, DOI 10.1021/acs.jcim.8b00324.
- RDKit MMFF: Tosco et al. 2014, DOI 10.1186/s13321-014-0037-3.
- Cluster–continuum: Pliego & Riveros 2001, DOI 10.1021/jp004192w.
- xTB TS benchmarks: Rasmussen & Jensen 2020, DOI 10.7717/peerj-pchem.15; Dohm et al. 2020, DOI 10.1021/acs.jctc.9b01266.

### Inferences
- If the proposal uses IEEE style, sentence-case titles are acceptable. The [10] fix is about completeness, not case.

### Gaps
- The exact RDKit version the team will use is unknown, so the [13] version string is a placeholder recommendation.
