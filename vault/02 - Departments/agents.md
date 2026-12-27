---
department_id: agents
title: "AI Agent Development"
target_tools: 3000
registered_tools: 55
verified_tools: 55
tags: [department, agents]
---

# AI Agent Development (`agents`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 3,000
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/agents`

## Taxonomy Subcategories & Families

### Agent Configuration & Role Specs (`agent_construction` — Target: 750)
Families: `agent_manifest`, `role_prompt_lint`, `permission_scope`, `tool_binding`

### Task Decomposition & Planning (`agent_reasoning` — Target: 850)
Families: `goal_decomposition`, `constraint_extraction`, `plan_ranking`, `verification_checklist`

### Multi-Agent Coordination & Review (`agent_collaboration` — Target: 650)
Families: `delegation_routing`, `consensus_aggregation`, `conflict_detection`

### Agent Memory & Execution Controls (`agent_memory_exec` — Target: 750)
Families: `working_memory_compact`, `episodic_search`, `tool_ranking`, `execution_replay`

## Implemented Capabilities

- **`agents.agent_collaboration.critic_severity_triage`** (VERIFIED, `local_free`) — Multi-Critic Agent Review Severity & Merge-Gate Aggregator: Aggregate reviewer agent findings into blocker/warning/info tallies deciding automated merge approval.
- **`agents.agent_collaboration.handoff_payload_validate`** (VERIFIED, `local_free`) — Inter-Agent Delegation Handoff Contract Validator: Validate structured task delegation envelopes require task_id, owner_role, scope, and done_criteria.
- **`agents.agent_collaboration.subagent_fanout_shard_plan`** (VERIFIED, `local_free`) — Weighted LPT Subagent Work-Slice Balanced Sharding Planner: Distribute weighted work items across W subagents using Longest-Processing-Time greedy load balancing.
- **`agents.agent_collaboration.voting_borda_quorum`** (VERIFIED, `local_free`) — Quorum-Enforced Multi-Agent Ranked Consensus Selector: Enforce minimum panel voter turnout fraction before aggregating ranked multi-agent candidate preferences.
- **`agents.agent_construction.mcp_tool_name_collision_check`** (VERIFIED, `local_free`) — MCP Server Registered Tool Identifier & Case Collision Auditor: Audit proposed MCP tool names for duplicates, case-insensitive collisions, and invalid whitespace/character patterns.
- **`agents.agent_construction.schema_required_field_lint`** (VERIFIED, `local_free`) — Agent Tool JSON-Schema Required-Property Consistency Linter: Verify agent tool calling schemas declare every 'required' field inside 'properties' with explicit type.
- **`agents.agent_construction.system_prompt_token_budget`** (VERIFIED, `local_free`) — Agent Context Window System+Tools Overhead Budgeter: Verify static system prompt, schema, and memory tokens leave >= min_headroom inside context window.
- **`agents.agent_construction.tool_permission_subset_check`** (VERIFIED, `local_free`) — Agent Role Capability Ceiling & Least-Privilege Subset Validator: Verify that tools/permissions requested by a worker agent stay strictly inside its authorized sandbox ceiling.
- **`agents.agent_construction.tool_schema_token_footprint`** (VERIFIED, `local_free`) — Dynamic Tool Declaration Schema Prompt Token Cost Estimator: Compute serialized character count and estimated ~4 chars/token context cost for candidate tool schemas.
- **`agents.agent_memory_exec.episodic_decay_half_life`** (VERIFIED, `local_free`) — Exponential Temporal Decay Episodic Memory Re-Ranker: Re-weight episodic memory base relevance scores using exponential half-life temporal decay exp(-ln2 * age / half_life).
- **`agents.agent_memory_exec.memory_ttl_gc_sweep`** (VERIFIED, `local_free`) — Agent Memory TTL Expiration & Pinned Key Garbage Collector: Identify expired agent memory records past expires_at epoch while preserving explicitly pinned records.
- **`agents.agent_memory_exec.semantic_chunk_overlap_slice`** (VERIFIED, `local_free`) — Word-Bounded Sliding-Window Context Chunk Slicer: Split document prose into word-bounded overlapping RAG/memory chunks parametrized by chunk_words and overlap_words.
- **`agents.agent_memory_exec.working_memory_scratchpad_diff`** (VERIFIED, `local_free`) — Agent Working-Memory State Snapshot Diff Auditor: Diff before/after agent scratchpad KV dictionaries into exact added, modified, and deleted state keys.
- **`agents.agent_reasoning.beam_search_prune_candidates`** (VERIFIED, `local_free`) — Agent Thought/Plan Candidate Beam Width & Threshold Pruner: Filter candidate agent plan branches above min_score and keep top beam_width states cleanly.
- **`agents.agent_reasoning.plan_critique_diff_audit`** (VERIFIED, `local_free`) — Iterative Plan Revision Step-Churn & Stability Scorer: Compare initial and revised agent step IDs reporting added steps, dropped steps, and Jaccard plan stability.
- **`agents.agent_reasoning.reflection_critique_gate`** (VERIFIED, `local_free`) — Multi-Criterion Self-Reflection Quality Pass/Revise Gate: Evaluate critic scores and mandatory checks to decide accept, revise, or abort next agent iteration.
- **`agents.agent_reasoning.retry_budget_escalation`** (VERIFIED, `local_free`) — Agent Tool Failure Streak Escalation Policy Advisor: Decide between 'retry_same', 'switch_fallback', or 'escalate_human' given consecutive errors, fallbacks left, and budget.
- **`agents.agent_reasoning.subgoal_dependency_closure`** (VERIFIED, `local_free`) — Task DAG Subgoal Transitive Prerequisite Closure Extractor: Compute minimal ancestor subgraph prerequisites needed to achieve a specific target subgoal cleanly.
- **`agents.agent_reasoning.tool_call_cycle_breaker`** (VERIFIED, `local_free`) — Agent Identical-Call Loop Guard & Cycle Breaker: Inspect recent (tool_id:args_sig) call trace history to detect repeated loops >= repeat_limit.
- **`agents.collaboration.consensus_vote`** (VERIFIED, `local_free`) — Multi-Agent Weighted Consensus Aggregator: Aggregate candidate answers from multiple agents using weighted voting and compute agreement entropy.
- **`agents.collaboration.contract_net_bid`** (VERIFIED, `local_free`) — Contract-Net Multi-Agent Bid Ranker: Score and award task contracts among bidding specialist agents by capability match, inverse cost, and ETA.
- **`agents.collaboration.handoff_pack`** (VERIFIED, `local_free`) — Agent-to-Agent Handoff Packet Builder: Construct a deterministic structured handoff bundle with goal, constraints, verified artifacts, and open risks.
- **`agents.collaboration.round_robin_load_balance`** (VERIFIED, `local_free`) — Capacity-Bounded Worker Agent Least-Loaded Assigner: Assign pending tasks greedily to available agents sorted by lowest current load respecting max slot limits.
- **`agents.config.manifest_validate`** (VERIFIED, `local_free`) — Agent Manifest Least-Privilege Validator: Validate an agent manifest for required role/goal fields, unknown permissions, and unguarded wildcard privileges.
- **`agents.eval.trajectory_efficiency`** (VERIFIED, `local_free`) — Agent Execution Trajectory Step & Error Efficiency Scorer: Score completed agent tool-call trace against optimal step count, penalizing retries and failed calls.
- **`agents.execution.call_validate`** (VERIFIED, `local_free`) — Structured Tool-Call Argument Verifier: Validate model-generated JSON tool arguments against a target JSON Schema before runtime execution.
- **`agents.execution.loop_guard`** (VERIFIED, `local_free`) — Agent Action Loop & Oscillation Detector: Detect repeated identical tool invocations or A-B-A oscillation cycles in recent agent execution traces.
- **`agents.execution.tool_budget_allocate`** (VERIFIED, `local_free`) — Adaptive Subtask Token & Step Budgeter: Distribute a total computation/token budget across weighted subtasks with minimum floor guarantees.
- **`agents.memory.context_compact`** (VERIFIED, `local_free`) — Salience-Preserving Context Compactor: Compact conversation or memory lines to fit a target word/token budget while preserving decision and constraint lines.
- **`agents.memory.episodic_dedup_merge`** (VERIFIED, `local_free`) — Episodic Agent Memory Deduplicator: Merge multiple agent episodic records while deduplicating high-overlap events and preserving provenance.
- **`agents.memory.episodic_timeline_slice`** (VERIFIED, `local_free`) — Episodic Memory Time-Window & Tag Filter: Filter timestamped agent episodic memory records by inclusive ISO start/end window and required tags.
- **`agents.memory.salience_evict`** (VERIFIED, `local_free`) — Salience-Weighted Working Memory LRU Evictor: Retain top-K agent working memory records under a token budget by priority/salience weight and recency.
- **`agents.memory.token_lru_evict`** (VERIFIED, `local_free`) — Agent Context Budget Priority-LRU Memory Evictor: Select memory items to retain within a strict max token ceiling prioritizing pinned entries and higher priority/recency.
- **`agents.memory.watermark_check`** (VERIFIED, `local_free`) — Context Window High-Watermark Tracker: Compute token saturation across system, tool schemas, memory, and turn history and recommend compaction triggers.
- **`agents.observability.cost_budget_rollout`** (VERIFIED, `local_free`) — Multi-Step Agent Token Spend & Budget Ceiling Tracker: Compute itemized prompt + completion token spend across mixed local/commercial calls and check budget cap.
- **`agents.observability.state_diff`** (VERIFIED, `local_free`) — Agent State Snapshot Diff Analyzer: Compare two structured agent state dictionaries and emit added, removed, and modified keys.
- **`agents.observability.trace_critical_path`** (VERIFIED, `local_free`) — Execution Trace DAG Critical-Path Analyzer: Compute total critical-path duration and bottleneck span sequence across dependent agent execution spans.
- **`agents.planning.dag_ready_frontier`** (VERIFIED, `local_free`) — Plan DAG Executable Ready-Frontier Selector: Given agent plan steps, dependencies, and completed step IDs, compute next parallelizable frontier steps.
- **`agents.planning.dependency_order`** (VERIFIED, `local_free`) — Agent Task DAG Topological Scheduler: Compute a deterministic topological execution wave order across dependent agent subtasks and detect cycles.
- **`agents.planning.gap_detect`** (VERIFIED, `local_free`) — Capability Coverage Gap Analyzer: Compare required subtask capabilities against available registered tool tags to identify unmet needs.
- **`agents.planning.goal_conflict_detect`** (VERIFIED, `local_free`) — Agent Constraint & Subgoal Contradiction Detector: Detect incompatible boolean or numeric bounds across subgoal constraint dictionaries before planning execution.
- **`agents.planning.htn_expand`** (VERIFIED, `local_free`) — Hierarchical Task Network (HTN) Plan Expander: Recursively expand a compound HTN task into ordered primitive actions with cycle and max-depth protection.
- **`agents.planning.precondition_sim`** (VERIFIED, `local_free`) — STRIPS Symbolic Action Plan Precondition Simulator: Simulate a symbolic plan sequence checking action preconditions ('requires') and applying adds/deletes state transitions.
- **`agents.reasoning.critique_parse`** (VERIFIED, `local_free`) — Structured Review Critique Issue Extractor: Parse severity-tagged critique items ([BLOCKER], [WARN], [INFO]) into structured triage counts and pass/fail gates.
- **`agents.reasoning.goal_decompose`** (VERIFIED, `local_free`) — Deterministic Goal & Constraint Decomposer: Decompose a multi-clause objective string into ordered sub-goals and extracted constraints.
- **`agents.reasoning.plan_score`** (VERIFIED, `local_free`) — Multi-Criteria Agent Plan Ranker: Rank candidate agent execution plans by weighted expected success, latency, cost, and risk.
- **`agents.routing.confidence_calibrate`** (VERIFIED, `local_free`) — Softmax Candidate Tool Confidence & Ambiguity Scorer: Convert raw candidate tool scores via softmax temperature scaling and flag close ambiguity margins.
- **`agents.routing.fallback_chain_select`** (VERIFIED, `local_free`) — SLA & Cost-Constrained Tool Fallback Chain Builder: Filter candidate agent tools by local_free preference and latency budget, returning an ordered fallback chain.
- **`agents.routing.schema_compat`** (VERIFIED, `local_free`) — Tool I/O Schema Compatibility Scorer: Evaluate whether an upstream tool's output_schema satisfies the required input fields and types of a downstream tool.
- **`agents.routing.specialist_match`** (VERIFIED, `local_free`) — Capability-Constrained Specialist Agent Router: Select the best specialist agent profile matching required capabilities and maximum permitted security tier.
- **`agents.security.policy_enforce`** (VERIFIED, `local_free`) — Agent Capability Policy Gatekeeper: Evaluate a proposed tool call's required permissions and security tier against an agent's allowed policy.
- **`agents.security.prompt_injection_scan`** (VERIFIED, `local_free`) — Untrusted Content Prompt-Injection Scanner: Scan retrieved web/document text for embedded instruction-override and credential-exfiltration patterns.
- **`agents.security.tool_arg_path_jail`** (VERIFIED, `local_free`) — Agent Tool Argument Path Traversal & Null-Byte Jail: Verify candidate file path tool arguments stay strictly confined inside an authorized workspace root without traversal.
- **`agents.security.url_allowlist_guard`** (VERIFIED, `local_free`) — Agent Outbound URL Allowlist & Spoof Guard: Validate agent fetch URLs against explicit hostname allowlists while blocking userinfo@ spoofing and private IPs.
- **`agents.verification.claim_consistency`** (VERIFIED, `local_free`) — Multi-Agent Output Consistency Checker: Detect conflicting key-value assertions produced across independent agent reviews.
