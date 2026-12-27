---
department_id: reasoning
title: "Reasoning and Optimization"
target_tools: 500
registered_tools: 55
verified_tools: 55
tags: [department, reasoning]
---

# Reasoning and Optimization (`reasoning`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 500
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/reasoning`

## Taxonomy Subcategories & Families

### Graph Search & Combinatorial Optimization (`search_graphs` — Target: 200)
Families: `astar_grid`, `dijkstra_shortest_path`, `topological_scheduler`, `beam_search`

### Constraint Satisfaction, SAT & Linear Programming (`constraints_lp` — Target: 180)
Families: `dpll_sat_solver`, `csp_backtracking`, `simplex_lp`, `knapsack_dp`

### Bayesian Inference & Multi-Criteria Decisions (`probabilistic_decision` — Target: 120)
Families: `bayesian_update`, `pareto_frontier`, `topsis_mcda`, `dependency_resolver`

## Implemented Capabilities

- **`reasoning.constraints.csp_map_color`** (VERIFIED, `local_free`) — CSP Backtracking + MRV Graph Assignment Solver: Solve a finite-domain graph coloring / inequality Constraint Satisfaction Problem using backtracking with Minimum Remaining Values.
- **`reasoning.constraints.dpll_sat_solve`** (VERIFIED, `local_free`) — DPLL Boolean SAT Solver (CNF): Solve a Boolean Conjunctive Normal Form (CNF) formula using Davis-Putnam-Logemann-Loveland (DPLL) with unit propagation.
- **`reasoning.constraints.exact_cover_subset_sum`** (VERIFIED, `local_free`) — Exact Positive-Integer Subset-Sum DP Witness Solver: Solve whether a positive integer subset sums exactly to target S via dynamic programming and return witness subset.
- **`reasoning.constraints.job_schedule_edf`** (VERIFIED, `local_free`) — Earliest Deadline First (EDF) Task Scheduler: Schedule single-machine jobs via Earliest Deadline First (minimizing max lateness) and report completion times and tardiness.
- **`reasoning.constraints.nqueens_solve`** (VERIFIED, `local_free`) — N-Queens Constraint Satisfaction Placement Solver: Solve conflict-free N-Queens chess board placement for N in [4..14] using diagonal bitmask backtracking.
- **`reasoning.constraints_lp.activity_selection_greedy`** (VERIFIED, `local_free`) — Earliest-Finish Unweighted Interval Activity Selector: Find maximum cardinality non-overlapping activity schedule via greedy earliest-finish ordering.
- **`reasoning.constraints_lp.exact_cover_backtrack_solve`** (VERIFIED, `local_free`) — Bounded Universe Exact-Cover Disjoint Subset Solver: Find an exact disjoint collection of named candidate subsets covering every universe element cleanly.
- **`reasoning.constraints_lp.fractional_knapsack_greedy`** (VERIFIED, `local_free`) — Continuous Fractional Knapsack Value-Density Upper-Bound Solver: Solve LP relaxation continuous Fractional Knapsack via greedy value/weight sorting with exact split item fraction.
- **`reasoning.constraints_lp.graph_2color_bipartite`** (VERIFIED, `local_free`) — BFS Undirected Graph 2-Colorability & Bipartite Partition Solver: Test whether an undirected graph is bipartite (2-colorable) returning explicit disjoint node halves cleanly.
- **`reasoning.constraints_lp.interval_overlap_merge`** (VERIFIED, `local_free`) — Closed Interval Sweep-Line Disjoint Union Merger: Merge overlapping [start, end] numeric intervals cleanly into sorted minimal disjoint span segments.
- **`reasoning.constraints_lp.interval_scheduling_max_weight_count`** (VERIFIED, `local_free`) — Maximum-Cardinality Disjoint Interval Schedule & Utilization: Select maximum non-overlapping tasks via earliest-finish greedy theorem and compute busy window utilization %.
- **`reasoning.decision.borda_rank_aggregate`** (VERIFIED, `local_free`) — Borda Count & Majority Social-Choice Rank Aggregator: Aggregate ranked preference ballots using Borda count scoring and report consensus winner.
- **`reasoning.decision.condorcet_pairwise_winner`** (VERIFIED, `local_free`) — Condorcet Pairwise Tournament Preference Matrix & Winner Solver: Compute pairwise head-to-head ballot wins across ranked choices and detect strict Condorcet winner or cycle.
- **`reasoning.decision.pareto_frontier`** (VERIFIED, `local_free`) — Multi-Objective Pareto Frontier Extractor: Identify non-dominated Pareto-optimal candidates across multiple numeric minimization/maximization objectives.
- **`reasoning.decision.regret_minimax`** (VERIFIED, `local_free`) — Savage Minimax Regret Decision Criterion Solver: Compute column-wise opportunity loss regret table and select the alternative minimizing worst-case regret.
- **`reasoning.decision.topsis_rank`** (VERIFIED, `local_free`) — TOPSIS Multi-Criteria Decision Ranker: Rank decision alternatives using TOPSIS (Euclidean distance to positive and negative ideal solutions).
- **`reasoning.game.nash_2x2_mixed`** (VERIFIED, `local_free`) — 2x2 Normal-Form Mixed Nash Equilibrium Solver: Compute exact indifference mixed-strategy probabilities and expected payoffs for a 2x2 bi-matrix game.
- **`reasoning.graph.bellman_ford_neg_cycle`** (VERIFIED, `local_free`) — Bellman-Ford Shortest Paths & Negative Cycle Detector: Compute single-source shortest paths over signed edge weights and detect reachable negative-weight cycles.
- **`reasoning.graph.floyd_warshall_all_pairs`** (VERIFIED, `local_free`) — Floyd-Warshall All-Pairs Shortest Path Matrix Solver: Compute exact shortest-path distances between every pair of vertices in a weighted directed graph cleanly.
- **`reasoning.graph.networkx_articulation_bridges`** (VERIFIED, `local_free`) — NetworkX Articulation Points & Bridges Analyzer: Identify critical single-point-of-failure vertices (articulation points) and edges (bridges) in an undirected graph.
- **`reasoning.graph.networkx_bipartite_match`** (VERIFIED, `local_free`) — NetworkX Maximum Bipartite Matching Solver: Compute maximum cardinality matching between left and right node sets in a bipartite graph via Hopcroft-Karp.
- **`reasoning.graph.networkx_community_modularity`** (VERIFIED, `local_free`) — NetworkX Greedy Modularity Community Detector: Partition an undirected graph into dense communities via Clauset-Newman-Moore greedy modularity optimization.
- **`reasoning.graph.networkx_max_flow`** (VERIFIED, `local_free`) — NetworkX Maximum Network Flow Solver: Compute exact maximum flow value and per-edge flow allocations from source to sink in a capacitated directed network.
- **`reasoning.graph.networkx_pagerank`** (VERIFIED, `local_free`) — NetworkX PageRank Centrality Solver: Compute PageRank centrality scores over a directed weighted graph using NetworkX.
- **`reasoning.graph.tarjan_scc`** (VERIFIED, `local_free`) — Tarjan Strongly Connected Components Analyzer: Compute Strongly Connected Components (SCCs) of a directed graph in O(V + E) time using Tarjan's algorithm.
- **`reasoning.graph.topological_sources_sinks`** (VERIFIED, `local_free`) — DAG Topological Lexicographical Sort & Source/Sink Classifier: Compute lexicographically smallest topological sort of a directed graph and identify source/sink vertices.
- **`reasoning.logic.truth_table_verify`** (VERIFIED, `local_free`) — Propositional Formula Tautology & Satisfiability Checker: Exhaustively evaluate a propositional expression over boolean variables via SymPy logic to classify tautology/contradiction/contingent.
- **`reasoning.optimization.hungarian_assignment`** (VERIFIED, `local_free`) — Hungarian Bipartite Minimum-Cost Assignment Solver: Solve exact optimal worker-to-task one-to-one assignment minimizing total cost matrix via SciPy.
- **`reasoning.optimization.knapsack_dp`** (VERIFIED, `local_free`) — 0/1 Knapsack Dynamic Programming Optimizer: Find the exact maximum-value subset of items fitting within integer weight capacity via dynamic programming.
- **`reasoning.optimization.linear_program`** (VERIFIED, `local_free`) — SciPy HiGHS Linear Programming Solver: Minimize c^T x subject to A_ub x <= b_ub and non-negativity bounds using SciPy's HiGHS LP solver.
- **`reasoning.probabilistic.bayesian_update`** (VERIFIED, `local_free`) — Discrete Bayesian Posterior Updater: Compute exact normalized Bayesian posterior probabilities over hypotheses given priors and likelihoods.
- **`reasoning.probabilistic.entropy_kl_divergence`** (VERIFIED, `local_free`) — Discrete Shannon Entropy & KL Divergence Calculator: Compute Shannon entropy H(P), cross-entropy, and Kullback-Leibler divergence D_KL(P || Q) in bits cleanly.
- **`reasoning.probabilistic.markov_absorption_steps`** (VERIFIED, `local_free`) — Absorbing Markov Chain Fundamental Matrix & Expected Steps Solver: Given transient transition submatrix Q and absorbing matrix R, compute fundamental N=(I-Q)^(-1), expected steps, and absorption probs.
- **`reasoning.probabilistic_decision.bayes_factor_evidence_update`** (VERIFIED, `local_free`) — Sequential Bayes-Factor Hypothesis Odds Updater: Update prior hypothesis probability across sequential independent likelihood-ratio Bayes factors cleanly.
- **`reasoning.probabilistic_decision.entropy_conditional_mi`** (VERIFIED, `local_free`) — Discrete Joint Distribution Entropy & Mutual Information: Compute Shannon entropy H(X), H(Y), joint entropy H(X,Y), and mutual information I(X;Y) in bits.
- **`reasoning.probabilistic_decision.expected_value_perfect_info`** (VERIFIED, `local_free`) — Decision Theory Expected Value of Perfect Information (EVPI): Compute Expected Monetary Value (EMV) best action vs Expected Value under Certainty returning exact EVPI ceiling.
- **`reasoning.probabilistic_decision.kelly_criterion_fraction`** (VERIFIED, `local_free`) — Kelly & Half-Kelly Fractional Wager Capital Allocation Solver: Compute Kelly growth-optimal allocation fraction, half-Kelly fraction, and geometric expected edge per bet.
- **`reasoning.probabilistic_decision.nash_pure_equilibrium_two_p`** (VERIFIED, `local_free`) — 2-Player Bimatrix Pure-Strategy Nash Equilibrium Finder: Identify all pure-strategy Nash equilibria in a 2-player finite normal-form payoff bimatrix.
- **`reasoning.schedule.critical_path_cpm`** (VERIFIED, `local_free`) — Critical Path Method (CPM) Slack & Bottleneck Solver: Compute forward/backward passes (ES, EF, LS, LF, total float) across a task DAG and return critical-path tasks.
- **`reasoning.scheduling.interval_partition_rooms`** (VERIFIED, `local_free`) — Minimum Resource / Interval Graph Coloring Solver: Compute exact minimum parallel workers or rooms required to schedule overlapping [start, end] tasks greedily.
- **`reasoning.scheduling.weighted_interval_dp`** (VERIFIED, `local_free`) — Weighted Interval Maximum-Value DP Scheduler: Solve exact maximum-value set of non-overlapping [start, end, weight] jobs via DP + binary search.
- **`reasoning.search.astar_grid`** (VERIFIED, `local_free`) — A* 2D Grid Shortest-Path Solver: Find an optimal shortest path on a 2D occupancy grid (0=open, 1=blocked) using A* with Manhattan heuristic.
- **`reasoning.search.beam_search_graph`** (VERIFIED, `local_free`) — Bounded-Width Heuristic Beam Search Solver: Search a weighted state graph using fixed beam width B with per-state heuristic evaluation.
- **`reasoning.search.dijkstra_graph`** (VERIFIED, `local_free`) — Dijkstra Weighted Directed Graph Shortest Path: Compute shortest weighted path and distance between source and target nodes in a non-negative weighted graph.
- **`reasoning.search.levenshtein_edit_ops`** (VERIFIED, `local_free`) — Levenshtein Edit Distance & Step-by-Step Script Alignment: Compute minimum Wagner-Fischer Levenshtein edit distance and explicit match/substitute/insert/delete edit sequence.
- **`reasoning.search.minimax_alphabeta`** (VERIFIED, `local_free`) — Alpha-Beta Pruning Minimax Game-Tree Solver: Evaluate a zero-sum two-player game tree using Minimax with Alpha-Beta pruning, returning optimal root value and move.
- **`reasoning.search_graphs.edit_distance_similarity`** (VERIFIED, `local_free`) — Normalized Levenshtein Similarity & Common Prefix Scorer: Compute normalized edit similarity in [0, 1] and shared prefix length cleanly between two strings.
- **`reasoning.search_graphs.eulerian_trail_degree_check`** (VERIFIED, `local_free`) — Undirected Graph Eulerian Circuit vs Eulerian Trail Parity Solver: Classify undirected multigraph connectivity and odd-degree vertices into eulerian_circuit, eulerian_trail, or none.
- **`reasoning.search_graphs.kahns_cycle_witness_extract`** (VERIFIED, `local_free`) — Directed Graph Acyclicity & Explicit Cycle Witness Extractor: Check directed graph acyclicity and extract a concrete closed cycle path [u, ..., u] whenever a cycle exists.
- **`reasoning.search_graphs.kahns_unique_toposort_check`** (VERIFIED, `local_free`) — DAG Unique Topological Order (Hamiltonian Path) Verifier: Verify whether a directed acyclic graph admits a unique topological ordering cleanly via Kahn queue cardinality.
- **`reasoning.search_graphs.longest_common_subseq_dp`** (VERIFIED, `local_free`) — Dynamic Programming Longest Common Subsequence (LCS) Solver: Compute exact Longest Common Subsequence length and reconstructed sequence between two token/item lists.
- **`reasoning.search_graphs.minimum_vertex_cover_tree_dp`** (VERIFIED, `local_free`) — Exact Linear-Time Tree Minimum Vertex Cover DP Solver: Solve exact Minimum Vertex Cover size and optimal vertex cover set on a rooted tree graph via DP.
- **`reasoning.search_graphs.topological_longest_path_dag`** (VERIFIED, `local_free`) — Weighted DAG Exact Longest Critical Path & Predecessor Solver: Compute globally longest weighted directed path and path node chain in a DAG via topological DP.
- **`reasoning.search_graphs.union_find_components`** (VERIFIED, `local_free`) — Disjoint-Set Union-Find Connected Components Resolver: Group nodes into connected equivalence classes via path-compressed Union-Find.
- **`reasoning.symbolic.horn_forward_chain`** (VERIFIED, `local_free`) — Propositional Horn-Clause Forward Chainer: Execute deterministic forward-chaining modus ponens over propositional Horn rules (if premises then conclusion) from initial facts.
