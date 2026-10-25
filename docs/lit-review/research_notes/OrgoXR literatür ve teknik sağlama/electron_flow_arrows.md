# Electron-flow (curved-arrow) notation for OrgoXR: deriving arrows from electronic structure and bond-electron bookkeeping, timing them on the IRC, and checking student arrows

*How these notes were built (25 Oct 2026):* I checked bibliographic data against Crossref, abstracts against OpenAlex and Europe PMC, and licences against the GitHub API. Labels used below:
- **(snippet)**: seen only in a search-engine summary; I did not open the page.
- **(title-level)**: only the metadata was confirmed, not the content.
- **(est.)**: my own estimate, not a measurement.
- **(unverified)**: could not be confirmed.

There is one top-level section per key question or deliverable.

---

## 1. Annotated sources: which works anchor each method?

### Takeaway
About 60 sources cover the whole question. Each was checked, and none is invented. Four groups matter most:
- **First-principles arrows:** Knizia & Klein (2015) and Klein & Knizia (2018) for intrinsic bond orbitals (IBOs); Krokidis/Noury/Silvi (1997) and Andrés et al. (2016, 2017) for the electron localization function (ELF) with Bonding Evolution Theory (BET).
- **Bond-order and reaction-path timing:** Moyano et al. (1989), Lendvay (1989, 1994), Kraka & Cremer (2010) for the unified reaction valley approach (URVA), and Politzer/Toro-Labbé for the reaction force.
- **Matrix and arrow bookkeeping:** Dugundji & Ugi (1973), Herges (1994), Bradshaw et al. (2019), the mech-USPTO-31K dataset (2024) and FlowER (2025).
- **Grading and education:** Pearson Mastering's evaluator documentation, EPOCH/ACE, OrgChem101, and the student-error studies by Flynn and by Bodner.

### Cited Findings
**A. First-principles electron flow (orbitals and wavefunctions)**
- **Knizia & Klein (2015).** *Angew. Chem. Int. Ed.* 54(18), 5518–5522. Introduces the method that the proposal cites as [15]. The bond rearrangements that curly arrows express can be seen directly in ab initio calculations as smooth transformations of IBOs along the reaction coordinate. The authors argue this gives curly arrows a physical basis. — [doi:10.1002/anie.201410637](https://doi.org/10.1002/anie.201410637)
- **Knizia (2013).** "Intrinsic Atomic Orbitals: An Unbiased Bridge between Quantum Theory and Chemical Concepts", *J. Chem. Theory Comput.* 9(11), 4834–4843. Defines intrinsic atomic orbitals (IAOs) and IBOs. It is the method reference that PySCF's IBO module cites. — [doi:10.1021/ct400687b](https://doi.org/10.1021/ct400687b); [arXiv:1306.6884](https://arxiv.org/pdf/1306.6884)
- **Klein & Knizia (2018).** "cPCET versus HAT…", *Angew. Chem. Int. Ed.* 57(37), 11913–11917. Open access. Gives the most explicit published description of the IBO-along-IRC protocol: follow the root-mean-square deviation (RMSD) of each IBO's partial-charge distribution, handle α and β spin separately, and use B3LYP/def2-SVP, with conclusions that hold across other functionals and basis sets. — [doi:10.1002/anie.201805511](https://doi.org/10.1002/anie.201805511); [PMC6175160](https://pmc.ncbi.nlm.nih.gov/articles/PMC6175160/)
- **Liu, Kilby, Frankcombe & Schmidt (2018).** "Calculating curly arrows from ab initio wavefunctions", *Nat. Commun.* 9. A different route: "wavefunction tiles". They report that the Diels–Alder reaction involves electron spins separating and moving in opposite directions, which matters for how arrow direction is read in pericyclic steps. — [doi:10.1038/s41467-018-03860-2](https://doi.org/10.1038/s41467-018-03860-2)
- **Vidossich & Lledós (2014).** *Dalton Trans.* 43(29), 11145. Review of localized orbitals for bonding and mechanistic analysis of organometallic compounds (title-level). — [doi:10.1039/c4dt00251b](https://doi.org/10.1039/c4dt00251b)
- **ChemTube3D "Animated Molecular Orbitals" (AIBO).** An educational precedent: animations showing how IBOs change during a reaction, meant to support curly-arrow understanding. Built with IboView and JSmol, with an SN2 example. — [ChemTube3D AIBO intro](https://www.chemtube3d.com/aibointro/)

**B. ELF, BET and QTAIM**
- **Krokidis, Noury & Silvi (1997).** *J. Phys. Chem. A* 101(39), 7277–7282. Founding BET paper: ELF topology plus Thom's catastrophe theory, with the reaction path as the control space. — [doi:10.1021/jp9711508](https://doi.org/10.1021/jp9711508)
- **Silvi & Savin (1994).** *Nature* 371, 683–686. Classifies chemical bonds by ELF topology (title-level). — [doi:10.1038/371683a0](https://doi.org/10.1038/371683a0)
- **Noury, Krokidis, Fuster & Silvi (1999).** *Comput. Chem.* 23(6), 597–604. The TopMod tools for ELF topological analysis (title-level). — [doi:10.1016/s0097-8485(99)00039-x](https://doi.org/10.1016/s0097-8485(99)00039-x)
- **Berski, Andrés, Silvi & Domingo (2003).** *J. Phys. Chem. A* 107(31), 6014–6024. BET analysis of the butadiene + ethylene Diels–Alder reaction; the key timing result is in Section 3. — [doi:10.1021/jp030272z](https://doi.org/10.1021/jp030272z)
- **Andrés, Berski & Silvi (2016).** *Chem. Commun.* 52(53), 8183–8195. Review: BET recovers the classical curly arrows and gives them physical grounds. — [doi:10.1039/c5cc09816e](https://doi.org/10.1039/c5cc09816e)
- **Andrés, González-Navarrete, Safont & Silvi (2017).** *Phys. Chem. Chem. Phys.* 19(43), 29031–29046. Uses BET to follow the flow of electron density and recover curly arrows. — [doi:10.1039/c7cp06108k](https://doi.org/10.1039/c7cp06108k)
- **Domingo (2014).** *RSC Adv.* 4(61), 32415–32428. A model of C–C bond formation via pseudodiradical structures and global electron density transfer (GEDT). — [doi:10.1039/c4ra04280h](https://doi.org/10.1039/c4ra04280h)
- **Blanco, Martín Pendás & Francisco (2005).** *J. Chem. Theory Comput.* 1(6), 1096–1109. Interacting Quantum Atoms (IQA). — [doi:10.1021/ct0501093](https://doi.org/10.1021/ct0501093)
- **Thacker & Popelier (2017).** *Theor. Chem. Acc.* 136(7). The ANANKE relative energy gradient (REG) method. — [doi:10.1007/s00214-017-2113-z](https://doi.org/10.1007/s00214-017-2113-z)
- **Sumar, Cook, Ayers & Matta (2015).** *Comput. Theor. Chem.* 1070, 55–67. AIMLDM, a program for electron localization–delocalization matrices (LDMs). — [doi:10.1016/j.comptc.2015.07.014](https://doi.org/10.1016/j.comptc.2015.07.014)
- **Multiwfn.** Lu & Chen (2012), *J. Comput. Chem.* 33(5), 580–592, [doi:10.1002/jcc.22885](https://doi.org/10.1002/jcc.22885); Lu (2024), *J. Chem. Phys.* 161(8), [doi:10.1063/5.0216272](https://doi.org/10.1063/5.0216272).
- **critic2.** Otero-de-la-Roza, Johnson & Luaña (2014), *Comput. Phys. Commun.* 185(3), 1007–1018. — [doi:10.1016/j.cpc.2013.10.026](https://doi.org/10.1016/j.cpc.2013.10.026)

**C. Bond orders and reaction-path partitioning (timing)**
- **Wiberg (1968).** *Tetrahedron* 24(3), 1083–1096. Origin of the Wiberg bond index (title-level). — [doi:10.1016/0040-4020(68)88057-3](https://doi.org/10.1016/0040-4020(68)88057-3)
- **Mayer (1983).** *Chem. Phys. Lett.* 97(3), 270–274. Mayer bond order (title-level). — [doi:10.1016/0009-2614(83)80005-0](https://doi.org/10.1016/0009-2614(83)80005-0)
- **Lendvay (1989).** "Bond orders from ab initio calculations and a test of the principle of bond order conservation", *J. Phys. Chem.* 93(11), 4422–4429 (title-level). — [doi:10.1021/j100348a011](https://doi.org/10.1021/j100348a011)
- **Lendvay (1994).** "Characterization of the progress of chemical reactions by ab initio bond orders", *J. Phys. Chem.* 98(24), 6098–6104 (title-level). — [doi:10.1021/j100075a009](https://doi.org/10.1021/j100075a009)
- **Moyano, Pericàs & Valentí (1989).** *J. Org. Chem.* 54(3), 573–582. Usually cited as the origin of Wiberg-index "percentage evolution" and synchronicity analysis (metadata verified; formula not read in the original). — [doi:10.1021/jo00264a014](https://doi.org/10.1021/jo00264a014)
- **Isamura & Lobb (2022).** *Molecules* 27(5), 1546. Combines reaction-force analysis with Wiberg bond-order tracking along Diels–Alder IRCs. — [doi:10.3390/molecules27051546](https://doi.org/10.3390/molecules27051546); [PMC8911883](https://pmc.ncbi.nlm.nih.gov/articles/PMC8911883)
- **URVA papers.** Konkoli, Kraka & Cremer (1997), *J. Phys. Chem. A* 101(9), 1742–1757, [doi:10.1021/jp962877j](https://doi.org/10.1021/jp962877j); Kraka & Cremer (2010), *Acc. Chem. Res.* 43(5), 591–601, [doi:10.1021/ar900013p](https://doi.org/10.1021/ar900013p); Kraka, Zou, Tao & Freindorf (2020), *Catalysts* 10(6), 691 (review), [doi:10.3390/catal10060691](https://doi.org/10.3390/catal10060691).
- **Reaction force and reaction electronic flux (REF).**
  - Toro-Labbé (1999), *J. Phys. Chem. A* 103(22), 4398–4403, [doi:10.1021/jp984187g](https://doi.org/10.1021/jp984187g).
  - Politzer et al. (2005), "The reaction force: Three key points along an intrinsic reaction coordinate", *J. Chem. Sci.* 117(5), 467–472, [doi:10.1007/bf02708350](https://doi.org/10.1007/bf02708350).
  - Echegaray & Toro-Labbé (2008), *J. Phys. Chem. A* 112(46), 11801–11807, [doi:10.1021/jp805225e](https://doi.org/10.1021/jp805225e).
  - Cerón et al. (2011), REF review, *Sci. China Chem.* 54(12), 1982–1988, [doi:10.1007/s11426-011-4447-z](https://doi.org/10.1007/s11426-011-4447-z).
- **GFN2-xTB.** Bannwarth, Ehlert & Grimme (2019), *J. Chem. Theory Comput.* 15(3), 1652–1671, [doi:10.1021/acs.jctc.8b01176](https://doi.org/10.1021/acs.jctc.8b01176). How xtb prints Wiberg bond orders: [xtb docs](https://xtb-docs.readthedocs.io/en/latest/properties.html).

**D. Bond-electron matrices and reaction topology**
- **Dugundji & Ugi (1973).** "An algebraic model of constitutional chemistry as a basis for chemical computer programs", *Fortschr. Chem. Forsch./Top. Curr. Chem.*, pp. 19–64. Source of the BE and R matrices. — [doi:10.1007/bfb0051317](https://doi.org/10.1007/bfb0051317)
- **Ugi, Bauer, Brandt, Friedrich, Gasteiger, Jochum et al. (1979).** "New Applications of Computers in Chemistry", *Angew. Chem. Int. Ed. Engl.* 18(2), 111–123 (title-level). — [doi:10.1002/anie.197901111](https://doi.org/10.1002/anie.197901111)
- **Jochum, Gasteiger & Ugi (1982).** Principle of minimum chemical distance, *Z. Naturforsch. B* 37(9), 1205–1215 (title-level). — [doi:10.1515/znb-1982-0921](https://doi.org/10.1515/znb-1982-0921)
- **Fujita (1986).** Imaginary transition structures, *J. Chem. Inf. Comput. Sci.* 26(4), 205–212 (title-level). — [doi:10.1021/ci00052a009](https://doi.org/10.1021/ci00052a009)
- **Herges (1994, Angew.).** "Organizing Principle of Complex Reactions and Theory of Coarctate Transition States", *Angew. Chem. Int. Ed. Engl.* 33(3), 255–276. — [doi:10.1002/anie.199402551](https://doi.org/10.1002/anie.199402551)
- **Herges (1994, JCICS).** "Coarctate transition states: the discovery of a reaction principle", *J. Chem. Inf. Comput. Sci.* 34(1), 91–102. — [doi:10.1021/ci00017a011](https://doi.org/10.1021/ci00017a011)
- **Fontain & Reitsam (1991).** RAIN reaction generator, *J. Chem. Inf. Comput. Sci.* 31(1), 96–101, [doi:10.1021/ci00001a017](https://doi.org/10.1021/ci00001a017). Its sequel, Fontain (1990), *Tetrahedron Comput. Methodol.* 3(6), 469–477, covers resonance structures and tautomerism, [doi:10.1016/0898-5529(90)90071-f](https://doi.org/10.1016/0898-5529(90)90071-f) (both title-level).

**E. Machine-learning models and mechanistic datasets**
- **Chen & Baldi (2009).** "No Electron Left Behind…", *J. Chem. Inf. Model.* 49(9), 2034–2043. — [doi:10.1021/ci900157k](https://doi.org/10.1021/ci900157k)
- **Kayala, Azencott, Chen & Baldi (2011).** *J. Chem. Inf. Model.* 51(9), 2209–2222. — [doi:10.1021/ci200207y](https://doi.org/10.1021/ci200207y)
- **Kayala & Baldi (2012).** "ReactionPredictor…", *J. Chem. Inf. Model.* 52(10), 2526–2540. — [doi:10.1021/ci3003039](https://doi.org/10.1021/ci3003039)
- **Bradshaw, Kusner, Paige, Segler & Hernández-Lobato (2019).** "A Generative Model for Electron Paths" (ELECTRO), ICLR 2019. — [arXiv:1805.10970](https://arxiv.org/abs/1805.10970); [code](https://github.com/john-bradshaw/electro)
- **Chen, Babazade, Kim, Han & Jung (2024).** "A large-scale reaction dataset of mechanistic pathways of organic reactions" (mech-USPTO-31K), *Sci. Data* 11. — [doi:10.1038/s41597-024-03709-y](https://doi.org/10.1038/s41597-024-03709-y); [PMC11316731](https://pmc.ncbi.nlm.nih.gov/articles/PMC11316731/)
- **Tavakoli et al. (2023).** RMechDB, *J. Chem. Inf. Model.* 63(4), 1114–1123. — [doi:10.1021/acs.jcim.2c01359](https://doi.org/10.1021/acs.jcim.2c01359)
- **Tavakoli et al. (2024).** PMechDB, *J. Chem. Inf. Model.* 64(6), 1975–1983. — [doi:10.1021/acs.jcim.3c01810](https://doi.org/10.1021/acs.jcim.3c01810)
- **Joung, Fong, Casetti, Liles, Dassanayake & Coley (2025).** "Electron flow matching for generative reaction mechanism prediction" (FlowER), *Nature* 645(8079), 115–123. — [doi:10.1038/s41586-025-09426-9](https://doi.org/10.1038/s41586-025-09426-9); [arXiv:2502.12979](https://arxiv.org/abs/2502.12979)
- **Joung et al. (2026).** Overview of reaction-outcome prediction, *Chem. Soc. Rev.* 55(12), 6768–6813 (title-level). — [doi:10.1039/d6cs00079g](https://doi.org/10.1039/d6cs00079g)

**F. Education (arrow grading and student errors)**
- **Chamala et al. (2006).** "EPOCH: An Organic Chemistry Homework Program That Offers Response-Specific Feedback to Students", *J. Chem. Educ.* 83(1), 164. EPOCH is the predecessor of ACE Organic. — [doi:10.1021/ed083p164](https://doi.org/10.1021/ed083p164)
- **Pearson Mastering authoring help.** Pages for the Mechanism Flows, Mechanism Rules and Mechanism Substructure evaluators. — [Flows](https://help.pearsoncmg.com/mastering/authoring/simple_editor/Topics/chem_mech_flows_evaluator.htm); [Rules](https://help.pearsoncmg.com/mastering/authoring/simple_editor/Topics/chem_mech_rules_evaluator.htm); [Substructure](https://help.pearsoncmg.com/mastering/authoring/simple_editor/Topics/chem_mech_substruct_evaluator.htm) (Substructure page not opened)
- **Carle, Visser & Flynn (2020).** Evaluation of OrgChem101's "Organic Mechanisms: Mastering the Arrows" module, *Chem. Educ. Res. Pract.* 21(2), 582–596. — [doi:10.1039/c9rp00274j](https://doi.org/10.1039/c9rp00274j)
- **Flynn & Featherstone (2017).** *Chem. Educ. Res. Pract.* 18(1), 64–77. — [doi:10.1039/c6rp00126b](https://doi.org/10.1039/c6rp00126b)
- **Galloway, Stoyanovich & Flynn (2017).** *Chem. Educ. Res. Pract.* 18(2), 353–374. — [doi:10.1039/c6rp00231e](https://doi.org/10.1039/c6rp00231e)
- **Flynn & Ogilvie (2015).** *J. Chem. Educ.* 92(5), 803–810. — [doi:10.1021/ed500284d](https://doi.org/10.1021/ed500284d)
- **Bhattacharyya & Bodner (2005).** *J. Chem. Educ.* 82(9), 1402. — [doi:10.1021/ed082p1402](https://doi.org/10.1021/ed082p1402)
- **Ferguson & Bodner (2008).** *Chem. Educ. Res. Pract.* 9(2), 102–113. — [doi:10.1039/b806225k](https://doi.org/10.1039/b806225k)
- **Bhattacharyya (2013).** "From Source to Sink…", *J. Chem. Educ.* 90(10), 1282–1289. — [doi:10.1021/ed300765k](https://doi.org/10.1021/ed300765k)
- **Grove, Cooper & Rush (2012).** *J. Chem. Educ.* 89(7), 844–849. — [doi:10.1021/ed2003934](https://doi.org/10.1021/ed2003934)
- **Cooper et al. (2009).** OrganicPad, *Chem. Educ. Res. Pract.* 10(4), 296–301. — [doi:10.1039/b920835f](https://doi.org/10.1039/b920835f)
- **Winter et al. (2020).** "The Mechanisms App: Electron-Pushing Formalism as a Software System", ChemRxiv preprint, not peer reviewed. — [doi:10.26434/chemrxiv.11936244.v1](https://doi.org/10.26434/chemrxiv.11936244.v1)

### Inferences
- **For OrgoXR's own reference list, the most citable additions are:**
  - Knizia (2013) and Klein & Knizia (2018), alongside [15].
  - Andrés et al. (2017), a competing first-principles view.
  - Dugundji & Ugi (1973), the origin of the BE matrix.
  - Bradshaw et al. (2019) and Chen et al. (2024), which define arrows as source/sink electron paths.
  - Pearson's Mechanism Flows documentation, a precedent for grading by applying the arrows.
  - Flynn & Featherstone (2017), for the taxonomy of student errors.

### Gaps
- Full texts I could not open: Knizia & Klein (2015), Andrés et al. (2016, 2017), Moyano et al. (1989), Lendvay (1989, 1994), Herges (1994), and Dugundji & Ugi (1973). Statements about them rest on abstracts or titles.
- The Dugundji & Ugi Crossref record has no volume or year. The commonly cited "vol. 39, 1973" is unverified here.

---

## 2. How does IBO tracking along an IRC recover curved arrows, and is it usable from Python for OrgoXR?

### Takeaway
IBO tracking is the most direct published route from a wavefunction to textbook arrows:
1. Localize the occupied orbitals into IBOs at each IRC frame.
2. Find the few IBOs whose atomic partial-charge distributions change.
3. Read each changing IBO as one electron-pair arrow, from where the pair was to where it ends up.

It is available in PySCF (`pyscf.lo.ibo`, Apache-2.0) and IboView (GPLv3). For ~20 atoms it needs only an ordinary DFT single point per frame. On OrgoXR's Windows laptop, though, PySCF has to run under WSL.

### Cited Findings
- **Core result.** Knizia & Klein report that the bond rearrangements expressed by curly arrows appear directly in ab initio calculations as IBO transformations along the reaction coordinate. They argue this shows curly arrows are physically real and lets quantum chemistry establish mechanisms in intuitive terms. — [Knizia & Klein 2015](https://doi.org/10.1002/anie.201410637) (abstract via OpenAlex)
- **The tracking procedure, as described in the 2018 follow-up:**
  - Generate IBOs for the α and β spin manifolds separately.
  - Pick out the IBOs of the bond of interest and follow them along the IRC.
  - To avoid inspecting every frame by eye, compute each IBO's RMSD from its initial atomic partial-charge distribution along the IRC. The authors say they used this simplification in earlier closed-shell studies.
  - IBOs not involved in bond making or breaking barely change, so the RMSD plot shows at once which orbitals take part.
  — [Klein & Knizia 2018, PMC6175160](https://pmc.ncbi.nlm.nih.gov/articles/PMC6175160/)
- **Level of theory.** The 2018 study computed its transition states at B3LYP/def2-SVP in the gas phase; the text read does not say whether the IRCs used the same level. Every other functional and basis set tested gave the same mechanistic classification (cPCET vs HAT). — [Klein & Knizia 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6175160/)
- **How arrows are read off.** In hydrogen atom transfer (HAT), the α IBO of the C–H bond becomes part of the new O–H bond while the β IBO stays on carbon. In concerted proton-coupled electron transfer (cPCET), the α electron stays on the substrate and the β electron moves to iron. Mechanism labels therefore come from where each localized orbital ends up, which is exactly a single-electron or electron-pair arrow. — [Klein & Knizia 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6175160/)
- **PySCF implementation.** The signature is `ibo(mol, orbocc, locmethod='IBO', iaos=None, s=None, exponent=4, grad_tol=1e-8, max_iter=200, minao=MINAO, …)`.
  - `locmethod` is 'IBO' or 'PM' (Pipek–Mezey on IAO charges).
  - `exponent` must be 2 or 4.
  - The input is occupied orbitals only, and the module has no spin handling, so α and β must be localized separately.
  - The code is adapted from Knizia's published reference code (JCTC 2013) and is licensed Apache-2.0.
  — [pyscf/lo/ibo.py](https://github.com/pyscf/pyscf/blob/master/pyscf/lo/ibo.py); repository licence Apache-2.0 per the [GitHub API](https://github.com/pyscf/pyscf)
- **Windows support.** The PySCF install page says PySCF is not supported natively on Windows and must be run under the Windows Subsystem for Linux (WSL). — [PySCF install docs](https://pyscf.org/user/install.html)
- **IboView licence and availability.**
  - The FreeBSD port declares the licence as GPLv3 and fetches source `ibo-view.20211019-RevA` from iboview.org/bin. — [FreeBSD port Makefile](https://cgit.freebsd.org/ports/plain/science/iboview/Makefile)
  - Knizia's 2015 Sanibel slides say IboView is freely available at iboview.org (snippet). — [Sanibel 2015 slides](https://sanibelsymposium.qtp.ufl.edu/wp-content/uploads/sites/20/2015/Invited/Knizia.pdf)
- **Teaching precedent.** ChemTube3D publishes "Animated Molecular Orbitals": animations of how IBOs change during reactions, intended to help students understand curly-arrow mechanisms. They were made with IboView plus custom JSmol features, and the page shows an SN2 example. The page names no level of theory or IRC software. — [ChemTube3D](https://www.chemtube3d.com/aibointro/)
- **An independent first-principles route.** "Wavefunction tiles" sampled along a reaction coordinate reproduce curly-arrow electron movements. For Diels–Alder they show spins separating and moving in opposite directions rather than three pairs circulating. — [Liu et al. 2018](https://doi.org/10.1038/s41467-018-03860-2)

### Inferences
- **Proposed OrgoXR IBO pass:**
  1. Take every 3rd–5th of the ~150 xTB IRC frames, densifying near the TS.
  2. Run a PySCF single point at each, e.g. B3LYP or PBE0 with def2-SVP and a continuum solvent model (PySCF has PCM/ddCOSMO; not checked here).
  3. Localize with `lo.ibo.ibo`, then compute IAO charges per IBO.
  4. Match IBOs between neighbouring frames by maximum overlap or charge-vector similarity.
  5. Compute the RMSD trace for each IBO and keep the "active" IBOs.
  6. Label each active IBO's start and end as LP(atom) or BOND(i,j). For example, an IBO with more than ~85–90% of its charge on one atom is a lone pair, and one split over two atoms is a bond.
  7. Each active IBO then gives one arrow, from its start location to its end location.
- **Timing comes for free.** The frame where an IBO's RMSD reaches 50% of its final value is a natural per-arrow time. This sidesteps the "π bond 2→1 never crosses 0.5" problem (Section 4).
- **Cost (est., not measured).** A 20-atom organic system with def2-SVP has roughly 150–250 basis functions. A hybrid-DFT SCF on the i5-13450HX should take tens of seconds to ~2 minutes. That makes about 0.5–1.5 h per elementary step at 30–50 frames, and roughly a day of unattended compute for ~25 steps. This is feasible offline, but WSL2 is mandatory.
- **What IBOs can and cannot settle:**
  - They should settle hydroboration's two bookkeeping-equivalent arrow sets: the alkene π IBO is expected to become C–B, and B–H to become C–H. This is my expectation and has not been tested.
  - They cannot settle the clockwise-versus-counterclockwise choice in a symmetric Diels–Alder. Section 5 shows the two orientations are mirror images, so a symmetric wavefunction cannot prefer either, and Liu et al. (2018) argue the real electron motion is not a one-way cycle.
- **Likely limitations (my assessment, not from the sources):**
  - Localization can be degenerate or switch between frames for aromatic or highly delocalized π systems and symmetric TSs.
  - DFT single points on xTB geometries are not self-consistent IRCs. This is acceptable for a qualitative analysis.
  - Anions may need diffuse functions or a continuum solvent model.
  - One active IBO does not always map cleanly to one textbook two-electron arrow, because TS orbitals can be three-centre.
- **Fit for OrgoXR.** IBO tracking is best used as an independent second opinion and a timing descriptor for the ~25 core steps, rather than as the primary arrow generator.

### Gaps
- I could not read the 2015 paper's full text, so its specific examples, level of theory and IRC software are unverified. The RMSD-of-charges measure is confirmed only through the 2018 paper's account of "previous studies".
- I found no published benchmark of IBO-derived arrows against instructor-drawn arrows for a textbook set.
- IboView's reaction-path import and animation features are unverified, because iboview.org failed with a certificate error.
- I found no published validation of IBO-style localization applied directly to GFN2-xTB orbitals.

---

## 3. What do ELF/Bonding Evolution Theory and QTAIM approaches offer, and which tools implement them?

### Takeaway
BET (ELF topology plus catastrophe theory) splits an IRC into structural stability domains separated by catastrophes, where ELF basins appear or disappear. Andrés, Silvi and co-workers show that curly arrows can be recovered from the electron populations transferred between basins. The method is rigorous, but it needs grid-based basin analysis at many frames and is hard to automate. QTAIM-family methods give continuous bond-order-like matrices (delocalization indices, LDMs) and energy attribution (IQA/REG), but not arrows directly. Both suit validating 1–2 OrgoXR reactions, not running in production.

### Cited Findings
- **BET foundations.** Krokidis et al. extended ELF topological analysis to reactions by using reaction pathways as a control space and classifying the bifurcations along them with Thom's catastrophe theory. Their examples were ammonia inversion, ethane C–C cleavage and the NH3BH3 dative bond. — [Krokidis 1997](https://doi.org/10.1021/jp9711508)
- **Diels–Alder timing from BET.** For butadiene + ethylene:
  - BET finds seven phases and 10 catastrophes, of the fold and cusp types.
  - The TS lies in phase III and coincides with no special topological event.
  - Formation of the two new σ C–C bonds begins only in phase VI, at a C–C distance of 2.044 Å, which is after the TS.
  — [Berski et al. 2003](https://doi.org/10.1021/jp030272z)
- **Curly arrows from BET.**
  - Andrés, Berski & Silvi state that BET retrieves the classical curly arrows for a given mechanism and gives them physical grounds; they add VSEPR-based explanations at non-equilibrium geometries. — [Andrés et al. 2016](https://doi.org/10.1039/c5cc09816e)
  - The 2017 PCCP paper calls the link between curly arrows and real density flow "still imprecise". It applies BET to monitor that flow and recover the arrows, with thermal ring openings among its test examples (abstract truncated). — [Andrés et al. 2017](https://doi.org/10.1039/c7cp06108k)
- **Domingo's bond-formation model.** C–C single-bond formation proceeds through pseudodiradical structures and global electron density transfer (GEDT) in non-polar, polar and ionic reactions. — [Domingo 2014](https://doi.org/10.1039/c4ra04280h)
- **Tools:**
  - **TopMod**: ELF topology tools from the Silvi group (1999 paper). — [Noury et al. 1999](https://doi.org/10.1016/s0097-8485(99)00039-x)
  - **Multiwfn**: covers charge distribution, chemical bonding, electron localization and delocalization, aromaticity and more. Source code and precompiled executables can be downloaded free from sobereva.com/multiwfn. — [Lu 2024](https://doi.org/10.1063/5.0216272)
  - **critic2**: real-space analysis of quantum-chemical interactions. GitHub does not recognize a standard licence file (NOASSERTION). — [critic2 paper](https://doi.org/10.1016/j.cpc.2013.10.026); [GitHub](https://github.com/aoterodelaroza/critic2)
  - **ChemTools**: a Python collection of interpretive tools, licensed GPL-3.0. — [GitHub theochem/chemtools](https://github.com/theochem/chemtools)
- **QTAIM energy partitioning.**
  - IQA is a correlated energy decomposition built on QTAIM. — [Blanco et al. 2005](https://doi.org/10.1021/ct0501093)
  - REG, implemented in ANANKE, correlates fragment IQA energies with the total energy along a configurational coordinate. Its abstract says it can explain an enzymatic "arrow-pushing scheme" and SN2 reactions, with those studies to be reported separately. — [Thacker & Popelier 2017](https://doi.org/10.1007/s00214-017-2113-z)
- **LDMs.** AIMLDM generates and analyzes electron localization–delocalization matrices. — [Sumar et al. 2015](https://doi.org/10.1016/j.comptc.2015.07.014)

### Inferences
- **BET pipeline for OrgoXR (est.):**
  - DFT wavefunction per frame, exported with `pyscf.tools.molden` (exporter not checked here).
  - Multiwfn ELF grid and basin integration in batch mode, likely 1–5 minutes per frame for 20 atoms with fine grids.
  - Track basin populations such as V(C,C), V(C) and V(X), and detect catastrophes.
  - Map population transfers to arrows.
  - The hard part is automatically matching basins and classifying catastrophes across frames. A 12-week capstone can probably afford one demonstration, for example Diels–Alder or SN2, as a validation figure.
- **BET and bond orders give different timings.** Berski's result (σ bonds start forming after the TS) and Isamura & Lobb's bond-order result (bonds roughly half-formed at the TS of synchronous Diels–Alder reactions; Section 4) disagree. So "when the arrow happens" depends on the descriptor, and OrgoXR should name the descriptor it uses in the UI and documentation.
- **LDMs as a continuous BE matrix.** An LDM is conceptually the closest real-space analogue to a BE matrix: localization indices sit on the diagonal (core plus lone pairs) and delocalization indices off it (bonding). It could serve as a continuous BE matrix along the IRC. There is no standard way to turn it into integer lone pairs and arrows.
- **Licensing.** Multiwfn and ChemTools are free. A non-commercial capstone is very probably fine with Multiwfn, but its exact licence text should be read before redistributing it (unverified).

### Gaps
- I could not read Andrés et al. (2016, 2017) in full (RSC blocks automated access). Their exact recipe for arrows, and how they handle arrow direction in pericyclic reactions, are unverified.
- TopMod's current availability and licence are unverified, and Multiwfn's licence wording is unverified (TLS error on the website).
- I found no paper that derives curly arrows automatically from QTAIM populations. The REG arrow-pushing applications were only announced in that abstract.

---

## 4. What is known about bond-order evolution, URVA and reaction-force phases, and is "Wiberg bond order crosses 0.5" a sound timing rule?

### Takeaway
Bond orders are an established measure of reaction progress (Wiberg/Mayer indices; Lendvay's bond-order progress; Moyano-style "percentage evolution" and synchronicity indices). A raw "WBO crosses 0.5" rule, however, only behaves for σ bonds going 0↔1 with near-integer end values. A better rule:
- Use a normalized progress variable, p(s) = (B(s) − B_R)/(B_P − B_R), and take p = 0.5 as the arrow time.
- Filter out bonds that barely change, and take B_R and B_P from the actual IRC endpoints.
- Show each step's arrows across a window defined by reaction-force or URVA phases.

IBO progress (Section 2) is better still, because it gives exactly one time per arrow.

### Cited Findings
- **Wiberg-based synchronicity.**
  - Synchronicity of cycloadditions has been defined from the relative change in Wiberg indices of all bonds at the active site, citing Cossío et al. (1999) and Novikov & Kuznetsov (2012).
  - Isamura & Lobb define S(BO) as the natural log of the ratio of the two forming bonds' WBOs at the TS. It correlates with the distance-based index at R² = 0.98.
  — [Isamura & Lobb 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8911883)
- **Bond orders along Diels–Alder IRCs, from the same study:**
  - Bond orders and charges barely change in the preparation phase.
  - The largest changes happen in the TS region.
  - The second maximum of the reaction-force constant marks where the reactive-site bonds stop changing.
  - In synchronous cases the forming bonds are roughly half-formed (orders near 0.5) at the TS. In asynchronous cases the first C–C bond exceeds 0.95 within the TS region while the second is still small at the TS.
  — [Isamura & Lobb 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8911883)
- **URVA.** Changes in reaction-path direction and curvature as functions of path length s partition the path into five phases: contact, preparation, one or more TS phases (where bonds break and form), product adjustment, and separation. URVA pairs the reaction path Hamiltonian with local adiabatic vibrational modes to identify the chemical character of each phase. — [Kraka & Cremer 2010](https://doi.org/10.1021/ar900013p); original method in [Konkoli et al. 1997](https://doi.org/10.1021/jp962877j); review in [Kraka et al. 2020](https://doi.org/10.3390/catal10060691)
- **Reaction force and reaction electronic flux.**
  - The reaction-force framework defines "three key points" along an IRC. — [Politzer et al. 2005](https://doi.org/10.1007/bf02708350)
  - The reaction electronic flux J(ξ) separates charge-transfer from polarization mechanisms along the reaction coordinate. Cl⁻ and F⁻ identity SN2 reactions turn out to proceed differently even though their energy profiles look alike. — [Echegaray & Toro-Labbé 2008](https://doi.org/10.1021/jp805225e)
  - Reaction profiles of energy, chemical potential and hardness characterize reactions. — [Toro-Labbé 1999](https://doi.org/10.1021/jp984187g)
- **Lendvay's bond-order work.** Lendvay tested bond-order conservation with ab initio bond orders (1989) and used ab initio bond orders to characterize reaction progress (1994) (title-level). — [Lendvay 1989](https://doi.org/10.1021/j100348a011); [Lendvay 1994](https://doi.org/10.1021/j100075a009)
- **xtb output.** xtb prints Wiberg bond orders for GFN1- and GFN2-xTB, listing only bonds with WBO above 0.10 for each atom. — [xtb docs](https://xtb-docs.readthedocs.io/en/latest/properties.html)
- **Descriptor dependence.** In ELF/BET, Diels–Alder σ bonds start forming after the TS (2.044 Å). — [Berski et al. 2003](https://doi.org/10.1021/jp030272z)
- **Aromatic bonds.** FlowER represents aromatic rings in Kekulé form instead of Ugi's 1.5 bond order. — [FlowER arXiv HTML](https://arxiv.org/html/2502.12979v1)

### Inferences
**Ways the raw 0.5 rule fails, applied to OrgoXR's core reactions:**
1. **π bonds.** Bonds that go 2→1 never cross 0.5:
   - the Diels–Alder diene C1=C2 and C3=C4 and the dienophile C=C;
   - the alkene C=C in Br2 addition and hydroboration;
   - C=O → C–O⁻ in carbonyl addition.

   Bonds that go 1→2 never cross it either: the E2 C=C and the new Diels–Alder C2=C3. Under the raw rule these arrows get no time, or a spurious one.
2. **Polar and ionic bonds.** For one doubly occupied two-centre orbital in an orthonormal minimal basis, W_AB = (2c_A c_B)² = 4c_A²c_B² (my derivation from Wiberg's definition). An 80:20 polarized bond therefore starts at about 0.64, and a 90:10 bond at about 0.36. Strongly polarized leaving-group bonds (C–Br, C–O⁺ in a protonated epoxide, B–H) start below 1 and cross 0.5 before they are "half broken", which biases timing. Ion-pair-like contacts may never reach 0.5.
3. **Non-integer starting values.** Several cases start away from 0, 1 or 2:
   - Pre-reaction complexes have a nonzero WBO for the forming bond: the SN2 ion–dipole complex, the Br2–alkene π-complex, the BH3–alkene π-complex.
   - Conjugated or hyperconjugated bonds start between integers, e.g. a carbonyl C=O below 2.
   - Aromatic spectator rings sit near 1.4.
4. **Normalization pitfalls:**
   - Small |B_P − B_R| amplifies noise. Track only bonds that the BE-matrix difference says change, and require |ΔB| ≥ ~0.3.
   - Non-monotonic or overshooting B(s) gives several crossings. Smooth the curve (e.g. Savitzky–Golay), then take the last crossing or fit a logistic function.
   - Use B_R and B_P from the actual IRC endpoints, not idealized 0/1/2.
5. **Symmetry check.** In an identity SN2 the TS is symmetric. Under the normalized rule, the forming and breaking bonds both reach p = 0.5 exactly at the TS, as they should. Under the raw rule they generally do not.
6. **Lone pairs are invisible to WBO.** A lone-pair → bond arrow must take its time from the forming bond, and a bond → lone-pair arrow from the breaking bond. A bond → bond arrow (π → new σ) has two candidate bonds; use the mean of the two p = 0.5 times or the time of the forming bond.
7. **Minimal-basis WBOs.** GFN2-xTB WBOs come from a minimal-basis tight-binding model, so absolute values can differ from DFT (est.); normalization reduces that sensitivity. The printed list drops bonds below 0.10, so take the full WBO matrix from the API or an output file rather than parsing the printout. The exact API call is unverified.
8. **Steps without a proper IRC.** In implicit solvent, SN1 ionization and some proton transfers may have no TS on the xTB surface (est.). Their frames would then come from a relaxed scan, not an IRC; normalized progress still works.

**Better rules, ranked for OrgoXR:**
- **(a) Normalized bond-order progress per changing bond.** Report onset p = 0.1, midpoint p = 0.5 and completion p = 0.9. Asynchronicity within a step is the spread in midpoints, which generalizes Moyano-type "percentage evolution" from the TS to the whole path.
- **(b) IBO charge-RMSD progress per arrow.** Physically grounded, and it handles lone pairs and π bonds.
- **(c) Display windows from reaction-force or URVA phases.** Show all arrows of a concerted step during the TS region, between the force minimum and maximum, and animate each arrow's "fill" with its own p(s). This is cheap because only E(ξ) is needed.
- **(d) ELF catastrophe points.** Reserve for validating one or two reactions.

### Gaps
- I did not verify Moyano's exact formulas from the original paper. They are usually reproduced as δB_i = (B_i^TS − B_i^R)/(B_i^P − B_i^R) and Sy = 1 − (2n−2)⁻¹ Σ|δB_i − δB_av|/δB_av; check before citing.
- Availability of the pURVA/URVA code is unverified (the MDPI review page blocked access).
- I found no study that tests a "WBO = 0.5" display rule, or any arrow-timing rule, for teaching.

---

## 5. How do you decompose a bond-electron reaction matrix (R = E − B) into arrows, and what are the known ambiguities?

### Takeaway
The Dugundji–Ugi matrix R = E − B (entries sum to zero) fixes the net electron redistribution of a step uniquely, but not the arrows. Splitting R into two-electron moves between adjacent electron locations works as follows:
- **Unique** for linear electron flow (LEF): SN2, SN1 steps, E2, carbonyl addition, epoxide opening, proton transfers.
- **Exactly two solutions** for any even cyclic pattern: Diels–Alder orientation, and hydroboration's four-centre flow.
- **Symmetry-related alternatives** for coarctate-like steps such as bromonium formation.

The choice of Kekulé or resonance structure can also change R. Large datasets settle the ambiguity with expert-coded mechanistic templates (MechFinder, FlowER), not with bookkeeping alone.

### Cited Findings
- **Where BE and R matrices come from.** The BE/R-matrix algebra of constitutional chemistry comes from Dugundji & Ugi. Ugi's group later applied it to reaction generation, along with the principle of minimum chemical distance (title-level). — [Dugundji & Ugi 1973](https://doi.org/10.1007/bfb0051317); [Ugi et al. 1979](https://doi.org/10.1002/anie.197901111); [Jochum et al. 1982](https://doi.org/10.1515/znb-1982-0921)
- **The LEF model (ELECTRO).**
  - LEF reactions move electron pairs along one path through the reactant atoms, alternately removing and adding bonds. Their arrows line up in sequence, whereas pericyclic arrows close into a loop.
  - A step that starts from a lone pair is encoded as removing a "self-bond".
  - Only heterolytic (pair) reactions were modelled; radicals were left for future work.
  - Citing a 1994 Herges paper (which of the two was not checked), the authors call LEF by far the most common topology, followed by cyclic topology.
  - ELECTRO extracts approximate electron paths from atom-mapped reaction SMILES. Its code is GPL-3.0.
  — [Bradshaw et al. 2019, pp. 3–5](https://arxiv.org/abs/1805.10970); [github.com/john-bradshaw/electro](https://github.com/john-bradshaw/electro)
- **Reaction topology classes.** Herges's coarctate transition-state principle adds the class of atoms that form and break two bonds at once (title-level). — [Herges 1994 Angew](https://doi.org/10.1002/anie.199402551); [Herges 1994 JCICS](https://doi.org/10.1021/ci00017a011)
- **mech-USPTO-31K (source/sink representation):**
  - Each mechanistic step is a (source, sink) pair; the arrow's tail is the source and its head the sink.
  - A mechanistic template is an ordered list of such steps, e.g. `[(1, 2), ([2, 3], 3)]`: lone pair on atom 1 → atom 2, then bond 2–3 → atom 3.
  - The authors hand-coded 63 mechanistic templates for the 100 most frequent reaction templates.
  - Reaction templates alone could not separate, for example, SN1 from SN2, so expert templates were needed. The templates also include π-conjugated groups beyond the atoms that change.
  - Validation applied each mechanism to its reactants and compared the result with the recorded product: 100% matched.
  — [Chen et al. 2024, PMC11316731](https://pmc.ncbi.nlm.nih.gov/articles/PMC11316731/)
- **FlowER's BE matrices.**
  - The BE matrix records electrons shared between atoms and lone pairs on valence atoms. Aromatic rings are in Kekulé form, not Ugi's 1.5.
  - The ground truth is ΔBE, the product matrix minus the reactant matrix. Predicted changes are constrained to sum to zero, and matrices must be symmetric non-negative integers.
  - Training steps were generated by applying expert-curated SMARTS templates in sequence.
  — [FlowER arXiv HTML](https://arxiv.org/html/2502.12979v1)
- **Resonance and tautomers.** An R-matrix reaction generator has been extended to handle them (title-level). — [Fontain 1990](https://doi.org/10.1016/0898-5529(90)90071-f); [Fontain & Reitsam 1991](https://doi.org/10.1021/ci00001a017)
- **Pericyclic arrow direction:**
  - An Imperial College lecture states that pericyclic reactions have no absolute direction of electron flow from one component to another, and that the arrows mark which bonds break and form (snippet). — [Imperial pericyclic lecture 2 (PDF)](https://t4awstest.cc.ic.ac.uk/media/imperial-college/research-centres-and-groups/spivey-group/teaching/pericyclic-reactions/Lecture-2---Intro-to-Pericyclics-and-Orbital-Sym---All-Parts.pdf)
  - Rzepa notes that sigmatropic-shift arrows can be drawn clockwise or anticlockwise (snippet). — [Rzepa blog](https://www.ch.ic.ac.uk/rzepa/blog/?p=10706)
  - Wavefunction tiles show Diels–Alder as spins separating and counter-propagating. — [Liu et al. 2018](https://doi.org/10.1038/s41467-018-03860-2)
- **Resonance tolerance in grading.** Pearson's grader can accept any resonance structure of the given starting materials. — [Pearson Mechanism Flows](https://help.pearsoncmg.com/mastering/authoring/simple_editor/Topics/chem_mech_flows_evaluator.htm)

### Inferences
**Matrix convention.** In the usual Dugundji–Ugi convention (not re-read here), diagonal entries count free valence electrons and off-diagonal entries count formal bond orders. Each matrix then sums to the number of valence electrons, and R sums to zero.

**Decomposition algorithm for OrgoXR** (my synthesis, consistent with ELECTRO and MechFinder):
1. Kekulize all intermediates consistently, with explicit hydrogens, formal charges and atom maps, and compute R.
2. Define electron locations: LP(i), with a change of R_ii/2 pairs, and BOND(i,j), with a change of R_ij pairs. Locations that lose pairs are sources; locations that gain pairs are sinks. Entries of ±2 split into unit moves.
3. Allow a move from a source to a sink only if they share an atom:
   - LP(i) → BOND(i,j)
   - BOND(i,j) → LP(i) or LP(j)
   - BOND(i,j) → BOND(j,k)

   This adjacency rule is also what rules out the "pick up electrons and set them down on a different atom" error (Section 7).
4. Enumerate every minimum-cardinality set of moves that reproduces R, as a small integer-flow or bipartite-matching problem. Brute force is fine for fewer than 10 changing locations.
5. If there is exactly one solution, accept it automatically. Otherwise, rank solutions by chemical priors (sources: lone pair > π > σ; the nucleophile/electrophile designation from the reaction template) and/or the IBO evidence, and store every solution as an accepted alternative.
6. Order the moves into a chain in which each move's sink atom is the next move's source atom. Start at a source that receives nothing: a lone pair or π bond on the nucleophile.

**Why cycles are ambiguous.** When the sources and sinks of R form an alternating cycle in the location-adjacency graph, there are exactly two perfect matchings: clockwise and counterclockwise. This is the formal origin of the pericyclic ambiguity. For a symmetric Diels–Alder, the two orientations are mirror images of each other, so no symmetric wavefunction can prefer one.

**OrgoXR's core steps:**

| Step | Changing locations (sources → sinks) | Minimal arrow sets | Comment |
|---|---|---|---|
| SN2 | LP(Nu), BOND(C–LG) → BOND(Nu–C), LP(LG) | 1 (2 arrows) | LEF, unique |
| SN1 (ionization; capture) | BOND(C–LG) → LP(LG); LP(Nu) → BOND(Nu–C) | 1 each | LEF, unique |
| E2 | LP(B), BOND(C–H), BOND(C–LG) → BOND(B–H), π(C=C), LP(LG) | 1 (3 arrows) | LEF, unique |
| Carbonyl addition | LP(Nu), π(C=O) → BOND(Nu–C), LP(O) | 1 (2 arrows) | LEF; protonation is a separate LEF step |
| Epoxide opening, basic | LP(Nu), BOND(C–O) → BOND(Nu–C), LP(O) | 1 | LEF |
| Epoxide opening, acidic | protonation; ring opening by Nu; deprotonation | 1 per step | All LEF |
| Br2 addition: bromonium formation | π(C=C), LP(Brα), BOND(Brα–Brβ) → BOND(C1–Brα), BOND(C2–Brα), LP(Brβ) | 2 (π to C1 or to C2) | Symmetry-related; coarctate-like |
| Br2 addition: bromonium opening | LP(Br⁻), BOND(C–Br⁺) → BOND(Br–C), LP(Br) | 1 | LEF |
| Hydroboration | π(C1=C2), BOND(B–H) → BOND(C2–B), BOND(C1–H) | 2: {π→C2–B, B–H→C1–H} (textbook) or {π→C1–H, B–H→B–C2} | 4-cycle; not symmetry-related; chemistry prior or IBO picks the first |
| Diels–Alder | 3 π bonds → 2 σ + 1 π | 2 (clockwise / counterclockwise) | 6-cycle; arrow direction is a convention |

- **Kekulé consistency.** Any substituent aromatic ring (e.g. a benzylic SN1 substrate or styrene) must keep the same Kekulé assignment across intermediates, carried through the atom maps. Otherwise R contains spurious ring "reactions". FlowER's Kekulé choice shows this convention is workable at scale.
- **Bookkeeping is necessary but not sufficient.** MechFinder's mechanisms all reproduce their products, yet chemists still disagreed on SN1 vs SN2 and on alternative pathways (Section 6). For OrgoXR, the arrow generator therefore needs reaction-class priors or a physical check (IBO), and not only the matrix difference.

### Gaps
- I did not verify what fraction of USPTO reactions are LEF according to ELECTRO, because I only read pp. 1–6 of the paper.
- I found no source that formally states uniqueness conditions for decomposing R into arrows. The matching argument above is my own and should be presented as such.

---

## 6. Are ML models or datasets for mechanistic steps with arrows reusable?

### Takeaway
OrgoXR needs no ML model to produce arrows for about ten textbook reactions. Two resources are directly reusable for validation:
- **mech-USPTO-31K**: 31,364 reactions with (source, sink) arrow labels, plus the MechFinder code.
- **PMechDB**: more than 100,000 polar elementary steps with atom maps and arrows.

FlowER (MIT-licensed code) uses the same BE-matrix representation as OrgoXR, and its expert templates encode arrow conventions. ELECTRO (GPL-3.0) gives a precise definition of LEF paths. Kayala & Baldi's source/sink framing supports OrgoXR's terminology.

### Cited Findings
- **Reaction Explorer and ReactionPredictor (Baldi group):**
  - Reaction Explorer predicted products and mechanistic steps from prioritized transformation rules. mech-USPTO's authors note that adding rules forces revision of existing ones, which limits scaling. — [Chen & Baldi 2009](https://doi.org/10.1021/ci900157k) as discussed in [Chen et al. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11316731/)
  - ReactionPredictor models elementary steps as interactions between approximate molecular orbitals (electron sources and sinks). It ranks polar reactions perfectly 78.1% of the time and recovers all productive reactions 95.7% of the time when small errors are allowed. Pericyclic and radical reactions are perfectly ranked 85.8% and 77.0% of the time. — [Kayala & Baldi 2012](https://doi.org/10.1021/ci3003039)
- **ELECTRO.** Learns electron paths directly from atom-mapped USPTO reactions, restricted to heterolytic LEF reactions. Its main baselines were WLDN (Weisfeiler–Lehman Difference Network) and Seq2Seq. — [Bradshaw et al. 2019](https://arxiv.org/abs/1805.10970); code GPL-3.0 at [GitHub](https://github.com/john-bradshaw/electro)
- **mech-USPTO-31K:**
  - Source data: USPTO-50K, atom-mapped with LocalMapper. Organometallic and radical reactions were removed, leaving 33,099 reactions.
  - Of 400 reaction templates, the top 100 cover 94.8% of reactions and were grouped into 63 mechanistic classes. That required manually labelling fewer than 500 reactions.
  - Result: 31,364 labelled reactions in one CSV on Figshare.
  - In an expert evaluation (11 chemists; apparently 100 sampled reactions), 74 reactions scored a perfect 1.0 and 97 scored above 0.9. Two of the three low scores came from SN1-versus-SN2 disagreements.
  - MechFinder ignores stereochemistry, and the dataset omits some resonance structures, such as the acylium ion in Friedel–Crafts acylation.
  — [Chen et al. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11316731/); code at [github.com/snu-micc/MechFinder](https://github.com/snu-micc/MechFinder) (GitHub licence field NOASSERTION, i.e. a non-standard licence)
- **Related reports (snippets only):**
  - A NeurIPS 2023 version reports labelling 94.8% of 33K USPTO reactions with dual templates. — [NeurIPS 2023 entry](https://nips.cc/virtual/2023/78555)
  - A 2025 preprint extracted 24,905 templates from USPTO-480k, examined the top 500, excluded 73 (non-arrow-pushing or wrongly mapped), and kept 426 for MechFinder labelling. — [arXiv:2503.10197](https://arxiv.org/pdf/2503.10197)
  - "MechSMILES" reports 73.3% pathway retrieval on mech-USPTO-31k. — [arXiv:2512.05722](https://arxiv.org/abs/2512.05722v1)
- **FlowER:**
  - Trained on about 1.1 million USPTO-Full reactions using expert SMARTS templates. The text gives inconsistent counts: 1,220 templates for 252 reaction classes in Results, versus 1,200 templates and 185 mechanisms in Methods.
  - About 1.4 million elementary training steps.
  - Top-1 pathway accuracy 88.8%, versus 92.0% for the graph-to-sequence (G2S) baseline.
  - Mass and electrons are conserved by construction; G2S conserved heavy atoms in only 31.4% of cases.
  - Code: [FongMunHong/FlowER](https://github.com/FongMunHong/FlowER), MIT licence per the GitHub API. Dataset code: [jfjoung/Mechanistic_dataset](https://github.com/jfjoung/Mechanistic_dataset), no licence file. Data and models: [Figshare](https://doi.org/10.6084/m9.figshare.28359407.v2).
  — [FlowER arXiv HTML](https://arxiv.org/html/2502.12979v1); [Nature version](https://doi.org/10.1038/s41586-025-09426-9)
  - Coverage of metal-catalysed reactions is still lacking (snippet). — [MGHPCC project page](https://www.mghpcc.org/project/flower-ai-for-predicting-chemical-reactions/)
- **PMechDB.** More than 100,000 canonicalized, balanced polar elementary steps with atom maps and arrow-pushing, searchable and downloadable at deeprxn.ics.uci.edu/pmechdb. RMechDB is the radical counterpart. — [PMechDB 2024](https://doi.org/10.1021/acs.jcim.3c01810); [RMechDB 2023](https://doi.org/10.1021/acs.jcim.2c01359)

### Inferences
- **Highest-value reuse.** Feed atom-mapped steps from mech-USPTO-31K and PMechDB into OrgoXR's R → arrows decomposer, then compare its output with their arrow labels, accepting both orientations for cyclic steps. A random sample of 500–2,000 steps tests the bookkeeping layer with statistical power the 10-reaction textbook set cannot give. It also tests the layer separately from the quantum-chemistry timing layer.
- **Conventions.** FlowER and MechFinder templates are a ready source of conventional arrow orientations, e.g. which component starts the arrows in standard mechanisms, which can serve as priors in step 5 of the Section 5 algorithm.
- **Training is out of scope.** No ML model needs to be trained. Running FlowER inference as a "second opinion" is optional and low priority for the textbook reaction set.
- **Licensing.** Using these datasets only for offline validation, without shipping them in the app, minimizes licence exposure. Figshare licences still need checking.

### Gaps
- Licences for the mech-USPTO-31K Figshare files, the PMechDB downloads and MechFinder's custom licence are unverified.
- ReactionPredictor's code availability is unverified.

---

## 7. How do tutors and homework systems represent and grade student arrows, and what errors do students make?

### Takeaway
Pearson Mastering's Mechanism Flows evaluator, used with MarvinJS, is the best-documented production grader:
- It applies the student's arrows step by step and checks that they produce the instructor's specified compounds.
- It flags electron-count and valence problems automatically.
- It can accept any resonance structure of the starting materials, and instructors can allow more than one correct answer.
- A separate rules evaluator rejects chemically implausible steps.

ACE/EPOCH (University of Kentucky) similarly gives feedback specific to the student's response. Research tools (OrgChem101, the Mechanisms app, OrganicPad) focus on instant formative feedback. Documented student errors include:
- arrows that start where there are no electrons;
- electrons "picked up" and set down on a different atom;
- valence or octet violations;
- missing arrows;
- arrows used mechanically to reach a product the student already has in mind.

### Cited Findings
- **Pearson Mechanism Flows evaluator:**
  - The "if" conditions are that the arrows in each step (or in some step) do or do not lead to the specified compounds. Any compound not produced by arrows must be an allowed starting material.
  - Automatic checks cover odd-electron bonds, valence errors, too many electrons on an atom, negative electron counts, and unsustainable or uninitiated chain mechanisms.
  - Options: accept any resonance structure of the starting materials; ignore stereochemistry errors.
  - Several correct answers can be accepted by adding an Atoms evaluator.
  - Grading is binary (correct or incorrect), with automatic or custom feedback such as "arrows do not lead to the product" or "no electron-flow arrows". Structures are drawn in MarvinJS.
  — [Pearson Flows](https://help.pearsoncmg.com/mastering/authoring/simple_editor/Topics/chem_mech_flows_evaluator.htm)
- **Pearson Mechanism Rules evaluator.** Its configurable rules fall into three groups:
  - **General plausibility:**
    - no SN2 or ionization at sp/sp² atoms;
    - no methyl or unstabilized primary carbocations;
    - a pKa rule;
    - only 1,2-cationic shifts;
    - no zwitterions or multiply charged atoms or molecules;
    - no X–H bond acting as a nucleophile;
    - no four-membered TS for proton transfer;
    - no termolecular steps;
    - no four-atom or "even-electron" pericyclic steps.
  - **Condition-specific:** no radicals under polar conditions, and no SN2 or E2 under acidic conditions.
  - **Drawing conventions:** no atom that both receives and supplies electrons, and correct use of resonance arrows.
  — [Pearson Rules](https://help.pearsoncmg.com/mastering/authoring/simple_editor/Topics/chem_mech_rules_evaluator.htm)
- **ACE Organic (University of Kentucky):**
  - EPOCH gives feedback based on structural features of what the student drew, explaining why an answer is right or wrong. — [Chamala et al. 2006](https://doi.org/10.1021/ed083p164)
  - The NSF-supported mechanism extension asks students to draw key intermediates and electron-flow arrows, and ACE analyzes the response and gives feedback on unreasonable steps (snippet). — [UKY project page](https://scholars.uky.edu/es/projects/web-based-interactive-orgnaic-chemistry-homework/)
  - Grossman's handout says arrows start at lone pairs or bonds, end at atoms, existing bonds or incipient bonds, and never start at H⁺, which has no electrons (snippet). — [Grossman "drawing mechanisms" handout](https://www.uky.edu/~rbgros1/CHE230/handouts/drawmechs.HTML)
  - An "ACE Pericyclic reaction finder" checks user-drawn mechanisms for pericyclic steps (snippet; the page refused the connection). — [ACE pericyclic finder](https://epoch.uky.edu/ace/public/isPericyclic.jsp)
- **OrgChem101, "Organic Mechanisms: Mastering the Arrows":**
  - Combines interactive videos, questions with instant feedback, and metacognitive activities.
  - In a pre/post workshop study, learning gains were significant, especially on "draw the products" questions. After the module, students mapped structures more often, attempted more questions and made fewer errors.
  — [Carle et al. 2020](https://doi.org/10.1039/c9rp00274j)
  - The four learning outcomes are: draw the arrows given reactants and products; draw products given arrows; draw transition states; draw the reverse mechanism (snippet). — [OrgChem101 modules](https://orgchem101.uottawa.ca/modules.php)
- **The Mechanisms app (Alchemie):**
  - A touch-screen, game-like way to explore electron movement, evaluated by a multi-institution survey, a usability study and three classroom case studies (preprint). — [Winter et al. 2020](https://doi.org/10.26434/chemrxiv.11936244.v1)
  - Students move and manipulate electrons directly and get hints and feedback on each move (snippet). — [App Store listing](https://apps.apple.com/us/app/id1157056029)
- **OrganicPad.** Tablet-PC freehand drawing of Lewis structures with immediate feedback. — [Cooper et al. 2009](https://doi.org/10.1039/b920835f)
  - Grove et al. used it to follow students' mechanism use over a year and found that a large share of students choose not to use curved arrows. — [Grove et al. 2012](https://doi.org/10.1021/ed2003934)
- **Student errors (Flynn & Featherstone 2017):**
  - Two exam question types: draw the arrows given reactants and products, and draw the products given the arrows.
  - Students seldom drew reversed or illogical arrows but made many other errors, including a new type: picking up electrons and setting them down on a different atom.
  - Scores on arrow questions were higher than on product questions.
  - Lower scores went with implicit atoms, intramolecular reactions, assessment year, and the conformation in which reactants were drawn.
  - Students rarely expanded or mapped structures.
  — [Flynn & Featherstone 2017](https://doi.org/10.1039/c6rp00126b)
- **Other student-understanding studies:**
  - Graduate students used arrows instrumentally to reach a product (the title's own words, "it gets me to the product"). — [Bhattacharyya & Bodner 2005](https://doi.org/10.1021/ed082p1402)
  - Majors used the formalism in a meaningless, mechanical way. — [Ferguson & Bodner 2008](https://doi.org/10.1039/b806225k)
  - Interviews with 29 students found four categories of thinking, with electron movement underlying all of them. — [Galloway et al. 2017](https://doi.org/10.1039/c6rp00231e)
  - Faculty see arrow-based reasoning as a back-of-the-envelope way to generate plausible pathways. — [Bhattacharyya 2013](https://doi.org/10.1021/ed300765k)
  - Flynn's group teaches arrows before reactions ("mechanisms before reactions"). — [Flynn & Ogilvie 2015](https://doi.org/10.1021/ed500284d)
- **Grading practice.** Instructors often give credit for any reasonable mechanism that "follows the rules", though the rules are rarely written down in full (snippet). — [Rzepa blog](https://www.ch.imperial.ac.uk/rzepa/blog/?p=20464)

### Inferences
- **OrgoXR already follows the production pattern.** "Validate by electron bookkeeping" is the same approach as Pearson's Flows evaluator, and as the technical validation in mech-USPTO-31K: apply the arrows and compare the resulting structure. Exact matching of arrows is the weaker approach, because it wrongly rejects valid alternatives (pericyclic orientation, arrowhead on an atom vs on an incipient bond).
- **Bookkeeping alone accepts some wrong answers.** It accepts any arrow set that conserves electrons, including the chemically wrong hydroboration orientation. OrgoXR therefore needs four extra layers:
  - an adjacency rule: an arrow must move a pair to a location that shares an atom with its origin, which catches the "set down on a different atom" error;
  - valence and octet checks;
  - a handful of Pearson-style plausibility rules relevant to the core reactions: no arrow from H⁺ or another electron-less atom; no atom that both receives and supplies electrons; no X–H bond as nucleophile; no four-membered TS for proton transfer; carbocations allowed only where the mechanism permits;
  - an instructor-curated list of accepted alternatives per step.
- **Three-tier feedback.** (1) Canonical. (2) Acceptable alternative, with the reason it is acceptable. (3) Incorrect, with a diagnosed error type: wrong source, wrong sink, wrong direction, missing or extra arrow, valence violation, non-adjacent move, or electrons from an atom with none. These types match the literature.
- **XR interface implications:**
  - Pinch targets for atoms, for bonds (with σ and π lobes selectable separately), for lone pairs and for "incipient bond" midpoints.
  - Snap tolerances large enough for hand tracking.
  - Show the product implied by the student's arrows before final submission. This follows OrgChem101's emphasis on "draw products from arrows", the harder skill.

### Gaps
- I found no public documentation of how Sapling Learning or Achieve grades curved arrows.
- The exact checking logic of OrgChem101 and the Mechanisms app (matching a stored answer, rules, or simulation) is not described in what I could open.
- I could not confirm any relationship between Pearson's mechanism evaluators and ACE, although their terminology is similar.

---

## 8. How do the approaches compare for OrgoXR (inputs, cost at 10–30 atoms, Python availability, fit)?

### Takeaway
For a 12-week, laptop-only capstone, the best plan has four parts:
- **Arrow identity:** BE-matrix decomposition.
- **Timing:** normalized xTB bond orders, shown within a reaction-force TS window.
- **Physical cross-check:** IBO tracking on DFT single points, in PySCF under WSL.
- **Optional validation only:** ELF/BET, QTAIM and URVA.

ML resources are useful as validation data, not as arrow generators.

### Cited Findings
- PySCF IBO: Apache-2.0, and Windows requires WSL. — [ibo.py](https://github.com/pyscf/pyscf/blob/master/pyscf/lo/ibo.py); [install docs](https://pyscf.org/user/install.html)
- IboView: GPLv3. — [FreeBSD port](https://cgit.freebsd.org/ports/plain/science/iboview/Makefile)
- Multiwfn: free, with source code and executables. — [Lu 2024](https://doi.org/10.1063/5.0216272)
- ChemTools: GPL-3.0. — [GitHub](https://github.com/theochem/chemtools)
- critic2: custom licence (NOASSERTION). — [GitHub](https://github.com/aoterodelaroza/critic2)
- xtb: LGPL-3.0, prints WBOs above 0.10. — [GitHub](https://github.com/grimme-lab/xtb); [docs](https://xtb-docs.readthedocs.io/en/latest/properties.html)
- tblite: LGPL-3.0. — [GitHub](https://github.com/tblite/tblite)
- autodE: MIT. — [GitHub](https://github.com/duartegroup/autodE)
- pysisyphus: GPL-3.0. — [GitHub](https://github.com/eljost/pysisyphus)
- FlowER: MIT. — [GitHub](https://github.com/FongMunHong/FlowER)
- ELECTRO: GPL-3.0. — [GitHub](https://github.com/john-bradshaw/electro)
- MechFinder: custom licence. — [GitHub](https://github.com/snu-micc/MechFinder)
- URVA needs the reaction path Hamiltonian, i.e. curvature and local modes along the path. — [Kraka & Cremer 2010](https://doi.org/10.1021/ar900013p)
- Reaction-force and REF analysis work from energy and chemical-potential profiles along the IRC. — [Toro-Labbé 1999](https://doi.org/10.1021/jp984187g); [Echegaray & Toro-Labbé 2008](https://doi.org/10.1021/jp805225e)

### Inferences
Comparison table. Cost figures are my estimates for ~20 atoms on the stated laptop. Licences and capabilities come from the findings above.

| Approach | Input needed | Compute (est.) | Python availability / licence | Gives arrows? | Fit for OrgoXR |
|---|---|---|---|---|---|
| BE-matrix difference + decomposition (Dugundji–Ugi; ELECTRO/MechFinder-style source/sink) | Atom-mapped, consistently Kekulized Lewis structures of consecutive intermediates | Milliseconds | RDKit + own code; ELECTRO GPL-3.0 as reference | Yes, for bookkeeping. Unique for LEF; 2 solutions for cycles | **Core generator** (already planned); add enumeration of alternatives |
| Raw WBO crossing 0.5 | xTB WBO per frame | Negligible beyond the IRC | xtb/tblite, LGPL-3.0 | No (timing only) | **Replace**; fails for π and polar bonds |
| Normalized WBO progress p(s) | Same, plus the BE list of changing bonds | Negligible | NumPy | No (timing only) | **Primary timing rule** |
| IBO tracking (Knizia & Klein) | SCF (HF/DFT) orbitals per frame; IRC geometries | ~0.5–2 min per DFT single point; 30–50 frames per step | PySCF `lo.ibo` (Apache-2.0; WSL); IboView (GPLv3, GUI) | Yes: physically grounded identity and timing per arrow | **Cross-check** for ambiguous steps and timing calibration |
| ELF/BET | Wavefunction per frame, dense near catastrophes; basin analysis | Minutes per frame plus manual interpretation | Multiwfn (free with source; CLI scripting), TopMod (status unclear), ChemTools (GPL-3.0; ELF support unverified) | Yes, via BET interpretation (semi-manual) | Validation figure for 1 reaction (e.g. Diels–Alder) |
| QTAIM (DI/LDM, IQA/REG) | Wavefunction per frame; basin integration | Minutes per frame | Multiwfn; critic2 (custom licence); AIMLDM/ANANKE availability unverified | No (bond indices and energies) | Low; optional |
| URVA | IRC with Hessians or reaction-path Hamiltonian; local modes | xTB Hessians: seconds per frame | No verified open package; curvature can be coded in Python | No (phases and timing) | Moderate; phase segmentation only |
| Reaction force / REF | E(ξ) (and μ(ξ) from HOMO/LUMO) along the IRC | Negligible | NumPy | No (regions) | **High**: defines arrow display windows |
| ML (ELECTRO, FlowER, MechFinder) | Atom-mapped SMILES; trained models | Inference cheap; training unnecessary | FlowER MIT; ELECTRO GPL-3.0; MechFinder custom | Yes (predicted or template-based) | Generation: low. **Validation data and conventions: high** |
| Wavefunction tiles (Liu et al. 2018) | Sampled ab initio wavefunction | High; no packaged tool found | Not found | Yes (conceptual) | Cite for interpretation only |

### Gaps
- Every compute figure in the table is an estimate. A one-hour benchmark (one SN2 IRC, PySCF B3LYP/def2-SVP single points in WSL) would replace them with measured numbers.

---

## 9. What should OrgoXR do, and how should it validate the ≥90% agreement target?

### Takeaway
The proposal's design is sound and matches the literature: BE-difference arrows built from source/sink pairs, chained so each moves one pair, and student validation by applying the arrows. It needs four upgrades:
- Enumerate all minimal decompositions and treat cyclic ones as equivalence classes.
- Replace raw WBO 0.5 with normalized progress, or IBO progress, shown over a TS-region window.
- Add IBO cross-checks and plausibility rules.
- Measure agreement against *blind, independently drawn* instructor keys on at least ~100–150 arrows, reporting Wilson confidence intervals both before and after manual review.

### Cited Findings
Reference points for "how good is good":
- MechFinder's expert evaluation: 74 of 100 reactions scored perfectly and 97 scored above 0.9. — [Chen et al. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11316731/)
- FlowER's top-1 pathway accuracy: 88.8%. — [FlowER](https://arxiv.org/html/2502.12979v1)

Other findings the recommendations rely on:
- IBO-based mechanism classification stays the same across functionals and basis sets. — [Klein & Knizia 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6175160/)
- Pearson-style grading accepts resonance variants and multiple correct answers. — [Pearson Flows](https://help.pearsoncmg.com/mastering/authoring/simple_editor/Topics/chem_mech_flows_evaluator.htm)
- xtb prints only WBOs above 0.10. — [xtb docs](https://xtb-docs.readthedocs.io/en/latest/properties.html)
- PySCF needs WSL on Windows. — [PySCF docs](https://pyscf.org/user/install.html)

### Inferences
**Recommendations:**
1. **Keep the BE difference as the single source of truth for what changes.** Implement the Section 5 decomposer with enumeration of every minimal arrow set. Mark a step "auto" only when exactly one plausible solution remains after chemical priors; otherwise send it to the review tool with all alternatives shown.
2. **Store arrow sets as equivalence classes.** In the lesson JSON, store a canonical arrow set plus `accepted_alternatives`. Diels–Alder orientation, symmetric bromonium choices, and arrowhead-on-atom vs incipient bond should be pre-declared as equivalent. Use a source/sink encoding like mech-USPTO-31K's, with atom-map indices; for example `{"src": ["lp", 7], "snk": ["bond", 7, 3]}` plus timing fields.
3. **Add a cheap consistency gate on IRC endpoints.** Perceive bonds from each IRC endpoint geometry and compare them with the intended atom-mapped intermediate. Mismatches (e.g. an ion–dipole complex or an unexpected minimum) should block arrow generation for that step.
4. **Timing:**
   - Compute normalized p(s) for every bond in R, with B_R and B_P from the IRC endpoints, the |ΔB| ≥ ~0.3 filter and smoothing.
   - Use the full WBO matrix, not the printout above 0.10.
   - Lone-pair → bond arrows take the forming bond's time; bond → lone-pair arrows take the breaking bond's time; bond → bond arrows take the mean of the two.
   - Show all arrows of a concerted step from the start of the reaction-force TS region (minimum of F = −dE/dξ) to its end (maximum of F), and animate each arrow's fill from p = 0.1 to p = 0.9.
   - Show asynchronicity as the order in which arrows complete.
5. **Calibrate with IBOs.** For the ~25 core steps, run IBO tracking on 30–50 DFT single points per step under WSL. Compare the IBO arrow identity with the BE arrows, especially for hydroboration and bromonium formation, and compare IBO progress midpoints with the normalized-WBO midpoints. Report the descriptor dependence, such as ELF placing Diels–Alder σ formation after the TS.
6. **Plan around xTB implicit-solvent limits.** SN1 ionization or carbocation capture, and acid-catalysed proton transfers, may lack a TS. Use relaxed scans or a few explicit water molecules where needed, and label those profiles as scans in the UI.
7. **Student checker:**
   - Build the student's BE matrix by applying the drawn arrows.
   - Run the adjacency, valence/octet and electron-count checks.
   - Compare with the canonical result modulo resonance and pericyclic orientation.
   - Run 5–8 plausibility rules relevant to the core reactions.
   - Return three-tier feedback with error-type messages drawn from the literature taxonomy.
8. **Citations.** Cite [15] together with Knizia (2013) and Klein & Knizia (2018). Cite Dugundji & Ugi (1973) and Bradshaw et al. (2019) for the matrix and electron-path representation, and Pearson's Flows evaluator as the grading precedent.

**Validation plan for "≥90% agreement between automatic and instructor-checked arrows":**
1. **Define the unit.**
   - An *arrow* is a (source location, sink location) pair: LP(atom) or BOND(i,j) with atom-map indices.
   - *Step agreement* means the automatic arrow set equals the instructor set, modulo pre-declared equivalences.
   - Report arrow-level precision, recall and F1 as secondary metrics.
   - Report *timing* separately: the arrow midpoint lies inside the instructor-accepted frame window, or the instructor rates the timing "plausible" while scrubbing the animation.
2. **Build a blind key.** Two instructors or TAs independently draw arrows for every step on static structure sheets *before* seeing the automatic output. This avoids anchoring, which "checking" pre-drawn arrows would inflate.
   - Compute agreement between the two raters (percent agreement and Cohen's κ).
   - Adjudicate disagreements into a consensus key, and record the accepted alternatives at this stage.
3. **Size the test set.**
   - Uncertainty if the test set is just the core steps (my Wilson 95% calculations): 23 of 25 steps (92%) gives a 95% CI of [75.0%, 97.8%]; 27 of 30 (90%) gives [74.4%, 96.5%]. Neither supports a claim of ≥90%.
   - With more data the interval tightens: 90 of 100 gives [82.6%, 94.5%]; 135 of 150 gives [84.2%, 93.8%]; 180 of 200 gives [85.1%, 93.4%].
   - Recommended size: about 9 reaction families × 3–5 substrate, nucleophile or leaving-group variants, i.e. ~40–60 steps and ~100–150 arrows, from GFN2-xTB runs that are already cheap.
   - Pre-register the primary endpoint: step-level agreement ≥90%, with the Wilson lower bound reported.
4. **Report raw and reviewed results separately.** Report agreement (a) for raw automatic output *before* any manual review (primary) and (b) after review (secondary). Report the share of steps that needed review. Otherwise the review tool makes the target trivially true.
5. **Analyse the errors.** Classify every disagreement: orientation, source choice (lone pair vs π), sink representation, missing or extra arrow, ordering, endpoint or atom-mapping error, or timing. Expect cyclic steps (Diels–Alder, hydroboration, bromonium) to dominate. That is acceptable if they fall within the declared equivalence classes.
6. **Test the decomposer externally.** Run it on 500–2,000 random atom-mapped steps from mech-USPTO-31K and/or PMechDB, and report exact arrow-set agreement with their labels, orientation-insensitive for cycles. This is the statistically strong test of the bookkeeping layer.
7. **Cross-check with IBOs.** Report how well BE and IBO arrows agree in identity for the core steps, and the correlation between WBO-progress and IBO-progress midpoints.
8. **Validate the student checker.** Build a bank of attempts for each exercise:
   - canonical answers;
   - every accepted alternative;
   - at least one instance of each literature error type: no-electron source (e.g. from H⁺), non-adjacent "set down" move, reversed arrow, missing or extra arrow, pentavalent carbon or other valence violation, wrong sink.

   Then add pilot student attempts from a small class session if possible. Report the confusion matrix. My suggested targets are no false rejections of correct or alternative answers and at least 95% detection of error-type attempts.

### Gaps
- I found no published benchmark of automatic versus instructor arrows for textbook organic mechanisms. The ≥90% target has no literature baseline beyond large-dataset expert ratings (MechFinder) and pathway accuracies (FlowER).
- The cost and runtime of the IBO pass on the actual laptop are unmeasured.

---

## 10. Is proposal reference [15] correct?

### Takeaway
Reference [15] is **correct**. Authors, journal, volume, issue, pages and year all match Crossref. The only difference is typographic: the official title has an em dash ("…Mechanisms—Revealed…"). Adding the DOI is recommended.

### Cited Findings
- **Crossref record:**
  - Title: "Electron Flow in Reaction Mechanisms—Revealed from First Principles"
  - Authors: Gerald Knizia; Johannes E. M. N. Klein
  - Journal: *Angewandte Chemie International Edition*, vol. 54, issue 18, pp. 5518–5522
  - Print issue: 27 Apr 2015
  - DOI: 10.1002/anie.201410637
  — [Crossref/DOI](https://doi.org/10.1002/anie.201410637)
- **Europe PMC** lists it as "Electron flow in reaction mechanisms--revealed from first principles", *Angew Chem Int Ed Engl* 2015, with no open-access full text. — [Europe PMC search via REST](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1002/anie.201410637&format=json)

| Ref | As written in proposal | Status | Corrected citation (IEEE style) | DOI |
|---|---|---|---|---|
| [15] | G. Knizia and J. E. M. N. Klein, "Electron flow in reaction mechanisms revealed from first principles," Angew. Chem. Int. Ed., vol. 54, no. 18, pp. 5518–5522, 2015. | **Correct** (trivial punctuation: em dash omitted from the title) | G. Knizia and J. E. M. N. Klein, "Electron flow in reaction mechanisms—Revealed from first principles," *Angew. Chem. Int. Ed.*, vol. 54, no. 18, pp. 5518–5522, 2015, doi: 10.1002/anie.201410637. | [10.1002/anie.201410637](https://doi.org/10.1002/anie.201410637) |

Recommended companion references (all verified via Crossref):

| Purpose | Citation | DOI |
|---|---|---|
| IBO/IAO method definition (what PySCF implements) | G. Knizia, "Intrinsic atomic orbitals: An unbiased bridge between quantum theory and chemical concepts," *J. Chem. Theory Comput.*, vol. 9, no. 11, pp. 4834–4843, 2013. | [10.1021/ct400687b](https://doi.org/10.1021/ct400687b) |
| IBO-along-IRC protocol (charge-RMSD tracking, α/β handling) | J. E. M. N. Klein and G. Knizia, "cPCET versus HAT: A direct theoretical method for distinguishing X–H bond-activation mechanisms," *Angew. Chem. Int. Ed.*, vol. 57, no. 37, pp. 11913–11917, 2018. | [10.1002/anie.201805511](https://doi.org/10.1002/anie.201805511) |
| Competing first-principles view (ELF/BET) | J. Andrés, P. González-Navarrete, V. S. Safont, and B. Silvi, "Curly arrows, electron flow, and reaction mechanisms from the perspective of the bonding evolution theory," *Phys. Chem. Chem. Phys.*, vol. 19, no. 43, pp. 29031–29046, 2017. | [10.1039/c7cp06108k](https://doi.org/10.1039/c7cp06108k) |

### Inferences
- The proposal's in-text claim, that arrows can be grounded in first principles, is supported by [15]. However, the method OrgoXR actually implements (BE-matrix differences timed by WBO) is *not* the method of [15], which is IBO tracking. The proposal should either:
  - say that [15] motivates the approach and that OrgoXR uses a cheaper bookkeeping proxy validated against IBO tracking; or
  - implement the IBO cross-check described in Section 9.

### Gaps
- The exact print-issue date (27 Apr 2015) comes from Crossref's "published-print" field. It does not affect the citation.
