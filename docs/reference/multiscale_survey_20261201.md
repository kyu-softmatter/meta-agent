# Survey: multiscale simulation papers of the same kinds as Yamamoto's and Ahn's (2026-12-01)

On the person's words of 2026-12-01: "내가 아는 사람들이 별로 없어서 두명의 논문을 줬을 뿐인데, 비슷한 유형의 멀티스케일 논문들을 구글스칼라, 아카이브에서 찾아서 정리해봐" (I only gave two people's papers because I don't know many; find multiscale papers of similar kinds on Google Scholar and arXiv, and organise them; `docs/ideas/20261201.md`). It follows `multiscale_read_20261201.md`.

How it was made: the design seat `design-macbook-20261201-1` gave the search to a subagent, read-only. Google Scholar refused automated access (a verification page), so the search used arXiv, the Semantic Scholar and OpenAlex APIs, PubMed Central and author-hosted PDFs. ScienceDirect and Springer Link refused their article pages. Every row was found in a search result or an API record. "abstract" means its abstract was read; "snippet" means only search-result fragments of it were read; "title only" means no abstract was found. The seat itself opened two of the newest rows on arXiv (arXiv:2611.38856, arXiv:2604.24138) and found them as listed; it did not open the others. No full text was read, so nothing here is a value for a card. Each source a design or a build uses becomes a material card of the meta role, `queued`.

## 1. Concurrent particle–continuum coupling for complex fluids (no constitutive equation; Yamamoto's kind)

| Authors | Title | Venue, year | Link | What it does | Read |
|---|---|---|---|---|---|
| E, Engquist | The Heterogeneous Multiscale Methods | Commun. Math. Sci., 2003 | https://doi.org/10.4310/CMS.2003.v1.n1.a8 | HMM: a macro solver that asks a micro solver for the data no macroscopic model gives | abstract |
| E, Engquist, Li, Ren, Vanden-Eijnden | Heterogeneous Multiscale Methods: A Review | Commun. Comput. Phys., 2007 | https://doi.org/10.4208/cicp.2007.v2.p367 | HMM's design principles and obstacles | abstract |
| Ren, E | Heterogeneous multiscale method for the modeling of complex fluids and micro-fluidics | J. Comput. Phys., 2005 | https://doi.org/10.1016/j.jcp.2004.10.001 | MD supplies the stress or boundary conditions to continuum hydrodynamics | abstract |
| Laso, Öttinger | CONNFFESSIT | J. Non-Newtonian Fluid Mech., 1993 | https://doi.org/10.1016/0377-0257(93)80042-A | finite elements with stochastic polymer molecules giving the stress | snippet |
| Hulsen, van Heel, van den Brule | Brownian configuration fields | J. Non-Newtonian Fluid Mech., 1997 | https://doi.org/10.1016/S0377-0257(96)01503-0 | configuration fields convected by the flow in place of tracked molecules | snippet |
| Keunings | Micro-macro methods for viscoelastic flow | Rheology Reviews, 2004 | https://web.math.ucsb.edu/~hdc/COMPLEX_FLUIDS/Keunings.pdf | survey of kinetic theory coupled to continuum mechanics without closure | abstract |
| Gear, Hyman, Kevrekidis, Kevrekidis, Runborg, Theodoropoulos | Equation-free, coarse-grained multiscale computation | Commun. Math. Sci., 2003 | https://doi.org/10.4310/CMS.2003.v1.n4.a5 | system-level tasks by short calls to a micro simulator | abstract |
| Ilg, Öttinger, Kröger | Systematic time-scale-bridging MD applied to flowing polymer melts | Phys. Rev. E, 2009 | https://doi.org/10.1103/PhysRevE.79.011802 | low-noise time-scale bridging for polymers under homogeneous flow | abstract |
| De | Propagation of the longitudinal velocity in a polymer melt in a cylinder, a scale-bridging method | Phys. Rev. E, 2013 | https://doi.org/10.1103/PhysRevE.88.052311 | constitutive-equation-free NEMD/continuum bridge, extended to pipe flow | abstract |
| Sato, Harada, Taniguchi | Multiscale simulations of a well-entangled melt in a contraction–expansion channel | Macromolecules, 2019 | https://doi.org/10.1021/acs.macromol.8b00649 | macro model and an entangled-polymer model exchanging velocity gradient and stress | abstract |
| Borg, Lockerby, Reese | Fluid simulations with atomistic resolution: field-wise coupling | J. Comput. Phys., 2013 | https://doi.org/10.1016/j.jcp.2013.08.022 | MD as a local refinement correcting the Navier–Stokes closure | abstract |
| Zhao, Li, Caswell, Ouyang, Karniadakis | Active learning of constitutive relation from mesoscopic dynamics | J. Comput. Phys., 2018 | https://arxiv.org/abs/1709.06228 | a Gaussian process learns the stress from DPD runs on the fly | abstract |
| Zhao, Li, Wang, Caswell, Ouyang, Karniadakis | Active- and transfer-learning for micro–macro coupling of viscoelastic flows | J. Comput. Phys., 2021 | https://arxiv.org/abs/2005.04382 | micro runs only when the surrogate needs them; the closure transfers to a new geometry | abstract |
| Stephenson, Kermode, Lockerby | On-the-fly Gaussian process regression in multiscale fluid modelling | Microfluid. Nanofluid., 2018 | https://doi.org/10.1007/s10404-018-2164-z | a surrogate replaces MD; a new MD run starts when its uncertainty passes a threshold | abstract |
| Seryo, Sato, Molina, Taniguchi | Learning the constitutive relation of polymeric flows with memory | Phys. Rev. Research, 2020 | https://arxiv.org/abs/2008.02000 | a history-dependent stress learned from dumbbell simulations | abstract |
| Molina and others (author list not settled) | Machine-learned constitutive relations for well-entangled melts | Phys. Fluids, 2023 | https://doi.org/10.1063/5.0156272 | the same scheme for well-entangled melts | abstract |
| Patiño-Nariño, Moreno, Ellero | Lagrangian Heterogeneous Multiscale Method (LHMM), DPD–SPH | arXiv, 2025 | https://arxiv.org/abs/2512.13267 | DPD polymer domains on each SPH particle; no constitutive model | abstract |
| Patiño-Nariño, Moreno, Ellero | Polymer-resolved multiscale simulation of elastic instability in porous media | arXiv, 2026 | https://arxiv.org/abs/2611.38856 | LHMM on cylinder arrays | abstract; opened by the seat |
| Sato, Yoshimoto | Recent developments on multiscale simulations for rheology and complex flow of polymers (review) | Korea-Australia Rheol. J., 2024 | https://doi.org/10.1007/s13367-024-00112-2 | review, with machine-learning methods | abstract |
| Yasuda and others | Synchronized molecular dynamics method for thin-layer flows of complex fluids | Phys. Fluids, 2026 | https://arxiv.org/abs/2604.24138 | sparse MD cells synchronised with a lubrication model; the seed group's newest | abstract; opened by the seat |

## 2. Domain decomposition between a molecular region and a continuum region

| Authors | Title | Venue, year | Link | What it does | Read |
|---|---|---|---|---|---|
| O'Connell, Thompson | MD–continuum hybrid computations | Phys. Rev. E, 1995 | https://doi.org/10.1103/PhysRevE.52.R5792 | MD constrained near the interface with a continuum solver | abstract |
| Hadjiconstantinou, Patera | Heterogeneous atomistic-continuum representations for dense fluids | Int. J. Mod. Phys. C, 1997 | https://doi.org/10.1142/S0129183197000837 | Schwarz alternating method over overlapping subdomains | abstract |
| Flekkøy, Wagner, Feder | Hybrid model for combined particle and continuum dynamics | Europhys. Lett., 2000 | https://doi.org/10.1209/epl/i2000-00434-8 | symmetric flux-based coupling | abstract |
| Delgado-Buscalioni, Coveney | Continuum-particle hybrid coupling for mass, momentum and energy | Phys. Rev. E, 2003 | https://doi.org/10.1103/PhysRevE.67.046704 | exchange of mass, momentum and energy across an overlap | abstract |
| Nie, Chen, E, Robbins | A continuum and MD hybrid method for micro- and nano-fluid flow | J. Fluid Mech., 2004 | https://doi.org/10.1017/S0022112003007225 | constrained dynamics in an overlap region | abstract |
| Werder, Walther, Koumoutsakos | Hybrid atomistic–continuum method for dense fluid flows | J. Comput. Phys., 2005 | https://doi.org/10.1016/j.jcp.2004.11.019 | Schwarz decomposition with finite-volume Navier–Stokes | snippet |
| Praprotnik, Delle Site, Kremer | AdResS: adaptive resolution MD | J. Chem. Phys., 2005 | https://doi.org/10.1063/1.2132286 | molecules change resolution as they move between regions | abstract |
| Potestio, Fritsch, Español, Delgado-Buscalioni, Kremer, Everaers | H-AdResS | Phys. Rev. Lett., 2013 | https://doi.org/10.1103/PhysRevLett.110.108301 | adaptive resolution from a global Hamiltonian | abstract |
| Wang, Hartmann, Schütte, Delle Site | Grand-canonical-like MD by adaptive resolution | Phys. Rev. X, 2013 | https://doi.org/10.1103/PhysRevX.3.011018 | when AdResS samples the grand-canonical ensemble | abstract |
| Delle Site, Praprotnik | Molecular systems with open boundaries (review) | Phys. Rep., 2017 | https://doi.org/10.1016/j.physrep.2017.05.007 | review of open-boundary molecular simulation | abstract |
| Mohamed, Mohamad | Review of hybrid atomistic–continuum methods for dense fluids | Microfluid. Nanofluid., 2010 | https://doi.org/10.1007/s10404-009-0529-z | review | title only |

## 3. Values handed from one scale to the next (the hand-over kind)

| Authors | Title | Venue, year | Link | What it does | Read |
|---|---|---|---|---|---|
| Reith, Pütz, Müller-Plathe | Deriving effective mesoscale potentials (IBI) | J. Comput. Chem., 2003 | https://doi.org/10.1002/jcc.10307 | coarse-grained potentials from atomistic distribution functions | abstract |
| Izvekov, Voth | Multiscale coarse graining of liquid-state systems | J. Chem. Phys., 2005 | https://doi.org/10.1063/1.2038787 | force matching to atomistic forces | abstract |
| Shell | The relative entropy is fundamental to multiscale problems | J. Chem. Phys., 2008 | https://doi.org/10.1063/1.2992060 | relative entropy as the fitting objective | abstract |
| Harmandaris, Adhikari, van der Vegt, Kremer | Hierarchical modeling of polystyrene | Macromolecules, 2006 | https://doi.org/10.1021/ma0606399 | coarse-grained parameters from atomistic dimers, used in mesoscale runs | abstract |
| Peter, Kremer | Multiscale simulation of soft matter, atomistic to coarse-grained and back | Soft Matter, 2009 | https://doi.org/10.1039/B912027K | linking simulation hierarchies | abstract |
| Rühle, Junghans, Lukyanov, Kremer, Andrienko | VOTCA | J. Chem. Theory Comput., 2009 | https://doi.org/10.1021/ct900369w | one toolkit for IBI, force matching and inverse Monte Carlo | abstract |
| Noid | Coarse-grained models for biomolecular systems (perspective) | J. Chem. Phys., 2013 | https://doi.org/10.1063/1.4818908 | survey | abstract |
| Behler, Parrinello | Neural-network potential-energy surfaces | Phys. Rev. Lett., 2007 | https://doi.org/10.1103/PhysRevLett.98.146401 | DFT to a fitted potential, far faster than DFT | abstract |
| Zhang, Han, Wang, Car, E | Deep Potential Molecular Dynamics | Phys. Rev. Lett., 2018 | https://doi.org/10.1103/PhysRevLett.120.143001 | a deep potential trained on ab initio data, used for MD | abstract |
| Gooneie, Schuschnigg, Holzer | Review of multiscale methods in polymeric materials | Polymers, 2017 | https://doi.org/10.3390/polym9010016 | review | abstract |
| Fish, Wagner, Keten | Mesoscopic and multiscale modelling in materials | Nature Materials, 2021 | https://doi.org/10.1038/s41563-020-00913-0 | review | title only |

## 4. Many short trajectories managed together (Ahn's kind)

| Authors | Title | Venue, year | Link | What it does | Read |
|---|---|---|---|---|---|
| Huber, Kim | Weighted-ensemble Brownian dynamics for protein association | Biophys. J., 1996 | https://doi.org/10.1016/S0006-3495(96)79552-8 | the original weighted ensemble: split and merge weighted trajectories | abstract |
| Zuckerman, Chong | Weighted ensemble simulation: methodology, applications, software (review) | Annu. Rev. Biophys., 2017 | https://doi.org/10.1146/annurev-biophys-070816-033834 | parallel runs with intermittent communication, unbiased rates | abstract |
| Zwier and others | WESTPA | J. Chem. Theory Comput., 2015 | https://doi.org/10.1021/ct5010615 | the toolkit that replicates and prunes trajectories | abstract |
| Russo and others | WESTPA 2.0 | bioRxiv 2021 (journal version not checked) | https://doi.org/10.1101/2021.12.05.471280 | longer-timescale upgrades | abstract |
| Faradjian, Elber | Milestoning | J. Chem. Phys., 2004 | https://doi.org/10.1063/1.1738640 | timescales from short runs between milestones | abstract |
| Elber | Milestoning (review) | Annu. Rev. Biophys., 2020 | https://doi.org/10.1146/annurev-biophys-121219-081528 | from long trajectories to many short ones | abstract |
| Allen, Warren, ten Wolde | Forward flux sampling | Phys. Rev. Lett., 2005 | https://doi.org/10.1103/PhysRevLett.94.018104 | rates of rare switching out of equilibrium | abstract |
| Allen, Valeriani, ten Wolde | Forward flux sampling (review) | J. Phys.: Condens. Matter, 2009 | https://doi.org/10.1088/0953-8984/21/46/463102 | review | abstract |
| Bolhuis, Chandler, Dellago, Geissler | Transition path sampling | Annu. Rev. Phys. Chem., 2002 | https://doi.org/10.1146/annurev.physchem.53.082301.113146 | rare events with no prior reaction coordinate | abstract |
| Prinz and others | Markov models of molecular kinetics | J. Chem. Phys., 2011 | https://doi.org/10.1063/1.3565032 | long-time kinetics from short trajectories | abstract |
| Husic, Pande | Markov State Models: from an art to a science | J. Am. Chem. Soc., 2018 | https://doi.org/10.1021/jacs.7b12191 | review of MSM methods and software | abstract |
| del Razo, Dibak, Schütte, Noé | Multiscale molecular kinetics, MSMs and reaction-diffusion | J. Chem. Phys., 2021 | https://doi.org/10.1063/5.0060314 | MSMs coupled to particle reaction-diffusion; the nearest to SEEKR's MD with Brownian dynamics | abstract |

## 5. Coupling frameworks and workflow software

| Authors | Title | Venue, year | Link | What it does | Read |
|---|---|---|---|---|---|
| Hoekstra, Chopard, Coveney | Multiscale modelling and simulation: a position paper | Phil. Trans. R. Soc. A, 2014 | https://doi.org/10.1098/rsta.2013.0377 | open questions across disciplines | abstract |
| Chopard, Borgdorff, Hoekstra | A framework for multi-scale modelling (MMSF) | Phil. Trans. R. Soc. A, 2014 | https://doi.org/10.1098/rsta.2013.0378 | single-scale submodels, a scale separation map, an execution loop, coupling templates | abstract |
| Borgdorff and others | Foundations of distributed multiscale computing | J. Parallel Distrib. Comput., 2013 | https://doi.org/10.1016/j.jpdc.2012.12.011 | a coupling language, scheduling and deadlock analysis | snippet |
| Borgdorff and others | MUSCLE 2 | J. Comput. Sci., 2014 | https://arxiv.org/abs/1311.5740 | a component-based execution environment, local or distributed | abstract |
| Veen, Hoekstra | MUSCLE 3 | ICCS 2020 | https://doi.org/10.1007/978-3-030-50433-5_33 | a coupling framework in which submodels and surrogates are swapped easily | abstract |
| Neumann and others | MaMiCo: software design for molecular-continuum flow | Comput. Phys. Commun., 2016 | https://doi.org/10.1016/j.cpc.2015.10.029 | macro-micro coupling of a lattice Boltzmann code with several MD codes | snippet |
| Neumann, Bian | MaMiCo: transient multi-instance flow simulation | Comput. Phys. Commun., 2017 | https://doi.org/10.1016/j.cpc.2017.06.026 | many MD instances per CFD step | title only |
| Jarmatz and others | MaMiCo 2.0 | SoftwareX, 2022 | https://doi.org/10.1016/j.softx.2022.101251 | MD instances added and removed, error estimation, OpenFOAM, machine learning | abstract |
| Jarmatz, Lerdo, Neumann | Convolutional recurrent autoencoder for molecular-continuum coupling | ICCS 2023 | https://doi.org/10.1007/978-3-031-36027-5_42 | a learned filter or surrogate for noisy MD | snippet |
| Tang, Kudo, Bian, Li, Karniadakis | MUI | J. Comput. Phys., 2015 | https://doi.org/10.1016/j.jcp.2015.05.004 | concurrent coupling of heterogeneous solvers with few changes to them | abstract |
| Bungartz and others | preCICE | Comput. Fluids, 2016 | https://doi.org/10.1016/j.compfluid.2016.04.003 | black-box partitioned coupling | snippet |
| Chourdakis and others | preCICE v2 | Open Research Europe, 2022 | https://doi.org/10.12688/openreseurope.14445.1 | the library as it is maintained | abstract |
| Cosden, Lukes | A hybrid atomistic–continuum model with LAMMPS and OpenFOAM | Comput. Phys. Commun., 2013 | https://doi.org/10.1016/j.cpc.2013.03.009 | the two engines in one executable through an overlap region | snippet |
| Smith and others | CPL library | Comput. Phys. Commun., 2020 | https://doi.org/10.1016/j.cpc.2019.107068 | particle codes coupled to CFD by domain decomposition | abstract |
| Alowayyed and others | Patterns for high performance multiscale computing | Future Gener. Comput. Syst., 2019 | https://doi.org/10.1016/j.future.2018.08.045 | description, optimisation and execution of multiscale patterns | abstract |
| Groen, Zasada, Coveney | Survey of multiscale and multiphysics applications | Comput. Sci. Eng., 2014 | https://doi.org/10.1109/MCSE.2013.47 | survey of communities | abstract |
| Groen and others | VECMAtk | Phil. Trans. R. Soc. A, 2021 | https://doi.org/10.1098/rsta.2020.0221 | verification, validation and uncertainty quantification, multiscale included | abstract |
| Balasubramanian and others | ExTASY | IEEE e-Science 2016 | https://arxiv.org/abs/1606.00093 | many MD runs coupled to analysis-driven sampling | abstract |
| Abdul-Wahid and others | AWE-WQ | J. Chem. Inf. Model., 2014 | https://doi.org/10.1021/ci500321g | accelerated weighted ensemble on a distributed task framework | abstract |
| Pronk and others | Copernicus | SC 2011 | https://doi.org/10.1145/2063384.2063465 | a controller that builds kinetic models and chooses the next runs | abstract |
| Lee and others | DeepDriveMD | DLS 2019 | https://arxiv.org/abs/1909.07817 | deep learning chooses where to restart MD ensembles | abstract |

## What the survey suggests for this repository (the seat's reading, a recommendation)

1. **A shared vocabulary exists for what the hub manages.** In MMSF (Chopard, Borgdorff, Hoekstra) each engine is a single-scale submodel placed on a scale separation map, with an execution loop that fixes when it sends and receives, and coupling templates that fix which waits on which. The hub's assignments, hand-overs and rounds are a coarse case of that; MUSCLE 3 is a working implementation of it.
2. **The three kinds of task `037` stand in the literature.** Families 1 and 2 are the `coupling_tool` kind: MaMiCo, MUI, preCICE, the CPL library, a LAMMPS–OpenFOAM coupler. Family 3 is the `handover` kind. Family 4 is the `ensemble_toolkit` kind: WESTPA, Copernicus, ExTASY, DeepDriveMD.
3. **Who decides when a micro run is made is a threshold.** In the surrogate papers (Zhao and others; Stephenson and others; Seryo and others) a new micro run starts when the surrogate's uncertainty passes a threshold. For an agent built here, that threshold is the person's, or one a rule the person set derives (root `CLAUDE.md`).

## Gaps

A work the seat's own brief to the subagent named ("Barnes, Ingram et al.") was not identified by two searches; the name may be the seat's mistake, and nothing rests on it. Abstracts were not found for three rows (title only). Snippets alone carry seven rows. The journal versions of WESTPA 2.0 and of LHMM were not checked. One author list (Phys. Fluids 2023) is not settled. No MD with Brownian dynamics milestoning other than SEEKR was found; the reaction-diffusion coupling is the nearest. Not searched: the seamless multiscale method of E, Ren and Vanden-Eijnden; Lockerby and Borg's internal-flow method; an MMSF application paper.
