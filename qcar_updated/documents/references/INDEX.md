# Reference materials

Downloaded 2026-08-23 and 2026-09-05, verified as legitimate open-access copies
(arXiv preprints, author/institution-hosted PDFs, a standards body's own free
spec, or a Wayback Machine mirror of one of those). Every entry below is
actually cited (`\cite{}`) somewhere in the compiled thesis, and every
citation in the thesis has a corresponding file here — cross-checked
2026-09-05 by reading each file in full (not just its abstract/first page)
against the specific claim it's cited for. Re-verified 2026-09-06: bib-key
vs. `\cite{}` cross-check re-run (18/18 match both ways, no orphans either
side) and one stale citation found and corrected — see "Removed citations"
below.

| File | Citation | Bib key |
|---|---|---|
| ros2_design_architecture_macenski2022.pdf | Macenski et al., "Robot Operating System 2: Design, architecture, and uses in the wild," *Science Robotics* 7(66), 2022 (arXiv preprint 2211.07752 — content matches the published version; footer confirms DOI 10.1126/scirobotics.abm6074) | `macenski2022ros2` |
| nav2_marathon2_macenski2020.pdf | Macenski, Martín, White, Clavero, "The Marathon 2: A Navigation System," *IROS* 2020 (arXiv 2003.00368) | `macenski2020nav2` |
| quigley2009_ros_icra_workshop.pdf | Quigley et al., "ROS: an open-source Robot Operating System," ICRA Workshop on Open Source Software, 2009 (ai.stanford.edu/~mquigley) | `quigley2009ros` |
| hess2016_cartographer_icra.pdf | Hess, Kohler, Rapp, Andor, "Real-Time Loop Closure in 2D LIDAR SLAM," *ICRA* 2016 (research.google.com/pubs/archive/45466.pdf — Google-hosted, not paywalled after all) | `hess2016cartographer` |
| koenig2004_gazebo_iros.pdf | Koenig, Howard, "Design and Use Paradigms for Gazebo," *IROS* 2004 (USC Robotics Research Labs copy, retrieved via Wayback Machine since the live USC URL no longer resolves) | `koenig2004gazebo` |
| zhao2020_sim2real_survey.pdf | Zhao, Queralta, Westerlund, "Sim-to-Real Transfer in Deep Reinforcement Learning for Robotics: a Survey," *SSCI* 2020 (arXiv 2009.13303) | `zhao2020sim2real` |
| monte_carlo_localization_dellaert1999.pdf | Dellaert, Fox, Burgard, Thrun, "Monte Carlo Localization for Mobile Robots," *ICRA* 1999 (CMU Robotics Institute) | `dellaert1999mcl` |
| occupancy_grids_elfes1989.pdf | Elfes, "Using Occupancy Grids for Mobile Robot Perception and Navigation," *Computer* 22(6), 1989 | `elfes1989occupancy` |
| mppi_covariance_importance_sampling_williams2015_preprint.pdf | Williams, Aldrich, Theodorou, "Model Predictive Path Integral Control using Covariance Variable Importance Sampling," arXiv:1509.01149, 2015 — used directly as the cited source (see note below), not just a read-only stand-in | `williams2015mppi` |
| path_tracking_snider2009.pdf | Snider, "Automatic Steering Methods for Autonomous Automobile Path Tracking," CMU-RI-TR-09-08, 2009 — used directly as the cited source for the bicycle model (§2.1/3.1 derive the identical model), not just a read-only stand-in | `snider2009pathtracking` |
| thrun2000_probabilistic_algorithms_cmu.pdf | Thrun, "Probabilistic Algorithms in Robotics," CMU-CS-00-126, 2000 (cs.cmu.edu/~thrun) | `thrun2000probrob` |
| dds_spec_v1.4_omg.pdf | OMG, "Data Distribution Service (DDS)," formal spec v1.4, 2015 | `omg2015dds` |
| omg_rtps_v2.2.pdf | OMG, "The Real-time Publish-Subscribe Protocol (RTPS) DDS Interoperability Wire Protocol Specification," v2.2, 2014 (OMG formal/2014-09-01) | `omg2014rtps` |
| thrun2001_robust_mcl_augmented.pdf | Thrun, Fox, Burgard, Dellaert, "Robust Monte Carlo Localization for Mobile Robots," *Artificial Intelligence* 128(1-2), 2001 | `thrun2001robustmcl` |
| systematic_odometry_errors_borenstein_feng1996.pdf | Borenstein, Feng, "Measurement and Correction of Systematic Odometry Errors in Mobile Robots," *IEEE Trans. Robotics and Automation* 12(6), 1996 | not currently cited — downloaded but unused, kept per instruction to retain all reference files regardless of use |
| ros2_nav_algorithms_survey_macenski2023.pdf | Macenski, Moore, Lu, Merzlyakov, Ferguson, "From the desks of ROS maintainers...," *Robotics and Autonomous Systems* 168, 2023 (arXiv 2307.15236) | not currently cited — downloaded but unused, kept per instruction |
| slam_survey_cadena2016.pdf | Cadena, Carlone, Carrillo, Latif, Scaramuzza, Neira, Reid, Leonard, "Past, Present, and Future of SLAM: Toward the Robust-Perception Age," *IEEE Trans. Robotics* 32(6), 2016 (arXiv 1606.05830) | `cadena2016slam` — was downloaded-but-unused, now cited (general SLAM definition, §2.4) |
| dolgov2008_hybrid_astar.pdf | Dolgov, Thrun, Montemerlo, Diebel, "Practical Search Techniques in Path Planning for Autonomous Driving," STAIR 2008 (ai.stanford.edu/~ddolgov — author-hosted; covers the identical hybrid-A*/Reeds-Shepp method as the paywalled 2010 IJRR paper by the same authors, see "Still not downloaded" below) | `dolgov2008hybridastar` |
| colledanchise2018_behavior_trees.pdf | Colledanchise, Ögren, "Behavior Trees in Robotics and AI: An Introduction," arXiv:1709.00084, 2018 | `colledanchise2018bt` |
| ode_userguide.pdf | Smith, "Open Dynamics Engine User Guide," v0.5, 2006 (ode.org — the physics engine Gazebo Classic actually uses; defines the Coulomb friction cone / friction pyramid approximation cited in §2.3.2) | `oderelease` |

## Two book citations replaced entirely (no legal free copy exists for either)

- Thrun, Burgard, Fox, *Probabilistic Robotics*, MIT Press, 2005 — replaced by
  `thrun2000_probabilistic_algorithms_cmu.pdf` above (same lead author, same
  Bayes-filter/MCL material, freely self-hosted).
- Rajamani, *Vehicle Dynamics and Control*, Springer, 2nd ed., 2011 — replaced
  by `path_tracking_snider2009.pdf` above (derives the identical single-track
  bicycle model in its own §2.1/3.1).
- The two paywalled Williams MPPI papers (ICRA 2016, JGCD 2017) were likewise
  replaced by the 2015 preprint already in this folder — see `williams2015mppi`
  above; neither has a free copy anywhere (IEEE/AIAA paywalled, ResearchGate
  "Request PDF" only).

## Removed citations

- `maruyama2016exploring` (Maruyama, Kato, Azumi, "Exploring the Performance
  of ROS2," EMSOFT 2016) — removed 2026-09-06. The only copy ever found
  (`maruyama2016_ros2_performance_emsoft.pdf`, kept in this folder but no
  longer cited) is a Purdue course-site mirror of ACM's own copyrighted,
  typeset proceedings PDF — no indication that page had rights to
  redistribute it. Checked for a legitimate alternative (author page,
  arXiv): none exists; ResearchGate has it as "Request PDF" only, already
  ruled out elsewhere in this bibliography for the same reason. The one
  claim it backed — ROS 2's RMW abstraction making multiple DDS vendors
  (Fast DDS, Cyclone DDS) interchangeable — is fully supported by
  `macenski2022ros2` alone, which states this explicitly in its own text
  (confirmed by direct read: "middleware abstraction layer called rmw...
  implements the rmw interface and are made interchangeable without code
  changes... a few community-supported rmws exist"). Citations in Chapter 1
  and Chapter 2 updated to drop `maruyama2016exploring` and rely on
  `macenski2022ros2` alone.
- `eprosima_fastdds` (eProsima, "Fast DDS Documentation") — removed 2026-09-06.
  This entry's own note claimed an offline HTML snapshot was kept alongside
  the other files here, but no such file exists and never did; a repeat
  attempt to fetch/save one on 2026-09-06 also failed (the direct-download
  URL 404s). Per this project's citation rule, an inaccessible source cannot
  be cited. The one claim it backed (Chapter 4: a Fast DDS protocol-version
  incompatibility between ROS 2 Dashing and Humble) is now cited to
  `omg2014rtps` instead, which already legitimately documents the RTPS
  `ProtocolVersion_t` field (versions 1.0/1.1/2.0/2.1/2.2) that mechanism
  depends on.

## Still not downloaded (not currently cited by the thesis, so not blocking)

- Dolgov, Thrun, Montemerlo, Diebel, "Path Planning for Autonomous Vehicles in Unknown Semi-structured Environments," *IJRR* 2010 — SAGE paywalled; superseded for citation purposes by `dolgov2008_hybrid_astar.pdf` above (same authors, same method, freely self-hosted)
- Armstrong-Hélouvry, Dupont, Canudas de Wit, "A Survey of Models, Analysis Tools and Compensation Methods for the Control of Machines with Friction," *Automatica* 1994 — Elsevier paywalled
- A citable source for the classical PID control law (§2.3.1, Eq. 2.7) and for the Ackermann exact two-wheel steering-angle formula (§2.2.1, Eqs. 2.5-2.6) was deliberately not sought: both are treated as universally standard results not attributable to a single citable work (the PID form is textbook control theory; the exact Ackermann angle formula was derived/verified directly against the `gazebo_ros_ackermann_drive` plugin's own source computation, a project finding rather than a literature claim). Flagged here for visibility, not left silently uncited.

## Already present, not in this folder

- QCar (the original platform, **not QCar 2**) hardware/software user manuals
  — `qcar_hardware/documents/*.pdf` in this repo; hash-verified identical to
  `Research_Resources/src/user_manuals/qcar/` (the plain-QCar folder), not
  `.../qcar2/`. Cited in the thesis as `quanser2023qcar`.
