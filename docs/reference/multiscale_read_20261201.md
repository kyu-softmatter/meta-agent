# Reading: multiscale simulation, Yamamoto's group and Ahn's group (2026-12-01)

Read by the design seat `design-macbook-20261201-1` on the person's words of 2026-12-01: "멀티스케일 시뮬레이션을 관리하기 위해 관련 자료들을 먼저 찾아보자 Ryoichi Yamamoto나 https://engineering.ucdavis.edu/people/shirley-ahn 등의 논문을 찾아보면 좋을듯." (To manage multiscale simulations, let's first look for related materials; it would be good to find papers by Ryoichi Yamamoto, https://engineering.ucdavis.edu/people/shirley-ahn and others; `docs/ideas/20261201.md`). Read anonymously and read-only: abstract pages, the publishers' listings and a search engine's summaries. No full text was read, so every line below is what an abstract or a listing says, and nothing here is a value for a card. Each source becomes a material card of the meta role (`meta_agent/inbox/materials/`, `entry_path: search`, `queued`); registering and quoting stay the person's word.

## Ryoichi Yamamoto (Kyoto University) and co-workers: concurrent MD/CFD coupling

| Source | What it says (from its abstract or listing) |
|---|---|
| Murashima, Taniguchi, Yamamoto, Yasuda, "Multiscale Simulations for Polymeric Flow", arXiv:1101.1211 (2011), https://arxiv.org/abs/1101.1211 | The local stress of each fluid element is computed directly by a microscopic or mesoscopic simulation run on that element's local flow quantities, in place of a constitutive relation. Three levels: simple fluids (MD with CFD, local equilibrium, no memory); one-dimensional flows of polymeric liquids (MD cells fixed at the CFD mesh nodes, to keep the memory of slow chain relaxation); general two- or three-dimensional flows (a Lagrangian CFD that advects the chain conformation along each fluid element's streamline, with coarse-grained polymer simulations on each element). |
| Yasuda and Yamamoto, "Multiscale modeling and simulation for polymer melt flows between parallel plates", Phys. Rev. E (2010), https://doi.org/10.1103/PhysRevE.81.036308, arXiv:0909.2466 | The same method between parallel plates: creep and recovery, pressure-driven flow and an oscillating plate; the listing reports shear thinning in pressure-driven flow. |
| Yasuda and Yamamoto, oscillating plate, arXiv:0902.0192 (2009), https://arxiv.org/abs/0902.0192 | A supercooled melt of short chains near an oscillating plate; three regimes in the boundary layer (viscous fluid, viscoelastic liquid, viscoelastic solid). |
| Murashima, Yasuda, Taniguchi, Yamamoto, "Multiscale Modeling for Polymeric Flow: Particle-Fluid Bridging Scale Methods", J. Phys. Soc. Jpn. (2013), https://journals.jps.jp/doi/10.7566/JPSJ.82.012001 | A review of the same line of work. |
| Murashima and Taniguchi, EPL (2011), https://iopscience.iop.org/article/10.1209/0295-5075/96/18002; arXiv:1401.7712; J. Non-Newton. Fluid Mech. (2017), https://www.sciencedirect.com/science/article/abs/pii/S0377025716303433 | Entangled melts: smoothed particle hydrodynamics coupled with entangled-polymer simulators on each particle; elastic deformation; melt spinning with a slip-link model. |
| Yamamoto, Molina, Nakayama, "Smoothed profile method for direct numerical simulations of hydrodynamically interacting particles", Soft Matter (2021), https://pubs.rsc.org/en/content/articlehtml/2021/sm/d0sm02210a; KAPSEL, https://link.springer.com/chapter/10.1007/978-981-10-0815-3_8 | A different kind of method: colloids and a host fluid solved together on one grid with diffuse particle surfaces (KAPSEL, the group's simulator). |
| Yamamoto, KITP talk "Multiscale Simulations for Polymeric Flow: MD/CFD Hybrid Modeling", https://online.kitp.ucsb.edu/online/multiscale-c12/yamamoto/ | A talk on the same hybrid method. |

## Surl-Hee (Shirley) Ahn (UC Davis, Chemical Engineering): many short MD runs, managed together

The page the person gave, https://engineering.ucdavis.edu/people/shirley-ahn, lists her department and news items only. Her other profiles (https://che.engineering.ucdavis.edu/people/surl-hee-shirley-ahn, https://scholar.google.com/citations?user=IQRqjn4AAAAJ) name molecular dynamics, multiscale modeling and enhanced sampling, in particular the weighted ensemble (WE) method.

| Source | What it says (from its abstract or listing) |
|---|---|
| Ahn, Jagger, Amaro, "Ranking of Ligand Binding Kinetics Using a Weighted Ensemble Approach and Comparison with a Multiscale Milestoning Approach", J. Chem. Inf. Model. (2020), https://pubmed.ncbi.nlm.nih.gov/32315175/ | A WE method run on MD (concurrent adaptive sampling) ranks ligands of a host by unbinding rate and binding free energy, as a multiscale milestoning method that joins MD and Brownian dynamics (SEEKR) does, at about the same cost. |
| Ahn, Ojha, Amaro, McCammon, "Gaussian accelerated molecular dynamics with the weighted ensemble method", J. Chem. Theory Comput. (2021), https://www.researchgate.net/publication/358314683 | A hybrid of two sampling methods. |
| Plotnikov and Ahn, "Optimization of the resampling method in the weighted ensemble simulation toolkit with parallelization and analysis (WESTPA)", J. Chem. Phys. (2024), https://pubmed.ncbi.nlm.nih.gov/39037142 | The resampling step of WESTPA, the WE toolkit, which runs and resamples many short trajectories of an engine. |
| Russo et al., "WESTPA 2.0", J. Chem. Theory Comput. (2022), https://pubs.acs.org/doi/10.1021/acs.jctc.1c01154 | The toolkit itself; Ahn is acknowledged, not an author. |

## Coupling tools found beside them

| Source | What it says |
|---|---|
| MaMiCo, https://github.com/HSU-HPC/MaMiCo; "MaMiCo: Software design for parallel molecular-continuum flow simulations", Comput. Phys. Commun. (2016), https://www.sciencedirect.com/science/article/abs/pii/S0010465515004129 | A C++ macro-micro coupling tool between an MD solver and a CFD solver, independent of either; its repository lists OpenFOAM, preCICE, ls1-MarDyn and LAMMPS. MUI and MUSCLE 2 are named in its papers as more generic coupling libraries. |

## What this reading suggests for this repository (the seat's reading, a recommendation, not the person's)

1. **Two kinds of multiscale work.** In the first, one engine's result becomes another engine's input once or a few times. That is what the hub and the bridge do (tasks `033`, `034`, `035`: HOOMD-blue's relaxation time and polymer viscosity handed to the CFD agent). In the second, Yamamoto's kind, the CFD asks a microscopic simulation for the local stress at every node and every step, with no constitutive equation. That exchange runs thousands of times inside one run. It is integration of engines, which plan.md 10 and MP1 leave to a coupling tool. A request of that kind is served by an agent for the coupling tool (MaMiCo, or the group's own code), as task `030` reads QM/MM, and not by a hub carrying cards.
2. **Ahn's kind is a third shape:** one engine run as many short trajectories that a toolkit (WESTPA) starts, stops, splits and merges. The agent is then for the toolkit, with the engine behind it; its runs are many and short, which is the case task `036` (local and outside servers) is about.
3. **What the hub can already say:** which kind a request is, as a question to the person at S1, before anything is built. Telling the three apart is a reading of the request, never inferred into a build.

Gaps: no full text was read; no 2020s paper of Yamamoto's group on MD/CFD coupling turned up in this search (a 2023 Physics of Fluids paper by others on machine-learned constitutive relations for entangled melts cites the line, https://pubs.aip.org/aip/pof/article-abstract/35/6/063113/2896112); Ahn's own pages list no paper titled multiscale apart from the 2020 comparison; MUSCLE3 was not read.
