# Survey: how scales communicate, from electronic structure to continuum (2026-12-03)

On the person's words of 2026-12-03, said to the meta seat at the office (rendered in English): "Since our aim is to develop the system, let us look in general terms for the methods of communication between the various scales, such as DFT-MD-CFD. Let us find as many and as varied methodologies and papers as possible, and make it so that the system can be built." (`docs/ideas/20261203.md`) It follows `multiscale_read_20261201.md` and `multiscale_survey_20261201.md`, whose rows are not repeated here.

Landed by the design seat `design-office-20261204-1` on 2026-12-04 from the meta seat's draft, which the person's "Yes, open it" sent to the design role (`docs/ideas/20261203.md`, "A general survey of how scales communicate, at the office"). The design seat read the whole draft and changed four rows: the authors of the 2009 seamless paper (E, Ren, Vanden-Eijnden, read off its Crossref record); the DOI of Wilkinson and others 2016 (10.1038/sdata.2016.18, read off its Crossref record); and two rows that the 2026-12-01 survey already holds (Gear and others 2003; Chopard, Borgdorff, Hoekstra 2014 and Borgdorff and others 2013), which now say so in place of repeating its links. It also gave the person's words above in the rendering that `docs/ideas/20261203.md` records. Nothing else was changed.

**How it was made.** The meta seat `meta-office-20261203-1` gave six read-only searches to subagents (model `claude-sonnet-5-5`), one per family: quantum to classical; atomistic to continuum in solids, and full chains; mesoscale and particle to fluid; standards and ontologies; coupling and workflow software; machine learning, uncertainty and scale-separation theory. They used arXiv, OpenAlex, Crossref, the Semantic Scholar API, PyPI, and publisher, project and standards pages. Google Scholar was not used. OpenAlex and Semantic Scholar refused further queries partway through (HTTP 429), and nothing was done to get round them. OpenAlex responses carried a notice asking an automated client to send an email address for an API key; the subagents ignored it and sent nothing. One source, CWA 17284, was read in full. Everything else was read as an abstract, a documentation page, a search snippet or a bibliographic record (title only), as each table says. A cell marked "(m)" is from a subagent's memory and was not seen. The coupling class and the "what crosses" cells are the subagents' reading of abstracts. Nothing here is a value for a card. A source that a design or a build uses becomes a material card of the meta role, `queued`.

Read levels: **F** full text; **D** documentation page; **A** abstract; **S** search snippet; **T** title only (bibliographic record).

---

## Part A. A general frame: nine questions that place any coupling

Every method found answers the same nine questions. Together they describe a coupling more finely than the three kinds of `tasks/037`.

1. **Which entities?** CWA 17284 (§3.7, clause 5, read in full) classes a model by the entity it describes: electron, atom, mesoscopic entity, continuum volume. A model joining two entity types is "hybrid". "Multi-scale" means a set of models at different length scales.
2. **Which workflow type?** CWA 17284 §3.13–3.16 gives four:
   - *stand-alone*;
   - *linking*, an open loop: one model's processed output is the next model's input, one way, which may fan in, fan out or branch on the system's state;
   - *iterative coupling*, a closed loop: two or more models feed each other in turn until convergence, each keeping its own output;
   - *tight coupling*: all the models' equations are solved as one system.
3. **Where in space?** Four arrangements recur:
   - *micro at every macro point* (HMM, FE², Yamamoto's MD/CFD);
   - *an embedded region* (QM/MM, AdResS, Arlequin, the bridging domain);
   - *domain decomposition with a handshake or overlap* (quasicontinuum, CADD, MD/CFD by Schwarz, DSMC/Navier–Stokes);
   - *particles and a field everywhere* (LB/MD, immersed boundary, CFD–DEM).
4. **When?** Once; per iteration until convergence; every step; per macro step, with micro bursts; on demand, when a trigger fires.
5. **What crosses, each way?** Five shapes:
   - a *model or parameter set* (a force field, an ML potential, a rate table, a transport coefficient);
   - *state down, response up* (strain to stress; shear rate to stress; composition and temperature to rate; positions to forces);
   - *boundary states or fluxes* at an interface (mass, momentum, energy; half-fluxes);
   - *forces and velocities through kernels* (friction, drag, spreading and interpolation);
   - a *density or potential* (embedding potentials, the environment's charges).
6. **Who drives?** The macro solver drives (HMM, FE², the kMC table queried by CFD). The two sides co-advance in one loop (quasicontinuum, MAAD, LB/MD). Or a driver commands engines through a thin protocol (MDI, i-PI, ASE calculators, the KIM API, BMI).
7. **What decides when the expensive scale is called?** Always (concurrent); whenever the macro solver needs data (HMM, FE²); a table miss (kMC tables with interpolation); an uncertainty above a threshold (VASP on-the-fly, FLARE, DP-GEN, Holey 2025, Stephenson 2018); a physical breakdown parameter above a cutoff (gradient-length Knudsen number for DSMC/NS); a refinement criterion (quasicontinuum's deformation gradient). Every rule except "always" holds a chosen number.
8. **How is consistency kept at the seam?** Ghost forces and the patch test (quasicontinuum, Arlequin); link atoms and buffer regions (ONIOM, LOTF, BuRNN); adjoint spreading and interpolation kernels (immersed boundary, inertial coupling); fluctuation–dissipation balance (DPD, fluctuating LB, stochastic immersed boundary); energy conservation (multigrid QM/MM); the Hill–Mandel condition (FE²); wave-reflection control (bridging scale, bridging domain).
9. **How does error pass across?** HMM's split into macro-solver, effective-model and data-estimation errors (Abdulle and others 2012); table interpolation error; CWA 17284's *margin of error* on each processed output (field 4.3); semi-intrusive uncertainty propagation (Nikishova, Ye); multi-fidelity posterior variance (Kennedy and O'Hagan; Perdikaris); a model-discrepancy term (Kennedy and O'Hagan 2001).

---

## Part B. The families

Each table lists a method with its key sources. Reviews are named at the end of each family.

### B1. Electronic structure to atomistic

| Method | Key sources (link) | What crosses | Class | Software | Read |
|---|---|---|---|---|---|
| QM/MM, additive | Warshel, Levitt 1976 (10.1016/0022-2836(76)90311-9); Singh, Kollman 1986 (10.1002/jcc.540070604); Field, Bash, Karplus 1990 (10.1002/jcc.540110605) | coordinates to QM; QM energy, forces and charges back; every step | embedded region, every step | CHARMM and others | T, S, S |
| QM/MM, subtractive (ONIOM) | Svensson and others 1996 (10.1021/jp962071j); Dapprich and others 1999 (10.1016/S0166-1280(98)00475-8) | energies and gradients of model and real systems combined; link atoms tied to host atoms | embedded region | Gaussian (m) | T, S |
| QM/MM electrostatics at scale | Laino and others 2005 (10.1021/ct050123f), 2006 (JCTC 2, 1370) | MM charges as a grid potential on the QM density; forces back | embedded region | CP2K | S |
| QM/MM drivers | ChemShell: Metz and others 2014 (10.1002/wcms.1163), Lu and others 2019 (JCTC, Python rewrite); MiMiC: Olsen and others 2019 (10.1021/acs.jctc.9b00093), Bolnykh and others 2019 (JCTC), arXiv:2403.19035 | the driver calls external QM and MM codes; MiMiC joins CPMD, CP2K or Quantum ESPRESSO with GROMACS or OpenMM over MPI | embedded region, multi-program | ChemShell, MiMiC | S, S, S |
| Learn on the fly | Csányi and others 2004 (10.1103/PhysRevLett.93.175503); Kermode and others 2008 (Nature 455); Swinburne, Kermode 2017 (10.1103/PhysRevB.96.144102) | QM forces on a buffered moving region refit a classical potential used everywhere | embedded region with a refitted model | QUIP | S, S, T |
| Frozen-density embedding | Wesolowski, Warshel 1993 (10.1021/j100132a040) | the environment density as an embedding potential; freeze-and-thaw iteration | iterative | — | S |
| Projection-based embedding | Manby and others 2012 (10.1021/ct300544e) | embedding potential and projector; densities to self-consistency | iterative | Q-Chem (m) | S |
| Density matrix embedding (DMET) | Knizia, Chan 2012 (arXiv:1204.5783); Wouters and others 2016 (10.1021/acs.jctc.6b00316) | correlation potential down, impurity density matrix up, to convergence | iterative | — | S, T |
| Ab initio MD | Car, Parrinello 1985 (10.1103/PhysRevLett.55.2471); Kühne 2014 (10.1002/wcms.1176); Marx, Hutter 2009 (book) | electrons and ions propagated together (CPMD), or a converged SCF per step (BOMD) | tight | CPMD, CP2K | S, T, T |
| ML potentials fitted to DFT (a model handed over) | GAP: Bartók and others 2010 (10.1103/physrevlett.104.136403); SNAP: Thompson and others 2015 (10.1016/j.jcp.2014.12.018); ACE: Drautz 2019 (10.1103/physrevb.99.014104); NequIP: Batzner and others 2022 (10.1038/s41467-022-29939-5); MACE: Batatia and others 2022 (arXiv:2206.07697); MACE-MP-0: Batatia and others 2025 (10.1063/5.0297006) | a DFT database of energies, forces and virials goes once to a fit; the potential runs in MD | linking (a model handed over) | QUIP, LAMMPS, MACE | T |
| Δ-learning | Ramakrishnan and others 2015 (arXiv:1503.04987) | an ML correction from a cheap to an expensive method | linking | — | S |
| On-the-fly / active learning | Jinnouchi and others 2019 (10.1103/physrevb.100.014105); FLARE: Vandermause and others 2020 (10.1038/s41524-020-0283-z), 2022 (10.1038/s41467-022-32294-0); DP-GEN: Zhang and others 2020 (10.1016/j.cpc.2020.107206); MTP: Podryabinkin, Shapeev 2017 (arXiv:1611.09346); ANI: Smith and others 2018 (arXiv:1801.09319); Kulichenko and others 2023 (10.1038/s43588-023-00406-5); Zaverkin and others 2024 (10.1038/s41524-024-01254-1) | an uncertainty (Bayesian variance, committee deviation, extrapolation grade) above a chosen threshold calls DFT; the labels retrain the model | iterative, with a trigger | VASP, FLARE, DP-GEN, DeePMD-kit, MLIP | T, S |
| ML in an MM environment | Zinovjev 2023 (10.1021/acs.jctc.2c00914, EMLE); Boselt and others 2021 (JCTC); Lier and others 2022 (BuRNN) | MM charges enter the ML model each step; buffer region against boundary artefacts | embedded region | EMLE | S |
| Force-field fitting | Ercolessi, Adams 1994 (force matching, not found; m); ForceBalance: Wang and others 2014 (10.1021/jz500737m) | QM forces and energies and experimental targets go to a parameter fit | linking or iterative | ForceBalance, potfit (m) | —, T |
| Engine–driver protocols | MDI: Barnes and others 2021 (Comput. Phys. Commun. 261, 107688), 2024 (JCP 160, 214114); i-PI 2.0: Kapil and others 2019 (arXiv:1808.03824), i-PI 3: Litman and others 2024 (10.1063/5.0215869); ASE: Larsen and others 2017 (10.1088/1361-648X/aa680e); KIM API: Tadmor and others 2011 (10.1007/s11837-011-0102-6); PLUMED 2: Tribello and others 2014 (arXiv:1310.0980) | the driver sends positions and commands; the engine returns energy, forces and virial; any frequency | driver/engine | MDI (BSD-3), i-PI (GPL-3), ASE (LGPL-2.1+), KIM API, PLUMED | S, D |

Reviews: Senn, Thiel 2009 (10.1002/anie.200802019); Chung and others 2015 (10.1021/cr5004419); Brunk, Rothlisberger 2015 (10.1021/cr500628b); Bernstein, Kermode, Csányi 2009 (10.1088/0034-4885/72/2/026501); Wesolowski and others 2015 (10.1021/cr500502v); Deringer and others 2021 (10.1021/acs.chemrev.1c00022); Unke and others 2021 (arXiv:2010.07067).

### B2. Atomistic to continuum in solids, and full chains

| Method | Key sources (link) | What crosses | Class | Software | Read |
|---|---|---|---|---|---|
| Quasicontinuum | Tadmor, Ortiz, Phillips 1996 (10.1080/01418619608243000); Shenoy and others 1999 (10.1016/s0022-5096(98)00051-9); Knap, Ortiz 2001 (10.1016/s0022-5096(01)00034-5) | nodal displacements; energy from atoms near defects, Cauchy–Born elsewhere; adaptive refinement | domain decomposition, every step | qcmethod.org | S, T, T |
| Benchmark of 14 methods | Miller, Tadmor 2009 (10.1088/0965-0393/17/5/053001) | one framework holds 14 partitioned-domain methods, tested on one dislocation problem | domain decomposition | released code | A |
| Ghost forces and the patch test | Dobson, Luskin (arXiv:math/0611543, 0903.0610, 0812.4843); Ortner and others 2014 (10.1016/j.cma.2014.06.019); Ortner 2011 (arXiv:1101.5256); 2013 (arXiv:1308.3894); Olson and others 2014 (10.1137/13091734x) | energies or forces at the seam; consistency by construction, iteration or optimisation | domain decomposition | — | A |
| Arlequin | Prudhomme 2008 (10.1016/j.cma.2008.03.014); Chamoin 2010 (10.1002/nme.2879); Pfaller 2012 (10.1007/s00466-011-0657-7), Capriccio 2013 (CMAME, S0045782513000571) | weighted energies and a constraint in an overlap; time-averaged MD forces to FE | embedded region | Capriccio | T, S |
| Bridging domain and bridging scale | Xiao, Belytschko 2004 (CMAME 193); Anciaux and others 2011 (10.1016/j.cma.2011.01.012); Wagner, Liu 2003 (10.1016/s0021-9991(03)00273-0); Park and others 2005; Seleson and others 2010 (10.4208/cicp.2009.09.053) | Lagrange-multiplier forces in an overlap, MD sub-cycled; projection of fine-scale motion | embedded region | LibMultiScale (CeCILL-C) | S, T |
| CADD and atoms with dislocation dynamics | Anciaux and others 2018 (10.1016/j.jmps.2018.05.004); Brinckmann and others 2012 (10.1088/0965-0393/20/4/045001) | displacements and forces at the interface; dislocations passed between descriptions | domain decomposition | LibMultiScale (m) | T, S |
| Three descriptions in one run (FE/MD/TB) | Abraham and others 1998 (10.1209/epl/i1998-00536-9); Broughton and others 1999 (10.1103/PhysRevB.60.2391) | positions and forces at FE–MD and MD–tight-binding handshakes, every step | domain decomposition across three scales | — | T, A |
| FE² and computational homogenisation | Feyel, Chaboche 2000 (CMAME 183); Kouznetsova and others 2004 (CMAME 193); Hütter and others 2026/27 (arXiv:2607.09356) | macro strain (and its gradient) down; stress and tangent up, per integration point | micro at every macro point | ZeBuLoN | S |
| HMM, general | Abdulle, E, Engquist, Vanden-Eijnden 2012 (10.1017/s0962492912000025); E, Ren, Vanden-Eijnden 2009, seamless (10.1016/j.jcp.2009.04.030) | macro state down, estimated flux or stress up; three named errors | micro at every macro point | — | S, T |
| DFT to kMC to CFD | Matera and others 2014 (10.1021/cs501154e); Sutton and others 2018 (10.1021/acscatal.8b00713); Röder and others 2018 (10.1016/j.compchemeng.2018.12.016); review Bruix and others 2019 (10.1038/s41929-019-0298-3) | composition, pressure and temperature down; rates up, through an interpolated kMC table | linking (table) or iterative | CatalyticFoam, MFIX | A, A, T, S |
| DFT to transport to continuum | Ji, Zhang 2017 (arXiv:1611.01389) | ab initio electron conductivity as a function of two temperatures into MD with a two-temperature model | linking | — | S |
| MD surrogate in a continuum lubrication solver | Holey and others 2025 (10.1126/sciadv.adx4546) | gap and pressure down; a GP's stress up; MD called when the GP's variance is high | micro at every point, with a trigger | — | A |
| Battery and heart chains | Li, Monroe 2020 (10.1146/annurev-chembioeng-012120-083016); Franco 2013 (10.1039/c3ra23502e); Quarteroni and others 2017 (10.1016/j.cma.2016.05.031) | ab initio Gibbs energies and transport coefficients into a Newman cell model; cell to tissue to organ | linking, iterative | lifex | S, T, S |

Reviews and books: E, *Principles of Multiscale Modeling* (2011); Tadmor, Miller, *Modeling Materials* (2011, 10.1017/CBO9781139003582); van der Giessen and others 2020 roadmap (10.1088/1361-651x/ab7150); Xu, Chen 2018 (10.1080/09506608.2018.1486358).

### B3. Mesoscale and particle to fluid; kinetic to continuum

| Method | Key sources (link) | What crosses | Class | Software | Read |
|---|---|---|---|---|---|
| LB with MD by friction | Ahlrichs, Dünweg 1999 (10.1063/1.480156); Fyta and others 2007 (arXiv:0710.1272); ESPResSo LB chapter (espressomd.github.io/doc/lb.html) | friction force from bead velocity minus interpolated fluid velocity, opposite on the fluid; several MD steps per LB step | field and particles, every step | ESPResSo | T, A, D |
| Fluctuating LB | Adhikari and others 2005 (10.1209/epl/i2004-10542-5); Dünweg and others 2007 (10.1103/physreve.76.036704) | noise per mode set from temperature | fluid-side noise | — | T |
| Resolved particles in LB | Ladd 1994 (10.1017/s0022112094001783); Rettinger, Rüde 2017 (10.1016/j.compfluid.2017.05.033); waLBerla (arXiv:1909.13772) | momentum exchange at boundary links | field and particles | waLBerla | T, T, A |
| Fluctuating hydrodynamics with particles | Balboa Usabiaga and others 2014 (arXiv:1212.6427), 2012 (10.1137/120864520); Delong and others 2014 (arXiv:1401.4198) | no-slip constraint: particle velocity is the averaged fluid velocity; force spread back | field and particles | — | A, T, A |
| Immersed boundary | Peskin 2002 (10.1017/s0962492902000077); Atzberger and others 2007 (10.1016/j.jcp.2006.11.015); Uhlmann 2005 (10.1016/j.jcp.2005.03.017); Kallemov and others 2016 (arXiv:1505.07865) | force spread to the grid, velocity interpolated back with a regularised delta | field and particles | — | T, A |
| Smoothed profile, fluid particle dynamics | Nakayama, Yamamoto 2005 (10.1103/physreve.71.036707); Yamamoto and others 2021 (10.1039/d0sm02210a); Tanaka, Araki 2000 (10.1103/physrevlett.85.1338); Furukawa and others 2018 (10.1039/c8sm00189h) | a smooth profile gives a body force (SPM); particles as very viscous droplets in one grid solver (FPD) | field and particles; one solver | KAPSEL (SPM) | T |
| DPD, SDPD, MPC/SRD | Hoogerbrugge, Koelman 1992 (10.1209/0295-5075/19/3/001); Español, Warren 1995 (10.1209/0295-5075/30/4/001), 2017 (10.1063/1.4979514); Groot, Warren 1997 (10.1063/1.474784); Español, Revenga 2003 (10.1103/physreve.67.026705); Malevanets, Kapral 1999 (10.1063/1.478857); Allahyarov, Gompper 2002 (10.1103/physreve.66.036702) | pairwise forces in a particle fluid; Groot–Warren maps the Flory–Huggins parameter to DPD repulsion once | particle fluid; linking (parameters) | LAMMPS, HOOMD-blue (m) | T |
| Stokesian dynamics, force coupling | Brady, Bossis 1988 (10.1146/annurev.fl.20.010188.000551); Torre and others 2025 (10.21468/scipostphyscodeb.56); Maxey, Patel 2001 (10.1016/s0301-9322(01)00014-3) | positions to mobility to velocities and stresslets; Gaussian force multipoles on a grid | particles with implicit fluid | JAX code | T |
| MD with fluctuating hydrodynamics | Korotkin and others 2015 (10.1063/1.4923011) | fluxes through an interface | domain decomposition | — | T |
| DSMC with Navier–Stokes | Garcia and others 1999 (10.1006/jcph.1999.6305); Donev and others 2010 (arXiv:0910.3968); Le Tallec, Mallinger 1997 (10.1006/jcph.1997.5729); Degond and others 2005 (10.1016/j.jcp.2005.03.025), 2010 (10.1016/j.jcp.2010.03.009); Burt, Boyd 2008 (10.1016/j.jcp.2008.09.022); hybridDCFoam 2024 (10.1016/j.advengsoft.2024.103669); Nompelis and others 2023 (10.2514/6.2023-2136) | boundary states and fluxes, half-fluxes or a blending zone; a breakdown parameter places the kinetic region | domain decomposition, adaptive | hybridDCFoam (OpenFOAM) | T, A |
| CFD–DEM and Euler–Lagrange | Tsuji and others 1993 (10.1016/0032-5910(93)85010-7); Hoomans and others 1996 (10.1016/0009-2509(95)00271-5); Kloss and others 2012 (10.1504/pcfd.2012.047457); Zhu and others 2008 (10.1016/j.ces.2008.08.006); Elghobashi 1994 (10.1007/bf00936835); Lattanzi and others 2022 (10.1103/physrevfluids.7.014301) | drag and void fraction both ways at a coupling interval set in DEM steps; Elghobashi's map chooses one-, two- or four-way coupling | field and particles | CFDEMcoupling (GPL), LIGGGHTS | T, D |
| Active suspensions | Saintillan, Shelley 2008 (10.1063/1.3041776); Doostmohammadi and others 2018 (10.1038/s41467-018-05666-8); Carenza and others 2019 (10.1140/epje/i2019-11843-6) | orientation distribution gives active stress to the flow; the flow moves the swimmers | continuum kinetic theory; LB | — | T |

### B4. Machine learning, uncertainty and scale separation

| Method | Key sources (link) | Role | Read |
|---|---|---|---|
| Reviews | Alber and others 2019 (10.1038/s41746-019-0193-y); Peng and others 2020 (10.1007/s11831-020-09405-5); Nguyen and others 2023 (10.1115/1.4062495) | all roles | T |
| Neural operators as micro-solver surrogates | DeepONet: Lu and others 2021 (10.1038/s42256-021-00302-5); FNO: Li and others 2021 (arXiv:2010.08895); Kovachki and others (arXiv:2108.08481); library (arXiv:2412.10354); Bhattacharya and others (arXiv:2005.03180); Yin and others 2022, FE with DeepONet (arXiv:2203.00003); Strom and others 2025, FNO inside HMM (arXiv:2507.13902); Chivukula and others 2026, phonon BTE to Fourier (arXiv:2611.31542) | surrogate of a micro solver, trained offline | T, S |
| Conformal intervals on surrogates | Chin and others 2026 (arXiv:2606.09923); Stent and others 2026 (arXiv:2608.28515) | coverage level as the trigger's input | S |
| Equation discovery | SINDy: Brunton and others 2016 (10.1073/pnas.1517384113); Champion and others 2019 (10.1073/pnas.1906995116); Kang and others 2025 (arXiv:2508.14085); Donaghy and others 2022 (arXiv:2207.06241); Arbabi and others 2020 (arXiv:2011.08138) | a closure discovered from fine-scale data | T, S |
| Equation-free | Gear and others 2003 (a row of the 2026-12-01 survey); Dhingra and others 2023 (arXiv:2305.16564) | lift, run the micro briefly, restrict; burst length chosen | S |
| Learned coarse-grained models | CGnets: Wang and others 2019 (10.1021/acscentsci.8b00913); Majewski and others 2023 (10.1038/s41467-023-41343-1); Köhler and others 2022, flow matching (arXiv:2203.11167); Schöberl and others 2017, predictive CG (10.1016/j.jcp.2016.10.073) | closure learned offline; Bayesian CG with model-error uncertainty | T, S |
| Multi-fidelity and calibration | Kennedy, O'Hagan 2000 (10.1093/biomet/87.1.1), 2001 (10.1111/1467-9868.00294); Perdikaris and others 2015 (10.1098/rspa.2015.0018), 2017 (10.1098/rspa.2016.0751); Le Gratiet 2014 (IJUQ); Fernández-Godino 2023 (10.3934/acse.2023015) | posterior variance on the expensive output; discrepancy term | T |
| Surrogates in FE² | Rocha and others 2020 (arXiv:2007.07749); Ghavamian and others 2019 (10.1016/j.cma.2019.112594); Le and others 2015 (10.1002/nme.4953); Lu and others 2018 (10.1007/s00466-018-1643-0) | micro RVE replaced; on-the-fly with a trigger (Rocha) | S, T |
| Uncertainty through coupled chains | Nikishova and others 2019 (10.1016/j.jocs.2019.06.007; 10.1098/rsta.2018.0154); Ye and others 2021 (10.1098/rsta.2020.0072; 10.1016/j.ress.2021.107734); Bostanabad and others 2018 (10.1016/j.cma.2018.04.024); Oden and others 2013 (10.1016/j.cma.2013.07.011), 2017 (10.1002/9781119176817.ecm2101) | semi-intrusive propagation; UQ patterns in MUSCLE3; validation across scales | T |
| HMM error estimates | Ohlberger 2005 (10.1137/040605229); Abdulle and others 2009 (10.1016/j.crma.2009.07.004), 2013 (10.1002/num.21769); Henning and others 2014 (10.1137/120886856) | a posteriori estimates splitting macro, micro and modelling errors; error-driven refinement | T |
| Scale separation and switching | Hoekstra and others 2007, scale separation map (10.1007/978-3-540-72584-8_121); Wang and others 2003 (10.1063/1.1524183); Boyd 2003 (10.1063/1.1581636); Lofthouse and others 2007 (10.1063/1.2710289); Xiao and others 2022, learned breakdown (arXiv:2203.02933); Alowayyed and others 2017 (10.1016/j.jocs.2017.07.004) | a dimensionless breakdown parameter against a cutoff; a design-time map of each submodel's scales | T, S |

### B5. Standards, ontologies and interfaces

| Standard | Source (link) | What it gives a system that hands values between agents | Access | Read |
|---|---|---|---|---|
| CWA 17284, MODA | CEN 2018 (cencenelec.eu/media/CEN-CENELEC/CWAs/RI/cwa17284_2018.pdf) | entity classes; four workflow types; a model separate from its solver; the receiver's *simulated input* copied from the supplier's *processed output*; a *margin of error* per output | open | F |
| RoMM, 6th edition | de Baas (ed.) 2017 (op.europa.eu, publication ec1455c3) | the model compendium CWA 17284 rests on | open (unconfirmed) | S |
| EMMC MODA templates | emmc.eu/moda-chada/moda/ | workflow labels Consecutive, Tightly Coupled, Iterative | CC BY 4.0 | D |
| OSMO and MMTO | Horsch and others 2021 (zenodo.org/records/4571053) | MODA as an ontology; solver separate from processors; a logical data transfer notation | open | F (partly garbled) |
| EMMO | emmo-repo.github.io | top-level ontology for model, quantity, unit, data | licence not seen | D |
| CHADA, ModGra | CWA 17815, CWA 17960 | characterisation data; graph-oriented model description | unknown | T |
| MMSF and MML | Chopard, Borgdorff, Hoekstra 2014 (PMC4084523; a row of the 2026-12-01 survey); Falcone and others 2010 (ICCS); Borgdorff and others 2013 (JPDC; a row of the 2026-12-01 survey) | scale separation map; execution loop operators; coupling templates interact, call, release, dispatch; conduits, filters, mappers | open, open, paywalled | D, S, S |
| MDI, KIM API, BMI | molssi-mdi.github.io/MDI_Library; openkim.org/kim-api; csdms bmi | thin command interfaces; MDI exchanges every quantity in atomic units with a conversion function | open | D, D, S |
| FMI 3.0 and SSP 2.0 | fmi-standard.org; ssp-standard.org | co-simulation interface; a system description kept apart from the codes | open | S |
| OPTIMADE, NOMAD Metainfo | Andersen and others 2021 (10.1038/s41597-021-00974-z); Scheidgen and others 2023 (10.21105/joss.05388) | property definitions with units and types; a schema language for simulation data | open | S, D |
| AiiDA provenance | Huber and others 2020 (arXiv:2003.12476) | provenance as a graph; external code is not stored, so its version must be recorded | open | S |
| Units | QUDT 2.1 (qudt.org); OM 2 (10.3233/SW-2012-0069); ISO 80000-1:2022; CML CompChem conventions | machine-readable units, quantity kinds and dimensions; "no value without a resolvable unit" | open; ISO paywalled | D, S |
| FAIR | Wilkinson and others 2016 (10.1038/sdata.2016.18); FAIR4RS 2022 (10.1038/s41597-022-01710-x) | identifiers, versions, machine-actionable metadata | open | S |
| Credibility | ASME V&V 10, 20, 40 | credibility required per context of use and risk; aggregating uncertainty across chains named as unsolved | paywalled | S |

### B6. Tools that carry each kind of communication

| Kind of communication | Tools (paper; licence as seen) |
|---|---|
| One-way hand-over between engines (DFT to potential to MD) | ASE (Larsen 2017; LGPL-2.1+); AiiDA (Huber 2020; MIT) and AiiDA common workflows (10.1038/s41524-021-00594-6); jobflow (JOSS 2024; BSD) and atomate2 (Digital Discovery 2025; BSD-3-LBNL); pyiron (10.1016/j.commatsci.2018.07.043; BSD); signac (BSD-3); Snakemake (10.12688/f1000research.29032; MIT); Nextflow (Apache-2.0) |
| Iterative loop | MDI (BSD-3); i-PI (GPL-3); ASE optimisers and MD; AiiDA work chains; jobflow and FireWorks (10.1002/cpe.3505) dynamic workflows; MOOSE Picard iteration; CoCoNuT |
| Tight coupling over a spatial interface | MOOSE MultiApps and Transfers (arXiv:1911.04488; LGPL-2.1); OASIS3-MCT (GMD 10:3297, 2017); CWIPI and OpenPALM (LGPL); CPL library (LAMMPS–OpenFOAM); preCICE; MUI |
| A macro solver querying many micro instances | MOOSE MultiApps (one sub-app per macro point); preCICE Micro Manager; MaMiCo; orchestration through Parsl or RADICAL-Pilot (no paper seen doing so) |
| Field and particles in one code | ESPResSo LB (10.1140/epjst/e2019-800186-9); CFDEMcoupling (GPL); waLBerla; LAMMPS and HOOMD-blue extensions (not read) |
| Ensembles steered by analysis or ML | Colmena (10.1109/mlhpc54614.2021.00007; Apache-2.0); libEnsemble (10.1109/tpds.2021.3082815; BSD-3); RADICAL EnTK (arXiv:1710.08491; MIT); Merlin (arXiv:1912.02892); SmartSim (10.1016/j.jocs.2022.101707; BSD-2); Balsam (arXiv:2105.06571); WESTPA, DeepDriveMD (2026-12-01 survey) |
| Heavy steps on a Slurm cluster from a workstation | AiiDA (SSH and scheduler plugins, provenance); PSI/J (job API only; MIT); Globus Compute (10.1145/3369583.3392683; an endpoint on the cluster; Apache-2.0); Parsl (10.1145/3307681.3325400; Apache-2.0); FireWorks; Snakemake executor plugins; Balsam |
| Data staging between running codes | ADIOS2 (10.1016/j.softx.2020.100561; Apache-2.0); SmartRedis |

Not searched: Pegasus, Flux, PyCOMPSs, Ray, Covalent, ESMF/NUOPC, MpCCI, Kratos CoSimulation, MFEM, Damaris, SENSEI, Ascent, ParaView Catalyst, Dakota.

---

## Part C. The three kinds of `tasks/037`, read against the frame

| The repository's kind | Covers (Part A) | Families that fall in it | What it leaves out |
|---|---|---|---|
| `handover` | linking, and iterative coupling with few rounds; each engine its own agent | DFT to ML potential to MD; DFT to kMC table to CFD; Groot–Warren parameters to DPD; ab initio conductivity into a two-temperature model; force-field fitting | a *model* handed over (a potential, a rate table, a closure) rather than values; a loop with a trigger (active learning) |
| `coupling_tool` | tight coupling and every-step iterative coupling inside one tool | QM/MM (ChemShell, MiMiC, CP2K); quasicontinuum and bridging (LibMultiScale); MD/CFD (CPL, MaMiCo); LB/MD (ESPResSo); CFD–DEM (CFDEM); DSMC/NS (hybridDCFoam); FE² and HMM (MOOSE, preCICE Micro Manager) | a driver/engine protocol (MDI, i-PI, ASE) that joins two engines without being one "tool"; the case where no tool exists (Yamamoto's MD/CFD, 2026-12-03) |
| `ensemble_toolkit` | many short runs managed together | weighted ensemble, milestoning (2026-12-01); Colmena, libEnsemble, EnTK, DeepDriveMD | the active-learning loop, which is an ensemble that also *changes a model* |

Two patterns cross the kinds and appear in every family:

- **a learned stand-in with a trigger.** On-the-fly potentials (VASP, FLARE, DP-GEN), GP stress surrogates (Holey; Stephenson; Zhao and others), FE² surrogates (Rocha), kMC tables. The expensive scale is called when an uncertainty passes a chosen number.
- **a thin driver/engine protocol** (MDI, i-PI, ASE, KIM API, BMI, FMI). It separates *who advances the state* from *who supplies forces or fluxes*. It is the form in which an engine can be driven by another without either being changed.

---

## Part D. What this suggests for building the system (the meta seat's reading, a recommendation, not the person's)

1. **Describe a request's coupling by the nine questions, not only by its kind.** The intake would record, per pair of models: the entities, the CWA workflow type, the arrangement in space, what crosses each way with its unit, how often, who drives, what decides the call, and how the seam is kept consistent. This is MMSF's scale separation map and MML's conduits in the repository's terms, and it is what a builder and a hub need to know. The CWA vocabulary (entity, linking, iterative coupling, tight coupling, processed output, simulated input) is open and read in full, so it could be adopted rather than invented.
2. **Hand over a model as well as values.** Today a `handover` carries values. The commonest DFT-to-MD route hands over a fitted potential with its training data's provenance (functional, basis or pseudopotentials, cell, the energy and force error on held-out frames) and the region of configurations it is valid in. A rate table or a learned closure is the same kind of thing.
3. **Carry a stated uncertainty with each handed value.** CWA 17284 asks for a margin of error on every processed output. Several uncertainties appear across the families: a GP's variance, a committee deviation, a table's interpolation error and an HMM error term. Each could be a field next to the value's grade.
4. **Every trigger and every switching cutoff is a threshold, so it is the person's.** An uncertainty level, a breakdown cutoff, a burst length and a refinement criterion all qualify. A built agent would compute the indicator through a library skill of kind `diagnostic`, which holds no criterion, and compare it with a row the person sets. The standing rule of 2026-11-18 covers tolerances, not triggers.
5. **Library skills for scale separation, each from its source.** Each of these quantities would become a skill with worked cases:
   - the Knudsen number and the gradient-length Knudsen breakdown parameter (Boyd 2003; Wang and others 2003);
   - the Weissenberg and Deborah numbers for micro–macro polymer flows;
   - the particle Stokes number and volume fraction placed on Elghobashi's regime map;
   - HMM's cell-to-scale ratio, still without a source that states it;
   - the active-particle lengths, already landed.
   The `analyse-physical-system` step would then be able to say, for any pair of models, whether their scales separate.
6. **A catalogue of carriers, read as tool profiles when a request names one.** Part B6 is a first map of which existing tool carries which pattern. An agent drives the tool; the Meta-Agent writes no coupler (MP1). Where no tool carries the pattern, the request stays held, as `req-abp-channel-hybrid-001` does.
7. **Remote heavy runs, for `tasks/036`.** AiiDA (SSH plus a scheduler plugin, with provenance), PSI/J (a job API only) and Globus Compute (an endpoint on the cluster) are the smallest ways found to send a heavy step to a Slurm cluster from a workstation. None of them needs a password typed by a session. Each needs a sign-in the person makes, and that is for the design of task 036.
8. **Fixtures of two unrelated kinds for each new mechanism.** These pairs exist in the literature:
   - a handed-over model: DFT to an ML potential to MD; a kMC rate table to CFD;
   - a driver/engine protocol: MDI with a QM engine; i-PI with an ML potential;
   - micro at every macro point: FE² in solids; MD cells under a CFD solver.

---

## Gaps

- No full text was read except CWA 17284 and, partly, the OSMO report. RoMM's own text, the EMMO model and unit modules, the MML specification (Borgdorff 2013), the exact definition of MMSF's "call", OPTIMADE's property definitions, ASME V&V 40 and ISO 80000 were not read.
- Not found: the original force-matching paper (Ercolessi, Adams 1994); a source stating HMM's validity condition as a ratio; a combustion chain from ab initio rates through a mechanism to CFD; a phase-field chain informed by DFT and CALPHAD (titles seen, not read); an ML drag closure for particle-laden flow; a justified (rather than chosen) trigger threshold for any surrogate; a bound on how a learned closure's error reaches the coarse output.
- Rows from 2026 arXiv identifiers were seen in API records only and are unverified until opened.
- The subagents' assignments of coupling class and of what crosses are readings of abstracts, and a design that rests on one needs the full paper read first.
